"""v11 write --transition: ops and a wave phase change in one file and one revision, under every guard of transition
and of launch, and the cross-reference refusals that never depend on --check-paths."""
import contextlib
import hashlib
import io
import json
from unittest import mock

from test_rc_state import OWNER, Base, program, rc, wave2

WAVE_SPEC = {'authorization': {'exclusions': []}, 'state': {'next_action': 'attach and configure'}}
BRIEF, REPORT = b'synthetic champion mandate\n', 'reviews/report.md'
WAIT = ('--waiting-kind', 'dependency', '--detail', 'input missing', '--trigger', 'input delivered',
        '--resume', 'resume preparing')
ATTACH_REFUSAL = 'apply events before or after attaching the wave to its program, not in the same write'
BACK_REFERENCE = 'program_ref must resolve to an existing program whose outcomes reference this wave'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def set_op(path, value):
    return {'op': 'set', 'path': path, 'value': value}


def append(path, value):
    return {'op': 'append', 'path': path, 'value': value}


def update(path, key, value, **changes):
    return {'op': 'update', 'path': path, 'match': {key: value}, 'value': changes}


def review(artifact, digest, seq=None, disposition='no finding'):
    return {'artifact': artifact, 'sha256': digest, 'status': 'done', 'disposition': disposition,
            'reference': REPORT, 'candidate_seq': seq}


class TransitionBase(Base):
    def doc(self, path=None):
        return json.loads((path or self.wave_path).read_text(encoding='utf-8'))

    def journal(self, folder):
        path = folder / 'journal.jsonl'
        return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()] if path.is_file() else []

    def snapshot(self):
        """Bytes of every file of the fixture: a refused write leaves them all as they were."""
        return {str(p.relative_to(self.root)): p.read_bytes() for p in sorted(self.root.rglob('*')) if p.is_file()}

    def write_cli(self, path, *extra, ops=None):
        argv = ['write', path, '--actor', OWNER, '--expect-revision', self.rev(path), *extra]
        return self.run_cli(*argv, *(('--ops', json.dumps(ops)) if ops is not None else ()))

    def accepted(self, path, *extra, ops=None):
        code, result = self.write_cli(path, *extra, ops=ops)
        self.assertEqual(code, 0, result)
        return result

    def refused_unchanged(self, fragment, path, *extra, ops=None):
        """Exit 1, a clean refusal naming the fragment (never an internal error), every file untouched."""
        before = self.snapshot()
        code, result = self.write_cli(path, *extra, ops=ops)
        self.assertEqual(code, 1, result)
        self.assertNotIn('internal', result)
        self.assertIn(fragment, result['error'])
        for marker in ('Traceback', 'TypeError', 'KeyError'):
            self.assertNotIn(marker, result['error'])
        self.assertEqual(self.snapshot(), before)
        return result

    def usage_error(self, *argv):
        with self.assertRaises(SystemExit) as caught, contextlib.redirect_stderr(io.StringIO()):
            self.run_cli(*argv)
        self.assertEqual(caught.exception.code, 2)

    def preparing(self, **changes):
        """The attached fixture wave in preparing, with the disposed review its consumed mandate needs to launch."""
        w = wave2('preparing')
        w['reviews'] = [review('prompt_a', 'a' * 64)]
        w.update(changes)
        self.write(self.wave_path, w)
        return w

    def detached(self, name='w1'):
        """A wave created by init in its own directory, with its own journal, not yet attached to the program."""
        folder = self.root / 'waves' / name
        folder.mkdir()
        spec = folder / 'spec.json'
        spec.write_text(json.dumps(WAVE_SPEC), encoding='utf-8')
        path = folder / 'wave.json'
        self.ok('init', path, '--kind', 'wave', '--actor', OWNER, '--role', 'pilot', '--spec', spec)
        spec.unlink()
        return path


class Scenario(TransitionBase):
    """S1-A and S2 of the v4 baseline, replayed with (3+4) and (6+7) grouped by write --transition."""

    def setUp(self):
        super().setUp()
        self.wave_path.unlink()
        self.wave_path.parent.rmdir()
        self.mutating = 0
        self.checks = 0

    def setup_outcome(self, outcome):
        p = program(outcome_status='pending')
        p['outcomes'] = [dict(p['outcomes'][0], id=outcome, state_ref=None, resources=[])]
        p['mandate']['end_criteria'] = f'{outcome} accepted'
        self.write(self.program_path, p)

    def mutate(self, *argv):
        """One mutating command of the scenario: it must succeed, and it is counted."""
        self.mutating += 1
        return self.ok(*argv)

    def write_step(self, path, ops, *extra):
        return self.mutate('write', path, '--actor', OWNER, '--expect-revision', self.rev(path),
                           '--ops', json.dumps(ops), *extra)

    def move(self, wave, phase):
        return self.mutate('transition', wave, '--actor', OWNER, '--expect-revision', self.rev(wave), '--to', phase)

    def check(self, path):
        self.checks += 1
        result = self.ok('check', path, '--check-paths')
        self.assertEqual(result['errors'], [])

    def start(self, outcome):
        """Init (revision 0, counted apart) through launched: 5 mutating commands instead of 7."""
        self.setup_outcome(outcome)
        wave = self.detached()
        self.assertEqual((self.rev(wave), self.mutating), (0, 0))
        (wave.parent / 'socles').mkdir()
        (wave.parent / 'socles/brief.md').write_bytes(BRIEF)
        self.write_step(self.program_path, [update('outcomes', 'id', outcome, status='admitted',
                                                   state_ref='waves/w1/wave.json')])
        result = self.write_step(wave, [  # (3+4): attachment and configuration, then planning -> preparing
            set_op('program_ref', '../../program.json'), set_op('mode', 'prepare-and-launch'),
            set_op('authorization', {'launch': True, 'source': 'synthetic mandate', 'scope': ['lot A'],
                                     'exclusions': []}),
            set_op('project', {'root': 'synthetic-root', 'baseline': 'synthetic-base', 'observed_at': 'synthetic-time'}),
            set_op('socles', [{'id': 'A', 'outcome': 'Synthetic lot A', 'depends_on': [], 'readiness': 'ready',
                               'resources': [], 'source_refs': [], 'prompt_artifact': 'socle_brief'}]),
            set_op('batches', [['A']]),
            set_op('artifacts', {'socle_brief': 'socles/brief.md', 'manifest': 'candidate.json'})],
            '--transition', 'preparing', '--next-action', 'consume the mandate')
        self.assertNotIn('launch_ready_reset', result)
        self.assertEqual((self.doc(wave)['state']['phase'], self.doc(wave)['state']['next_action'], self.rev(wave)),
                         ('preparing', 'consume the mandate', 1))
        self.write_step(wave, [set_op('state.consumed', {'socle_brief': {'version': 'v1', 'sha256': sha(BRIEF)}}),
                               append('reviews', review('socle_brief', sha(BRIEF)))])
        result = self.write_step(wave, [set_op('state.launch_ready', True)], '--transition', 'ready')  # (6+7)
        self.assertNotIn('launch_ready_reset', result)
        state = self.doc(wave)['state']
        self.assertEqual((state['phase'], state['launch_ready'], self.rev(wave)), ('ready', True, 3))
        self.move(wave, 'launched')
        return wave

    def actor_round(self, wave, corr, target, role, event, kind, ops, *extra):
        """Two mutating commands: the pending intent before the call, then the grouped actor return."""
        self.mutate('intent', wave, 'add', '--actor', OWNER, '--expect-revision', self.rev(wave),
                    '--correlation', corr, '--op', 'launch', '--target', target)
        result = self.write_step(wave, [update('actors', 'correlation', corr, status='completed',
                                               evidence=f'report of {corr}'), *ops],
                                 '--resolve-intent', corr, '--status', 'confirmed', '--result-ref', 'rt:' + corr,
                                 '--role', role, '--record-event', event, '--kind', kind, *extra)
        self.assertTrue(result['event']['applied'], result)

    def champion(self, wave, seq):
        data = f'synthetic candidate v{seq}\n'.encode()
        (wave.parent / 'candidate.json').write_bytes(data)
        self.actor_round(wave, f'w1/A/champion/{seq}', 'A', 'author', f'w1-champ-{seq}:ret-1', 'completion',
                         [set_op('candidate', {'seq': seq, 'ref': f'candidate@v{seq}', 'artifact': 'manifest',
                                               'sha256': sha(data)})])
        return sha(data)

    def reviewer(self, wave, seq, digest, disposition):
        self.actor_round(wave, f'w1/A/reviewer/{seq}', 'reviewer-A', 'reviewer', f'w1-rev-{seq}:ret-1', 'review',
                         [append('reviews', review('manifest', digest, seq, disposition))], '--candidate-seq', seq)

    def close(self, wave, outcome):
        self.move(wave, 'completed')
        self.write_step(self.program_path, [update('outcomes', 'id', outcome, status='accepted'),
                                            set_op('status', 'completed'),
                                            set_op('status_reason', f'{outcome} accepted')])
        self.check(self.program_path)
        self.check(wave)

    def final(self, wave, outcome, seq, actors, reviews):
        w, p = self.doc(wave), self.doc(self.program_path)
        self.assertEqual((w['state']['phase'], w['candidate']['seq']), ('completed', seq))
        self.assertEqual([a['status'] for a in w['actors']], ['completed'] * actors)
        self.assertEqual([r['status'] for r in w['reviews']], ['done'] * reviews)
        self.assertEqual([i['status'] for i in w['intents']], ['confirmed'] * actors)
        self.assertEqual(([o['status'] for o in p['outcomes'] if o['id'] == outcome], p['status']),
                         (['accepted'], 'completed'))
        self.assertEqual(self.checks, 2)
        self.assertEqual(self.rev(wave) + self.rev(self.program_path), self.mutating)  # one revision per command

    def test_s1a_runs_in_eleven_mutating_commands(self):
        """Rule C1 (S1-A): init apart, 11 mutating commands instead of 13, 2 green check --check-paths."""
        wave = self.start('O1')
        self.reviewer(wave, 1, self.champion(wave, 1), 'accepted v1')
        self.close(wave, 'O1')
        self.assertEqual(self.mutating, 11)
        self.final(wave, 'O1', seq=1, actors=2, reviews=2)

    def test_s2_runs_in_fifteen_mutating_commands(self):
        """Rule C1 (S2): two candidate rounds, 15 mutating commands instead of 17, 2 green check --check-paths."""
        wave = self.start('O2')
        self.reviewer(wave, 1, self.champion(wave, 1), 'refus v1')
        self.assertEqual(self.doc(wave)['candidate']['seq'], 1)
        self.reviewer(wave, 2, self.champion(wave, 2), 'accepted v2')
        self.close(wave, 'O2')
        self.assertEqual(self.mutating, 15)
        self.final(wave, 'O2', seq=2, actors=4, reviews=3)
        self.assertEqual([r['candidate_seq'] for r in self.doc(wave)['reviews']], [None, 1, 2])


    def intent(self, corr, target):
        return append('intents', {'correlation': corr, 'op': 'launch', 'target': target, 'status': 'pending'})

    def receipt(self, wave, corr, role):
        self.mutate('intent', wave, 'resolve', '--actor', OWNER, '--expect-revision', self.rev(wave), '--correlation',
                    corr, '--status', 'confirmed', '--result-ref', 'rt:' + corr, '--role', role)

    def returned(self, wave, corr, *ops):
        """Return of an actor whose receipt is recorded, with whatever it opens in the same revision."""
        return self.write_step(wave, [update('actors', 'correlation', corr, status='completed',
                                             evidence=f'report of {corr}'), *ops],
                               '--record-event', corr + ':ret', '--kind', 'return')

    def test_the_documented_course_of_a_two_lot_wave_groups_every_step(self):
        """references/wave-course.md played as written: everything known at init in its spec, both launches with the
        phase change, one receipt per actor, each author return with its artifact, its frozen candidate and its reviewer
        intent, a bound of one round per lot and an integrated candidate. One revision per line of the table."""
        self.setup_outcome('O3')
        folder = self.root / 'waves/w1'
        folder.mkdir()
        (folder / 'brief.md').write_bytes(BRIEF)
        names = ('manifest-A', 'manifest-B', 'manifest')
        digests = {}
        for name in names:
            (folder / name).write_bytes(name.encode())
            digests[name] = sha(name.encode())
        spec, wave = self.root / 'spec.json', folder / 'wave.json'
        spec.write_text(json.dumps({
            'mode': 'prepare-and-launch',
            'authorization': {'launch': True, 'source': 'synthetic mandate', 'scope': ['A', 'B'], 'exclusions': []},
            'project': {'root': 'synthetic-root', 'baseline': 'synthetic-base', 'observed_at': 'synthetic-time'},
            'socles': [{'id': lot, 'outcome': 'Lot ' + lot, 'readiness': 'ready', 'prompt_artifact': 'brief'}
                       for lot in 'AB'],
            'batches': [['A', 'B']], 'artifacts': {'brief': 'brief.md'},
            'envelope': {'reason': 'one round per lot', 'max_candidate_rounds': 1, 'rounds_per_batch': True},
            'state': {'next_action': 'attach'}}), encoding='utf-8')
        self.ok('init', wave, '--kind', 'wave', '--actor', OWNER, '--role', 'pilot', '--spec', spec)
        self.write_step(self.program_path, [update('outcomes', 'id', 'O3', status='admitted',
                                                   state_ref='waves/w1/wave.json')])
        self.write_step(wave, [set_op('program_ref', '../../program.json')], '--transition', 'preparing')
        self.write_step(wave, [set_op('state.consumed', {'brief': {'version': 'v1', 'sha256': sha(BRIEF)}}),
                               append('reviews', review('brief', sha(BRIEF)))])
        result = self.write_step(wave, [set_op('state.launch_ready', True)], '--transition', 'ready')
        self.assertIn('--transition launched', result['reminder'])
        self.write_step(wave, [self.intent('author-A', 'A'), self.intent('author-B', 'B')], '--transition', 'launched')

        for lot in 'AB':
            self.receipt(wave, 'author-' + lot, 'author')

        def freeze(seq, name, **lot):
            return (set_op('artifacts.' + name, name),
                    set_op('candidate', dict(seq=seq, ref=f'c{seq}', artifact=name, sha256=digests[name], **lot)))
        for seq, lot in ((1, 'A'), (2, 'B')):  # B is frozen while the review of A still runs
            result = self.returned(wave, 'author-' + lot, *freeze(seq, 'manifest-' + lot, batch=lot),
                                   self.intent('review-' + lot, 'reviewer-' + lot))
            for asked in ('rc_footprint.py', 'review-brief.md', 'only the full control runs'):
                self.assertIn(asked, result['reminder'])
            self.receipt(wave, 'review-' + lot, 'reviewer')
        for seq, lot in ((1, 'A'), (2, 'B')):
            name = 'manifest-' + lot
            self.returned(wave, 'review-' + lot, append('reviews', dict(review(name, digests[name], seq), batch=lot)),
                          append('decisions', f'lot {lot} read'))
        self.write_step(wave, [*freeze(3, 'manifest'), self.intent('review-all', 'reviewer-all')])
        self.receipt(wave, 'review-all', 'reviewer')
        self.returned(wave, 'review-all', append('reviews', review('manifest', digests['manifest'], 3)))
        result = self.write_step(wave, [append('decisions', 'deferred checks replayed')], '--transition', 'completed')
        self.assertIn('last_milestone', result['reminder'])
        self.write_step(self.program_path, [
            update('outcomes', 'id', 'O3', status='accepted'), set_op('status', 'completed'),
            set_op('status_reason', 'O3 accepted'),
            set_op('last_milestone', {'at': 'synthetic-time', 'ref': 'note.md', 'summary': 'global review 1/3, gardening 0/3'})])
        self.check(self.program_path)
        self.check(wave)
        self.assertEqual(self.mutating, 18)
        self.final(wave, 'O3', seq=3, actors=5, reviews=4)


class LaunchGuard(TransitionBase):
    def test_a_plain_transition_shows_the_reminder_of_its_phase_only(self):
        self.preparing()
        self.accepted(self.wave_path, ops=[set_op('state.launch_ready', True)])
        for phase, shown in (('ready', True), ('launched', False)):
            result = self.ok('transition', self.wave_path, '--actor', OWNER, '--expect-revision',
                             self.rev(self.wave_path), '--to', phase)
            self.assertEqual('reminder' in result, shown)
            for part in ('once state.launch_ready is true', 'only if this wave is authorized', 'a prepare wave stops here'):
                self.assertIn(part, result.get('reminder', part))

    def test_the_closing_reminder_prevails_over_the_one_of_a_candidate(self):
        w = wave2()
        w['actors'] = [dict(a, status='completed', evidence='report') for a in w['actors']]
        w['artifacts']['manifest'] = 'candidate-9.json'
        digest = hashlib.sha256(b'{}').hexdigest()
        (self.wave_path.parent / 'candidate-9.json').write_bytes(b'{}')
        self.write(self.wave_path, w)
        new = {'seq': 9, 'ref': 'c9', 'artifact': 'manifest', 'sha256': digest}
        result = self.accepted(self.wave_path, '--transition', 'completed',
                               ops=[set_op('candidate', new), append('reviews', review('manifest', digest, 9))])
        self.assertIn('last_milestone', result['reminder'])

    def test_a_context_change_in_the_grouped_write_resets_launch_ready(self):
        """Contract A.4: (6+7) with a launch-context change keeps the reset, and launched stays closed."""
        for label, change, field in (('artifacts', set_op('artifacts.extra', 'extra.txt'), 'artifacts'),
                                     ('project', set_op('project.observed_at', 'observed again'), 'project')):
            with self.subTest(change=label):
                self.preparing()
                result = self.accepted(self.wave_path, '--transition', 'ready',
                                       ops=[set_op('state.launch_ready', True), change])
                self.assertEqual(result['launch_ready_reset']['changed'], [field])
                state = self.doc()['state']
                self.assertEqual((state['phase'], state['launch_ready']), ('ready', False))
                self.refused('entering launched requires state.launch_ready=true', 'transition', self.wave_path,
                             '--actor', OWNER, '--expect-revision', 1, '--to', 'launched')
                self.assertEqual(self.doc()['state']['phase'], 'ready')

    def test_the_grouped_write_without_context_change_opens_launched(self):
        """Contract A.4: launch_ready=true --transition ready alone resets nothing; launched then opens."""
        self.preparing()
        result = self.accepted(self.wave_path, '--transition', 'ready', ops=[set_op('state.launch_ready', True)])
        self.assertNotIn('launch_ready_reset', result)
        self.ok('transition', self.wave_path, '--actor', OWNER, '--expect-revision', 1, '--to', 'launched')
        self.assertEqual(self.doc()['state']['phase'], 'launched')


class Refusals(TransitionBase):
    def test_a_transition_that_transition_refuses_is_refused_by_write(self):
        """Contract A.3: TRANSITIONS judges the grouped phase change (preparing -> launched is not allowed)."""
        self.preparing()
        for ops in (None, [set_op('state.launch_ready', True)]):
            self.refused_unchanged('transition preparing -> launched not allowed', self.wave_path,
                                   '--transition', 'launched', ops=ops)

    def test_a_program_refuses_the_transition_before_anything_else(self):
        """Contract A.3.2: on program.json, wave_only answers first, with and without --ops."""
        for ops in (None, [set_op('status_reason', 'never written')], [set_op('state.phase', 'preparing')]):
            self.refused_unchanged('transition refused: a program.json has no phase', self.program_path,
                                   '--transition', 'preparing', ops=ops)

    def test_ops_leave_the_phase_and_its_wait_to_the_transition(self):
        """Contract A.3.3: with --transition, ops on state, state.phase, state.waiting or below are refused."""
        w = self.preparing()
        for op in (set_op('state', dict(w['state'], next_action='smuggled')), set_op('state.phase', 'ready'),
                   set_op('state.waiting', None), set_op('state.waiting.detail', 'smuggled'),
                   update('state.waiting', 'kind', 'human', detail='smuggled')):
            with self.subTest(path=op['path'], op=op['op']):
                self.refused_unchanged(f'{op["path"]} is set by --transition in this write', self.wave_path,
                                       '--transition', 'ready', ops=[set_op('state.next_action', 'kept out'), op])
        self.accepted(self.wave_path, ops=[set_op('state.phase', 'ready')])  # without --transition, as before

    def test_malformed_ops_are_refused_on_form_before_any_path_is_read(self):
        """Contract A.3.3 (D2-05): "bad" and [{}] fail on form, never on a missing key."""
        self.preparing()
        for ops, fragment in (('bad', 'ops must be a nonempty list'), ([], 'ops must be a nonempty list'),
                              ([{}], 'invalid op: {}'), (['state.phase'], "invalid op: 'state.phase'"),
                              ([{'op': 'set'}], "invalid op: {'op': 'set'}"),
                              ([{'op': 'move', 'path': 'state.phase'}], 'invalid op: ')):
            with self.subTest(ops=ops):
                self.refused_unchanged(fragment, self.wave_path, '--transition', 'ready', ops=ops)

    def test_next_action_prevails_over_the_ops_and_an_empty_one_changes_nothing(self):
        """Contract A.3.5 (D2-05): --next-action wins; --next-action "" adds no op, as transition does."""
        self.preparing()
        ops = [set_op('state.next_action', 'from the ops')]
        self.accepted(self.wave_path, '--transition', 'ready', '--next-action', 'from the option', ops=ops)
        self.assertEqual(self.doc()['state']['next_action'], 'from the option')
        self.accepted(self.wave_path, '--transition', 'preparing', '--next-action', '', ops=ops)
        self.assertEqual(self.doc()['state']['next_action'], 'from the ops')
        self.accepted(self.wave_path, '--transition', 'ready', '--next-action', '')
        self.assertEqual(self.doc()['state']['next_action'], 'from the ops')

    def test_options_that_do_not_pair_are_usage_errors(self):
        """Contract A.1: the pairing rules of write --transition end in SystemExit, before any read."""
        self.preparing()
        before = self.snapshot()
        head = ('write', self.wave_path, '--actor', OWNER, '--expect-revision', 0)
        ops = ('--ops', json.dumps([set_op('state.next_action', 'x')]))
        for extra in ((), (*ops, '--waiting-kind', 'human'), (*ops, '--detail', 'd'), (*ops, '--trigger', 't'),
                      (*ops, '--resume', 'r'), (*ops, '--next-action', 'n'), ('--transition', 'blocked'),
                      ('--transition', 'blocked', *WAIT[:6]), ('--transition', 'waiting_human', *WAIT[2:]),
                      ('--transition', 'preparing', '--waiting-kind', 'human'), ('--transition', 'ready', *WAIT),
                      ('--transition', 'ready', '--resume', 'r'), ('--transition', 'unknown-phase')):
            with self.subTest(extra=extra):
                self.usage_error(*head, *extra)
        self.assertEqual(self.snapshot(), before)

    def test_transition_keeps_its_own_option_rules(self):
        """Contract A.1: the refusal of wait options outside a wait is new on write only."""
        self.preparing()
        self.ok('transition', self.wave_path, '--actor', OWNER, '--expect-revision', 0, '--to', 'ready',
                '--detail', 'ignored as before')
        self.assertIsNone(self.doc()['state']['waiting'])

    def test_a_wait_keeps_its_origin_until_the_resume(self):
        """Contract A.2: blocked, then waiting_human with the same waiting.from, then back to that origin."""
        self.preparing()
        self.accepted(self.wave_path, '--transition', 'blocked', *WAIT)
        self.assertEqual(self.doc()['state']['waiting'], {'kind': 'dependency', 'detail': 'input missing',
                                                          'trigger': 'input delivered', 'resume': 'resume preparing',
                                                          'from': 'preparing'})
        self.accepted(self.wave_path, '--transition', 'waiting_human', '--waiting-kind', 'human', *WAIT[2:],
                      ops=[append('decisions', 'the owner is asked')])
        state = self.doc()['state']
        self.assertEqual((state['phase'], state['waiting']['kind'], state['waiting']['from']),
                         ('waiting_human', 'human', 'preparing'))
        self.refused_unchanged('wait was entered from preparing; resume to preparing, not ready', self.wave_path,
                               '--transition', 'ready')
        self.accepted(self.wave_path, '--transition', 'preparing')
        state = self.doc()['state']
        self.assertEqual((state['phase'], state['waiting']), ('preparing', None))


class SameAsTransition(TransitionBase):
    def test_write_transition_alone_writes_what_transition_writes(self):
        """Contract A.2: both commands share _transition_ops, so the states they write are equal."""
        for phase, extra in (('ready', ()), ('ready', ('--next-action', 'launch it')), ('blocked', WAIT),
                             ('stopped', ('--next-action', 'nothing left'))):
            with self.subTest(phase=phase, extra=extra):
                self.preparing()
                self.ok('transition', self.wave_path, '--actor', OWNER, '--expect-revision', 0, '--to', phase, *extra)
                by_transition = self.doc()
                self.preparing()
                self.accepted(self.wave_path, '--transition', phase, *extra)
                self.assertEqual(self.doc(), by_transition)

    def test_transition_ops_are_the_ops_of_the_phase_change(self):
        """Contract A.2: phase, wait (origin from the current phase) and next action, in that order."""
        args = mock.Mock(waiting_kind='human', detail='d', trigger='t', resume='r', next_action='n')
        self.assertEqual(rc._transition_ops(wave2('launched'), 'waiting_human', args), [
            set_op('state.phase', 'waiting_human'),
            set_op('state.waiting', {'kind': 'human', 'detail': 'd', 'trigger': 't', 'resume': 'r', 'from': 'launched'}),
            set_op('state.next_action', 'n')])
        args.next_action = ''
        self.assertEqual(rc._transition_ops(wave2('planning'), 'preparing', args),
                         [set_op('state.phase', 'preparing'), set_op('state.waiting', None)])
        with self.assertRaises(rc.StateError):
            rc._transition_ops(program(), 'preparing', args)


class OpsSources(TransitionBase):
    def stdin(self, data):
        return mock.patch.object(rc.sys, 'stdin', io.TextIOWrapper(io.BytesIO(data), encoding='cp1252'))

    def test_ops_from_standard_input_and_from_a_file_go_with_the_transition(self):
        """D2-05: --ops - (UTF-8 standard input) and --ops-file carry the ops of a grouped write."""
        ops = json.dumps([set_op('state.next_action', 'préparer la suite')], ensure_ascii=False).encode('utf-8')
        head = ('--actor', OWNER, '--expect-revision', 0, '--transition', 'ready')
        self.preparing()
        with self.stdin(ops):
            self.ok('write', self.wave_path, *head, '--ops', '-')
        state = self.doc()['state']
        self.assertEqual((state['phase'], state['next_action']), ('ready', 'préparer la suite'))
        self.preparing()
        ops_file = self.root / 'ops.json'
        ops_file.write_bytes(ops)
        self.ok('write', self.wave_path, *head, '--ops-file', ops_file)
        state = self.doc()['state']
        self.assertEqual((state['phase'], state['next_action']), ('ready', 'préparer la suite'))

    def test_malformed_ops_from_both_sources_are_refused_on_form(self):
        """D2-05: "bad" and [{}] read from standard input or a file fail on form, the state untouched."""
        self.preparing()
        ops_file = self.root / 'ops.json'
        head = ('write', self.wave_path, '--actor', OWNER, '--expect-revision', 0, '--transition', 'ready')
        for data, fragment in ((b'"bad"', 'ops must be a nonempty list'), (b'[{}]', 'invalid op: {}')):
            ops_file.write_bytes(data)
            before = self.snapshot()
            with self.stdin(data):
                from_stdin = self.run_cli(*head, '--ops', '-')
            for code, result in (from_stdin, self.run_cli(*head, '--ops-file', ops_file)):
                self.assertEqual(code, 1, result)
                self.assertNotIn('internal', result)
                self.assertIn(fragment, result['error'])
                self.assertNotIn('KeyError', result['error'])
            self.assertEqual(self.snapshot(), before)


class Attachment(TransitionBase):
    """D1-08: the guard of guarded_write on an attachment that changes journal, untouched by the grouped write."""

    def setUp(self):
        super().setUp()
        self.wave = self.detached()
        p = program()
        p['outcomes'][0]['state_ref'] = 'waves/w1/wave.json'
        self.write(self.program_path, p)
        self.attach = [set_op('program_ref', '../../program.json')]
        self.local, self.shared = self.wave.parent, self.root

    def receive(self, event):
        self.ok('event', self.wave, '--actor', OWNER, '--id', event, '--kind', 'completion')

    def test_attaching_with_applies_event_is_refused_without_any_write(self):
        """D1-08: --applies-event in the write that changes journal is refused, wave and journals untouched."""
        self.receive('task-1:run-1')
        self.assertTrue(self.journal(self.local) and not self.journal(self.shared))
        for extra in ((), ('--transition', 'preparing')):
            with self.subTest(extra=extra):
                result = self.refused_unchanged(ATTACH_REFUSAL, self.wave, '--applies-event', 'task-1:run-1', *extra,
                                                ops=self.attach)
                self.assertEqual(result['error'], ATTACH_REFUSAL)
        self.assertIsNone(self.doc(self.wave)['program_ref'])

    def test_attaching_with_record_event_keeps_the_signal_received_and_unapplied(self):
        """D1-08: --record-event records the signal first; the refused write leaves it received, never applied."""
        wave_before = self.wave.read_bytes()
        code, result = self.write_cli(self.wave, '--record-event', 'task-2:run-1', '--kind', 'completion',
                                      '--transition', 'preparing', ops=self.attach)
        self.assertEqual(code, 1, result)
        self.assertIn(ATTACH_REFUSAL, result['error'])
        self.assertIn('event task-2:run-1 is recorded and stays unapplied', result['error'])
        self.assertEqual(self.wave.read_bytes(), wave_before)
        entries = self.journal(self.local)
        self.assertEqual([e['id'] for e in entries if e.get('kind', '').startswith('event:')], ['task-2:run-1'])
        self.assertFalse([e for e in entries if e.get('applies_event') or e.get('op_kind') == 'write'])
        self.assertEqual(self.journal(self.shared), [])

    def test_attaching_without_event_succeeds_with_the_phase_change(self):
        """(3+4): attachment and planning -> preparing in one revision; a later signal applies in a write of its own."""
        result = self.accepted(self.wave, '--transition', 'preparing', ops=self.attach)
        w = self.doc(self.wave)
        self.assertEqual((w['program_ref'], w['state']['phase'], w['revision']), ('../../program.json', 'preparing', 1))
        self.assertNotIn('events_not_carried', result)
        commit = [e for e in self.journal(self.local) if e.get('commits')][-1]
        self.assertEqual((commit['kind'], commit['detail']), ('write', {'reason': None, 'transition': 'preparing'}))
        self.assertEqual(self.journal(self.shared), [])  # the attachment commits in the journal it leaves
        self.receive('task-1:run-1')
        self.ok('write', self.wave, '--actor', OWNER, '--expect-revision', 1, '--applies-event', 'task-1:run-1',
                '--ops', json.dumps([set_op('state.next_action', 'signal applied after the attachment')]))
        self.assertEqual([e['applies_event'] for e in self.journal(self.shared) if e.get('applies_event')],
                         ['task-1:run-1'])


class CrossReferences(TransitionBase):
    """Contract B.1: both cross-reference reads refuse a write, which never passes --check-paths."""

    def test_a_state_ref_to_a_missing_wave_is_refused(self):
        self.refused_unchanged('B: state_ref not found inside program directory', self.program_path,
                               ops=[update('outcomes', 'id', 'B', state_ref='waves/missing/wave.json')])
        self.assertIsNone(self.doc(self.program_path)['outcomes'][1]['state_ref'])

    def test_b_program_ref_to_a_program_that_does_not_reference_the_wave_is_refused(self):
        other = self.root / 'waves/b/wave.json'
        other.parent.mkdir()
        w = wave2('planning')
        w['program_ref'] = None
        self.write(other, w)
        for extra in ((), ('--transition', 'preparing')):
            with self.subTest(extra=extra):
                self.refused_unchanged(BACK_REFERENCE, other, *extra, ops=[set_op('program_ref', '../../program.json')])
        self.assertIsNone(self.doc(other)['program_ref'])
        self.assertEqual(rc.validate_wave2(dict(w, program_ref='../../program.json'), other.parent, False, other),
                         [BACK_REFERENCE])


class JournalDetail(TransitionBase):
    def commit(self):
        """The commit line of the last write (kind write, naming the prepare line it commits)."""
        entry = [e for e in self.journal(self.root) if e.get('commits')][-1]
        self.assertEqual(entry['kind'], 'write')
        return entry['detail']

    def pending(self, corr):
        self.ok('intent', self.wave_path, 'add', '--actor', OWNER, '--expect-revision', self.rev(self.wave_path),
                '--correlation', corr, '--op', 'write', '--target', 'T')

    def test_detail_keeps_its_shape_without_transition(self):
        """Contract A.3 (D2-05): without --transition the commit line carries the historical detail."""
        self.preparing()
        ops = [set_op('state.next_action', 'next')]
        self.accepted(self.wave_path, ops=ops)
        self.assertIsNone(self.commit())
        self.accepted(self.wave_path, '--reason', 'why', ops=ops)
        self.assertEqual(self.commit(), 'why')
        self.pending('c1')
        self.accepted(self.wave_path, '--reason', 'why', '--resolve-intent', 'c1', '--status', 'absent')
        self.assertEqual(self.commit(), {'reason': 'why', 'correlation': 'c1', 'status': 'absent'})

    def test_detail_names_the_transition_when_one_is_asked(self):
        """Contract A.3 (D2-05): with --transition the commit line carries an object naming it."""
        self.preparing()
        self.accepted(self.wave_path, '--transition', 'ready', '--reason', 'why',
                      ops=[set_op('state.next_action', 'next')])
        self.assertEqual(self.commit(), {'reason': 'why', 'transition': 'ready'})
        self.accepted(self.wave_path, '--transition', 'preparing')
        self.assertEqual(self.commit(), {'reason': None, 'transition': 'preparing'})
        self.pending('c1')
        self.accepted(self.wave_path, '--transition', 'ready', '--resolve-intent', 'c1', '--status', 'absent')
        self.assertEqual(self.commit(), {'reason': None, 'transition': 'ready', 'correlation': 'c1', 'status': 'absent'})
        prepare = [e for e in self.journal(self.root) if e.get('kind') == 'prepare'][-1]
        self.assertEqual(prepare['op_kind'], 'write')
        self.assertNotIn('detail', prepare)
