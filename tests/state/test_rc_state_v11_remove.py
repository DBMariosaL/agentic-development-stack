"""v11 targeted removal of one list item: write --ops [{"op":"remove","path":...,"match":{...}}]."""
import json

from test_rc_state import OWNER, Base, program, rc, wave2

BENCH_ACTOR = 'pilot:bench-owner'
BENCH_SPEC = {
    'mandate': {'ref': 'bench-mandate.md', 'scope': ['synthetic bench outcome'],
                'exclusions': ['no external side effects'], 'end_criteria': 'outcome accepted with verified review'},
    'outcomes': [{'id': 'O1', 'outcome': 'Synthetic benchmark outcome', 'next_action': 'prepare wave'}],
    'decisions_pending': [
        {'id': f'D{n}', 'question': f'Q{n}', 'option': option, 'effects': f'E{n}',
         'recommendation': f'{option[0]} because bench fixture', 'suspends': []}
        for n, option in ((1, 'A/B'), (2, 'C/D'), (3, 'E/F'))],
}
HOLD = {'kind': 'human', 'detail': 'licence unknown', 'trigger': 'owner answers'}


def decision(ident, option, suspends=()):
    return {'id': ident, 'question': f'Question {ident}?', 'option': option, 'effects': 'synthetic effect',
            'recommendation': 'keep it because synthetic', 'suspends': list(suspends)}


def remove(path, match):
    return {'op': 'remove', 'path': path, 'match': match}


class RemoveBase(Base):
    def edit(self, path, *ops, actor=OWNER):
        return self.run_cli('write', path, '--actor', actor, '--expect-revision', self.rev(path),
                            '--ops', json.dumps(ops))

    def snapshot(self):
        """Bytes of every state file and journal of the fixture: a refused write must leave them all as they were."""
        return {str(p.relative_to(self.root)): p.read_bytes() for p in sorted(self.root.rglob('*')) if p.is_file()}

    def refused_unchanged(self, fragment, path, *ops):
        before = self.snapshot()
        code, result = self.edit(path, *ops)
        self.assertEqual(code, 1, result)
        self.assertIn(fragment, result['error'])
        self.assertEqual(self.snapshot(), before)

    def accepted(self, path, *ops):
        code, result = self.edit(path, *ops)
        self.assertEqual(code, 0, result)
        return json.loads(path.read_text(encoding='utf-8'))

    def probes(self, items):
        """A wave whose free field envelope.probes holds a list of objects the format does not constrain."""
        w = wave2()
        w['envelope']['probes'] = items
        self.write(self.wave_path, w)


class CanonicalFixture(RemoveBase):
    def test_c2_remove_decision_costs_64_bytes_and_keeps_the_other_decisions_in_order(self):
        """Rule: one pending decision leaves without resending the list, and the state stays valid."""
        bench = self.root / 'bench'
        bench.mkdir()
        path, spec = bench / 'program.json', bench / 'spec.json'
        spec.write_text(json.dumps(BENCH_SPEC), encoding='utf-8')
        self.ok('init', path, '--kind', 'program', '--actor', BENCH_ACTOR, '--role', 'pilot', '--spec', spec)
        self.assertEqual(len(path.read_bytes()), 1278)
        payload = json.dumps([remove('decisions_pending', {'id': 'D2'})], ensure_ascii=False, separators=(',', ':'))
        self.assertEqual(payload, '[{"op":"remove","path":"decisions_pending","match":{"id":"D2"}}]')
        self.assertEqual(len(payload.encode('utf-8')), 64)
        self.assertLessEqual(len(payload.encode('utf-8')), 110)
        result = self.ok('write', path, '--actor', BENCH_ACTOR, '--expect-revision', 0, '--ops', payload)
        self.assertEqual(result['revision'], 1)
        doc = json.loads(path.read_text(encoding='utf-8'))
        self.assertEqual([d['id'] for d in doc['decisions_pending']], ['D1', 'D3'])
        self.assertEqual(doc['decisions_pending'], [BENCH_SPEC['decisions_pending'][0], BENCH_SPEC['decisions_pending'][2]])
        self.assertEqual(len(path.read_bytes()), 1105)
        check = self.ok('check', path, '--check-paths')
        self.assertEqual((check['valid'], check['errors']), (True, []))


class ExactMatch(RemoveBase):
    def test_a_missing_key_never_matches_null_and_an_explicit_null_does(self):
        """Rule: match names a value the item really holds; an absent key is not null."""
        self.probes([{'id': 'A'}, {'note': 'no id'}])
        self.refused_unchanged('remove on envelope.probes must match exactly one item, matched 0', self.wave_path,
                               remove('envelope.probes', {'id': None}))
        self.probes([{'id': 'A'}, {'note': 'no id'}, {'id': None, 'note': 'explicit null'}])
        doc = self.accepted(self.wave_path, remove('envelope.probes', {'id': None}))
        self.assertEqual(doc['envelope']['probes'], [{'id': 'A'}, {'note': 'no id'}])

    def test_a_boolean_never_matches_a_number_at_any_depth(self):
        """Rule: true is not 1 and false is not 0, in the item, in a nested object or in a nested list."""
        cases = (({'flag': True}, {'flag': 1}), ({'flag': 1}, {'flag': True}),
                 ({'flag': False}, {'flag': 0}), ({'flag': 0}, {'flag': False}),
                 ({'flag': 1}, {'flag': 1.0}),
                 ({'cfg': {'flag': True}}, {'cfg': {'flag': 1}}), ({'cfg': {'flag': 0}}, {'cfg': {'flag': False}}),
                 ({'seq': [True, 2]}, {'seq': [1, 2]}), ({'seq': [{'flag': 1}]}, {'seq': [{'flag': True}]}),
                 ({'cfg': {'flag': True}}, {'cfg': {'flag': True, 'more': 1}}), ({'seq': [1, 2]}, {'seq': [1]}))
        for held, match in cases:
            with self.subTest(held=held, match=match):
                self.probes([dict(held, id='A'), {'id': 'B'}])
                self.refused_unchanged('matched 0', self.wave_path, remove('envelope.probes', match))
        for held in ({'flag': True}, {'flag': 0}, {'cfg': {'flag': True}}, {'seq': [True, {'flag': 0}]}):
            with self.subTest(held=held):
                self.probes([{'id': 'B'}, dict(held, id='A'), {'id': 'C'}])
                doc = self.accepted(self.wave_path, remove('envelope.probes', held))
                self.assertEqual(doc['envelope']['probes'], [{'id': 'B'}, {'id': 'C'}])

    def test_update_keeps_its_historical_loose_match(self):
        """Rule: remove is strict without changing update, whose match still reads a missing key as null."""
        self.probes([{'id': 'A'}, {'note': 'no id'}])
        doc = self.accepted(self.wave_path, {'op': 'update', 'path': 'envelope.probes', 'match': {'id': None},
                                             'value': {'seen': True}})
        self.assertEqual(doc['envelope']['probes'], [{'id': 'A'}, {'note': 'no id', 'seen': True}])


class Refusals(RemoveBase):
    def setUp(self):
        super().setUp()
        p = program()
        p['decisions_pending'] = [decision('D1', 'shared option'), decision('D2', 'shared option'),
                                  decision('D3', 'other option')]
        self.write(self.program_path, p)
        self.assertEqual(self.ok('check', self.program_path)['errors'], [])

    def test_zero_or_several_matches_are_refused(self):
        """Rule: remove deletes exactly one item, never none and never several."""
        self.refused_unchanged('remove on decisions_pending must match exactly one item, matched 0',
                               self.program_path, remove('decisions_pending', {'id': 'D9'}))
        self.refused_unchanged('remove on decisions_pending must match exactly one item, matched 2',
                               self.program_path, remove('decisions_pending', {'option': 'shared option'}))
        doc = self.accepted(self.program_path, remove('decisions_pending', {'id': 'D2', 'option': 'shared option'}))
        self.assertEqual([d['id'] for d in doc['decisions_pending']], ['D1', 'D3'])

    def test_contract_violations_are_refused(self):
        """Rule: remove takes a list path outside tool-managed fields and a nonempty match object, never a value."""
        need = 'remove needs a list path and a nonempty match'
        cases = ((need + ': status_reason', {'op': 'remove', 'path': 'status_reason', 'match': {'id': 'D1'}}),
                 (need + ': mandate', {'op': 'remove', 'path': 'mandate', 'match': {'ref': 'synthetic mandate'}}),
                 ('owner is managed by claim/migrate, not by ops', {'op': 'remove', 'path': 'owner', 'match': {'role': 'pilot'}}),
                 ('owner.ref is managed by claim/migrate, not by ops', {'op': 'remove', 'path': 'owner.ref', 'match': {'a': 1}}),
                 ('revision is managed by claim/migrate, not by ops', {'op': 'remove', 'path': 'revision', 'match': {'a': 1}}),
                 (need + ': decisions_pending', {'op': 'remove', 'path': 'decisions_pending'}),
                 (need + ': decisions_pending', {'op': 'remove', 'path': 'decisions_pending', 'match': {}}),
                 (need + ': decisions_pending', {'op': 'remove', 'path': 'decisions_pending', 'match': None}),
                 (need + ': decisions_pending', {'op': 'remove', 'path': 'decisions_pending', 'match': 'D1'}),
                 (need + ': decisions_pending', {'op': 'remove', 'path': 'decisions_pending', 'match': [{'id': 'D1'}]}),
                 ('remove takes path and match, not value',
                  {'op': 'remove', 'path': 'decisions_pending', 'match': {'id': 'D1'}, 'value': None}),
                 ('remove takes path and match, not value',
                  {'op': 'remove', 'path': 'decisions_pending', 'match': {'id': 'D1'}, 'value': {'id': 'D1'}}),
                 ('path not found: nowhere', {'op': 'remove', 'path': 'nowhere', 'match': {'id': 'D1'}}),
                 ('outcomes is a list; a path cannot index a list item',
                  {'op': 'remove', 'path': 'outcomes.resources', 'match': {'id': 'A'}}))
        for fragment, op in cases:
            with self.subTest(op=op):
                self.refused_unchanged(fragment, self.program_path, op)

    def test_a_refused_remove_cancels_the_whole_write(self):
        """Rule: ops of one write apply together or not at all, a valid remove included."""
        self.refused_unchanged('matched 0', self.program_path, remove('decisions_pending', {'id': 'D1'}),
                               remove('decisions_pending', {'id': 'D1'}))


class Guards(RemoveBase):
    def test_removing_an_outcome_is_refused(self):
        """Rule: an outcome is closed with abandoned and a source, never deleted."""
        self.refused_unchanged('outcome B removed (close it with abandoned and a source)', self.program_path,
                               remove('outcomes', {'id': 'B'}))

    def test_removing_an_actor_or_an_intent_is_refused(self):
        """Rule: actors and intents are the trace of runtime calls; ops never delete them."""
        self.ok('intent', self.wave_path, 'add', '--actor', OWNER, '--expect-revision', 0,
                '--correlation', 'r1', '--op', 'launch', '--target', 'reviewer-A')
        self.refused_unchanged('intent r1 changes only through intent resolve or write --resolve-intent',
                               self.wave_path, remove('intents', {'correlation': 'r1'}))
        self.ok('intent', self.wave_path, 'resolve', '--actor', OWNER, '--expect-revision', 1,
                '--correlation', 'r1', '--status', 'confirmed', '--result-ref', 'task-9', '--role', 'reviewer')
        self.assertEqual([a['correlation'] for a in json.loads(self.wave_path.read_text(encoding='utf-8'))['actors']],
                         ['r1'])
        self.refused_unchanged('actor r1 removed (keep actors; mark their status)', self.wave_path,
                               remove('actors', {'correlation': 'r1'}))
        self.refused_unchanged('intent r1 changes only through intent resolve or write --resolve-intent',
                               self.wave_path, remove('intents', {'correlation': 'r1'}))


class SuspendingDecision(RemoveBase):
    def setUp(self):
        super().setUp()
        p = program()
        p['outcomes'][1].update(depends_on=[], waiting_on=HOLD)
        p['outcomes'].append({'id': 'C', 'outcome': 'Lot C', 'depends_on': [], 'status': 'pending', 'state_ref': None,
                              'waiting_on': None, 'resources': [], 'next_action': 'admit C'})
        p['decisions_pending'] = [decision('D1', 'use it under MIT', suspends=['B']), decision('D2', 'other option')]
        self.write(self.program_path, p)
        self.assertEqual(self.ok('check', self.program_path)['errors'], [])
        self.assertEqual(self.ok('ready', self.program_path)['ready'], ['C'])

    def test_decision_and_its_human_wait_leave_in_one_write(self):
        """Rule: an answered decision leaves with the human wait it justified, in a single revision."""
        doc = self.accepted(self.program_path, remove('decisions_pending', {'id': 'D1'}),
                            {'op': 'update', 'path': 'outcomes', 'match': {'id': 'B'}, 'value': {'waiting_on': None}})
        self.assertEqual(([d['id'] for d in doc['decisions_pending']], doc['outcomes'][1]['waiting_on'], doc['status'],
                          doc['revision']), (['D2'], None, 'active', 1))
        check = self.ok('check', self.program_path)
        self.assertEqual((check['valid'], check['errors']), (True, []))

    def test_removing_the_decision_alone_leaves_an_orphan_human_wait_and_is_refused(self):
        """Rule: a human wait always names a pending decision that suspends it."""
        self.refused_unchanged('B: human wait requires a pending decision that suspends it', self.program_path,
                               remove('decisions_pending', {'id': 'D1'}))


class Helper(RemoveBase):
    def test_exact_json_equal_separates_types_and_compares_containers_in_depth(self):
        """Rule: the comparison used by remove is JSON-exact, so a match never widens by Python coercion."""
        same = ((None, None), ('a', 'a'), (1, 1), (1.5, 1.5), (True, True), (False, False),
                ({'a': [1, {'b': None}]}, {'a': [1, {'b': None}]}), ([], []), ({}, {}))
        different = ((True, 1), (1, True), (False, 0), (0, False), (1, 1.0), (None, False), (None, 0), ('1', 1),
                     ([], {}), ([1], [1, 2]), ({'a': 1}, {'a': 1, 'b': 2}), ({'a': 1}, {'b': 1}),
                     ({'a': [True]}, {'a': [1]}), ([{'a': 0}], [{'a': False}]))
        for a, b in same:
            self.assertTrue(rc._exact_json_equal(a, b), (a, b))
        for a, b in different:
            self.assertFalse(rc._exact_json_equal(a, b), (a, b))
