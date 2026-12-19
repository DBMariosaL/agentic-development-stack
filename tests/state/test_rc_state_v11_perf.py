"""v11 journal discovery: participating_journals computes the identity of the state file once per journal and
resolves each listed reference once, with the journals found, the order of the diagnostics and the re-reads under
lock all unchanged; the form of an op is checked by one rule; write --help says when --next-action prevails."""
import json
import pathlib
import subprocess
import sys
from pathlib import Path
from unittest import mock

from test_rc_state import OWNER, SCRIPT, Base, program, rc, wave2

NUL_REF = 'bad\x00'


def reference_participating_journals(path, doc):
    """The discovery as written before this change: the identity recomputed and every reference resolved again
    for each prepare."""
    path = Path(path).resolve()
    found = {rc.journal_path(path, doc), rc.local_journal(path)}
    own_tree = {folder / 'journal.jsonl' for folder in path.parents}
    for j in list(found):
        for e in rc.read_journal(j):
            if e.get('kind') == 'prepare' and e.get('wave') == rc.wave_identity(path, j):
                listed = {(path.parent / x).resolve() for x in e.get('journals') or []}
                found.update(x for x in listed & own_tree if x.is_file())
    return sorted(found, key=str)


class PerfBase(Base):
    def setUp(self):
        super().setUp()
        self.wave = self.wave_path.resolve()
        self.shared = self.wave.parents[2] / 'journal.jsonl'   # journal of the program the wave is attached to
        self.local = self.wave.parent / 'journal.jsonl'
        self.middle = self.wave.parents[1] / 'journal.jsonl'   # the only ancestor folder between the two

    def lines(self, jpath, *entries):
        jpath.parent.mkdir(parents=True, exist_ok=True)
        with open(jpath, 'a', encoding='utf-8', newline='\n') as stream:
            for entry in entries:
                stream.write(json.dumps(entry) + '\n')

    def prepare(self, jpath, op_id, journals, target=None):
        entry = {'id': op_id, 'kind': 'prepare', 'wave': rc.wave_identity(target or self.wave, jpath)}
        return entry if journals is ... else dict(entry, journals=journals)

    def rewrite(self, jpath, *entries):
        if jpath.exists():
            jpath.unlink()
        self.lines(jpath, *entries)


class Discovery(PerfBase):
    def test_same_journals_as_before_and_one_identity_per_journal_holding_prepares(self):
        root = self.wave.parents[2]
        path = root / 'l1/l2/l3/l4/wave.json'
        path.parent.mkdir(parents=True)
        doc = dict(wave2(), program_ref='../../../../program.json')
        self.write(path, doc)
        shared, local = root / 'journal.jsonl', path.parent / 'journal.jsonl'
        listed_ancestor, absent_ancestor = root / 'l1/journal.jsonl', root / 'l1/l2/journal.jsonl'
        other_wave_only, outside = root / 'l1/l2/l3/journal.jsonl', root / 'other/journal.jsonl'
        for jpath in (listed_ancestor, other_wave_only, outside):
            self.lines(jpath, {'id': 'note', 'kind': 'event'})
        self.assertEqual((rc.journal_path(path, doc), rc.local_journal(path)), (shared, local))
        self.lines(
            shared,
            self.prepare(shared, 'p1', ['../../../journal.jsonl', '../../../journal.jsonl', str(listed_ancestor)], path),
            {'id': 'c1', 'kind': 'commit', 'commits': 'p1'},
            self.prepare(shared, 'p2', None, path),
            self.prepare(shared, 'p3', ..., path),
            self.prepare(shared, 'p4', ['../../journal.jsonl', str(outside), '../../../journal.jsonl'], path),
            dict(self.prepare(shared, 'p5', ['../journal.jsonl'], path), wave='l1/l2/l3/elsewhere/wave.json'),
            self.prepare(shared, 'p6', [], path))
        self.lines(local, {'id': 'e1', 'kind': 'event'}, {'id': 'c9', 'kind': 'commit', 'commits': 'gone'})
        self.assertFalse(absent_ancestor.exists())
        expected = sorted([shared, local, listed_ancestor], key=str)
        self.assertEqual(reference_participating_journals(path, doc), expected)
        with mock.patch.object(rc, 'wave_identity', wraps=rc.wave_identity) as identity:
            self.assertEqual(rc.participating_journals(path, doc), expected)
        self.assertEqual(identity.call_args_list, [mock.call(path, shared)])   # none for the journal without prepare
        self.lines(local, self.prepare(local, 'q1', ['../../../journal.jsonl'], path),
                   self.prepare(local, 'q2', ['../journal.jsonl', '../../../journal.jsonl'], path))
        expected = sorted([shared, local, listed_ancestor, other_wave_only], key=str)
        self.assertEqual(reference_participating_journals(path, doc), expected)
        with mock.patch.object(rc, 'wave_identity', wraps=rc.wave_identity) as identity:
            self.assertEqual(rc.participating_journals(path, doc), expected)
        self.assertEqual(sorted(identity.call_args_list, key=str),
                         sorted([mock.call(path, shared), mock.call(path, local)], key=str))
        for jpath in (shared, local):
            jpath.unlink()
        with mock.patch.object(rc, 'wave_identity', wraps=rc.wave_identity) as identity:
            self.assertEqual(rc.participating_journals(path, doc), sorted([shared, local], key=str))
        self.assertEqual(identity.call_count, 0)                                # absent journals

    def test_resume_stops_on_the_first_wave_journal_before_reading_the_next_wave(self):
        doc = program()
        doc['outcomes'][0]['state_ref'] = 'waves/w01/wave.json'
        doc['outcomes'][1].update(status='admitted', state_ref='waves/w02/wave.json', depends_on=[])
        self.write(self.program_path, doc)
        journals = {}
        for name in ('w01', 'w02'):
            folder = self.root / 'waves' / name
            folder.mkdir()
            self.write(folder / 'wave.json', dict(wave2(), program_ref=None))
            journals[name] = folder / 'journal.jsonl'
        self.lines(journals['w01'], {'id': 'p1', 'kind': 'prepare', 'wave': 'wave.json', 'journals': [3]})
        journals['w02'].write_bytes(b'{"id": "half-writ')
        code, result = self.run_cli('resume', self.program_path)
        self.assertEqual(code, 1, result)
        self.assertIn(f'journal {journals["w01"].resolve()} line 1 has malformed fields: journals', result['error'])
        self.assertNotIn('is not valid JSON', result['error'])
        self.assertNotIn(str(journals['w02'].resolve()), result['error'])

    def test_first_diagnostic_follows_the_order_in_which_the_journals_are_visited(self):
        doc = wave2()
        first, second = list({rc.journal_path(self.wave, doc), rc.local_journal(self.wave)})
        self.assertEqual({first, second}, {self.shared, self.local})
        unreadable = {'id': 'p2', 'kind': 'prepare', 'wave': 'any', 'journals': False}
        self.rewrite(first, self.prepare(first, 'p1', [NUL_REF]))
        self.rewrite(second, unreadable)
        with self.assertRaises(ValueError) as caught:
            rc.participating_journals(self.wave, doc)
        self.assertNotIsInstance(caught.exception, rc.StateError)
        self.rewrite(first, unreadable)
        self.rewrite(second, self.prepare(second, 'p1', [NUL_REF]))
        with self.assertRaises(rc.StateError) as caught:
            rc.participating_journals(self.wave, doc)
        self.assertIn(f'journal {first} line 1 has malformed fields: journals (bool)', str(caught.exception))

    def test_every_reference_of_a_prepare_is_resolved_before_any_listed_journal_is_probed(self):
        real = pathlib.Path.is_file

        def is_file(path):
            if path == self.middle:
                raise PermissionError(13, 'synthetic refusal')
            return real(path)
        for journals, error in ((['../journal.jsonl'], PermissionError), ([NUL_REF], ValueError),
                                (['../journal.jsonl', NUL_REF], ValueError)):
            with self.subTest(journals=journals):
                self.rewrite(self.shared, self.prepare(self.shared, 'p1', journals))
                for discover in (reference_participating_journals, rc.participating_journals):
                    with mock.patch.object(pathlib.Path, 'is_file', is_file), self.assertRaises(error) as caught:
                        discover(self.wave, wave2())
                    self.assertIs(type(caught.exception), error)


class RereadUnderLock(PerfBase):
    def test_write_refuses_a_prepare_that_appears_after_discovery_and_before_the_journal_lock(self):
        self.lines(self.shared, {'id': 'e0', 'kind': 'event'})
        lock_file = Path(str(self.shared) + '.lock')
        injected = self.prepare(self.shared, 'z', ['../../journal.jsonl'])
        real_read, real_lock, seen, at_injection = rc.read_journal, rc.Lock, [], []

        def read_journal(jpath):
            if Path(jpath) == self.shared:
                seen.append(lock_file.exists())
            return real_read(jpath)

        class InjectingLock(real_lock):
            def __enter__(lock):
                if lock.path == lock_file and not at_injection:
                    at_injection.append(lock_file.exists())
                    self.lines(self.shared, injected)
                return super().__enter__()
        before = self.wave_path.read_bytes()
        with mock.patch.object(rc, 'read_journal', read_journal), mock.patch.object(rc, 'Lock', InjectingLock):
            code, result = self.run_cli('write', self.wave_path, '--actor', OWNER, '--expect-revision', 0, '--ops',
                                        '[{"op":"set","path":"state.next_action","value":"after the race"}]')
        self.assertEqual(code, 1, result)
        self.assertIn('unresolved state operation z on waves/a/wave.json', result['error'])
        self.assertEqual(at_injection, [False])
        self.assertEqual(seen, [False, True])          # discovery without the lock, then the re-read under it
        self.assertEqual(self.wave_path.read_bytes(), before)
        self.assertFalse(lock_file.exists())
        self.assertEqual([e['id'] for e in real_read(self.shared)], ['e0', 'z'])   # nothing journaled by the refusal

    def test_resume_reports_a_prepare_in_an_ancestor_journal_created_just_before_discovery(self):
        self.lines(self.shared, self.prepare(self.shared, 'p1', ['../journal.jsonl']),
                   {'id': 'c1', 'kind': 'commit', 'commits': 'p1', 'wave': 'waves/a/wave.json'})
        quiet_code, quiet = self.run_cli('resume', self.program_path)
        self.assertEqual((quiet_code, quiet['uncertain_operations']), (0, []), quiet)
        self.assertFalse(self.middle.exists())
        real, created = rc.participating_journals, []

        def discover(path, doc):
            if not created:
                created.append(self.middle.exists())
                self.lines(self.middle, self.prepare(self.middle, 'z', ['journal.jsonl']))
            return real(path, doc)
        with mock.patch.object(rc, 'participating_journals', discover):
            code, result = self.run_cli('resume', self.program_path)
        self.assertEqual(created, [False])
        self.assertEqual(code, 1, result)
        self.assertEqual([(op['id'], op['wave'], Path(op['journal'])) for op in result['uncertain_operations']],
                         [('z', 'a/wave.json', self.middle)])


class OpFormAndHelp(PerfBase):
    def test_an_op_without_form_is_refused_alike_with_and_without_transition(self):
        before = self.wave_path.read_bytes()
        argv = ('write', self.wave_path, '--actor', OWNER, '--expect-revision', 0, '--ops', '[{}]')
        plain = self.refused('invalid op: {}', *argv)
        with_transition = self.refused('invalid op: {}', *argv, '--transition', 'preparing')
        self.assertEqual(plain['error'], 'invalid op: {}')
        self.assertEqual(with_transition['error'], plain['error'])
        self.assertEqual(self.wave_path.read_bytes(), before)
        self.assertFalse(self.shared.exists())

    def test_write_help_says_next_action_prevails_only_if_nonempty(self):
        done = subprocess.run([sys.executable, '-B', str(SCRIPT), 'write', '--help'], capture_output=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        text = ' '.join(done.stdout.decode('utf-8').split())
        option = text[text.index('--next-action NEXT_ACTION '):]
        self.assertTrue(option.startswith('--next-action NEXT_ACTION with --transition: state.next_action, '
                                          'prevailing over the ops if nonempty'), option[:160])
