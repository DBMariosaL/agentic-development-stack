"""End-to-end local handovers and pinned inputs. No real launches."""
import hashlib
import json

from test_rc_state import Base, OWNER, program, rc, wave2


class Handover(Base):
    def freeze(self):
        w = wave2('integrating')
        sha = hashlib.sha256(b'{}').hexdigest()
        w['candidate'] = dict(seq=2, ref='manifest-2', artifact='manifest', sha256=sha)
        w['reviews'] = [dict(artifact='manifest', sha256=sha, status='done', disposition='review complete',
                             reference='review.md', candidate_seq=2)]
        self.write(self.wave_path, w)
        return self.wave_path.parent / 'candidate.json'

    def close(self, phase='completed'):
        return ('transition', self.wave_path, '--actor', OWNER, '--expect-revision', 0,
                '--to', phase, '--next-action', 'done')

    def accept(self, **fields):
        op = dict(op='update', path='outcomes', match=dict(id='A'), value=dict(status='accepted', **fields))
        return ('write', self.program_path, '--actor', OWNER, '--expect-revision', 0, '--ops', json.dumps([op]))

    def test_complete_and_partial_require_reviewed_manifest(self):
        path = self.freeze()
        for phase in ('completed', 'completed_partial'):
            self.refused('candidate artifact', *self.close(phase))
            path.write_bytes(b'changed')
            self.refused('candidate artifact', *self.close(phase))
            path.unlink()
        path.write_bytes(b'{}')
        self.ok(*self.close('completed_partial'))
        path.unlink()
        op = dict(op='update', path='outcomes', match=dict(id='A'), value=dict(
            status='accepted_partial', closure=dict(source='review of A', remaining='remaining work')))
        self.refused('candidate artifact', 'write', self.program_path, '--actor', OWNER,
                     '--expect-revision', 0, '--ops', json.dumps([op]))

    def test_recheck_at_acceptance_and_preserve_archives(self):
        path = self.freeze()
        path.write_bytes(b'{}')
        self.ok(*self.close())
        path.unlink()
        self.refused('candidate artifact', *self.accept())
        self.refused('keep the completed wave', *self.accept(state_ref=None,
                     closure=dict(source='outside wave', remaining='none')))
        path.write_bytes(b'changed')
        self.refused('candidate artifact', *self.accept())
        self.assertEqual(self.rev(self.program_path), 0)
        path.write_bytes(b'{}')
        self.ok(*self.accept())
        path.unlink()
        self.ok('check', self.program_path)
        self.ok('write', self.program_path, '--actor', OWNER, '--expect-revision', 1,
                '--ops', json.dumps([dict(op='set', path='status_reason', value='next lot ready')]))
        self.refused('candidate artifact', 'check', self.program_path, '--check-paths')

    def test_onboarding_to_pilot_checks_the_delivered_bytes(self):
        mandate = self.root / 'mandate.md'
        mandate.write_bytes(b'agreed')
        doc = program(outcome_status='pending')
        doc['outcomes'][0]['state_ref'] = None
        doc['mandate'].update(ref=mandate.name, sha256=rc.sha256_file(mandate))
        spec = self.root / 'spec.json'
        self.write(spec, dict(mandate=doc['mandate'], outcomes=doc['outcomes'],
                              last_milestone=dict(at='now', summary='onboarding terminé', ref=mandate.name)))
        index = self.root / 'new.json'
        self.ok('init', index, '--kind', 'program', '--actor', 'starter', '--role', 'onboarding', '--spec', spec)
        self.ok('check', index, '--check-paths')
        self.ok('resume', index)
        claim = ('claim', index, '--actor', OWNER, '--role', 'pilot', '--takeover',
                 '--evidence', 'recorded transfer', '--expect-revision')
        self.refused('revision', *claim, 1)
        mandate.unlink()
        self.refused('mandate.sha256', *claim, 0)
        mandate.write_bytes(b'different')
        self.refused('mandate.sha256', 'check', index, '--check-paths')
        self.refused('mandate.sha256', *claim, 0)
        mandate.write_bytes(b'agreed')
        self.ok(*claim, 0)

    def test_reference_only_update_changes_tree_not_entry(self):
        name = 'rc-coordinate-development'
        item, = self.ok('fingerprint', name)['skills_consumed']
        self.assertEqual(item, rc.skill_identity(rc.HERE.parent.parent, name))
        folder = self.root / name
        folder.mkdir()
        (folder / 'SKILL.md').write_bytes(b'entry')
        ref = folder / 'guide.md'
        ref.write_bytes(b'first')
        before = rc.skill_identity(self.root, name)
        (folder / '__pycache__').mkdir()
        (folder / '__pycache__' / 'test.pyc').write_bytes(b'cache')
        self.assertEqual(before, rc.skill_identity(self.root, name))
        ref.write_bytes(b'second')
        after = rc.skill_identity(self.root, name)
        self.assertEqual(before['sha256'], after['sha256'])
        self.assertNotEqual(before['tree_sha256'], after['tree_sha256'])
        self.refused('invalid skill name', 'fingerprint', '..')
        self.assertFalse(rc.validate_program(dict(program(), skills_consumed=[after]), self.root))
        self.assertTrue(rc.validate_program(dict(program(), skills_consumed=[dict(after, tree_sha256='bad')]),
                                            self.root))
