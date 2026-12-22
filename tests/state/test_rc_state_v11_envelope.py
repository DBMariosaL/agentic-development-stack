"""v11 opt-in bound of candidate review rounds (envelope.max_candidate_rounds, envelope.overrides) and non-blocking
size warnings (size_warnings) in check and resume."""
import json

from test_rc_state import OWNER, Base, program, rc, wave2

AUTHORITY, REASON = 'owner decision of the day', 'a late finding needs one more round'


def cand(seq):
    return {'seq': seq, 'ref': f'm{seq}', 'artifact': 'manifest', 'sha256': f'{seq:064x}'}


def review(seq, status='done', reference=None):
    return {'artifact': 'manifest', 'sha256': 'c' * 64 if seq is None else f'{seq:064x}', 'status': status,
            'disposition': 'no finding', 'reference': reference or f'review-{seq}.md', 'candidate_seq': seq}


def override(new_limit, authority=AUTHORITY, reason=REASON, **extra):
    return dict({'authority': authority, 'reason': reason, 'new_limit': new_limit}, **extra)


def line(entry):
    return rc._override_decision(entry)


def set_op(path, value):
    return {'op': 'set', 'path': path, 'value': value}


def append(path, value):
    return {'op': 'append', 'path': path, 'value': value}


def freeze(seq):
    return set_op('candidate', cand(seq))


class EnvelopeBase(Base):
    def wave(self, limit=None, seq=3, done=(1, 2, 3), reason='at most 3 rounds of candidate review', **envelope):
        """A detached launched wave with `seq` as frozen candidate and one done review per seq of `done`."""
        w = wave2()
        w.update(program_ref=None, candidate=cand(seq) if seq else None, reviews=[review(s) for s in done])
        w['envelope'] = dict({'reason': reason}, **envelope)
        if limit is not None:
            w['envelope']['max_candidate_rounds'] = limit
        self.write(self.wave_path, w)
        return w

    def doc(self, path=None):
        return json.loads((path or self.wave_path).read_text(encoding='utf-8'))

    def edit(self, *ops, path=None):
        path = path or self.wave_path
        return self.run_cli('write', path, '--actor', OWNER, '--expect-revision', self.rev(path),
                            '--ops', json.dumps(ops))

    def grant(self, entry):
        """The two ops of one override: the entry at the end of the list and its exact decisions line."""
        recorded = self.doc()['envelope'].get('overrides') or []
        return set_op('envelope.overrides', recorded + [entry]), append('decisions', line(entry))

    def snapshot(self):
        """Bytes of every state file and journal of the fixture: a refused write leaves them all as they were."""
        return {str(p.relative_to(self.root)): p.read_bytes() for p in sorted(self.root.rglob('*')) if p.is_file()}

    def accepted(self, *ops, path=None):
        code, result = self.edit(*ops, path=path)
        self.assertEqual(code, 0, result)
        return self.doc(path)

    def refused_unchanged(self, fragments, *ops):
        """Exit 1, a clean refusal (never an internal error) naming each fragment, state and journal untouched."""
        before = self.snapshot()
        code, result = self.edit(*ops)
        self.assertEqual(code, 1, result)
        self.assertNotIn('internal', result)
        for fragment in [fragments] if isinstance(fragments, str) else fragments:
            self.assertIn(fragment, result['error'])
        for marker in ('Traceback', 'TypeError', 'KeyError'):
            self.assertNotIn(marker, result['error'])
        self.assertEqual(self.snapshot(), before)


class RoundsPerLot(EnvelopeBase):
    """A bounded wave of lots A and B under envelope.rounds_per_batch: rounds count per lot named in batch."""

    def lots(self, *rounds, limit=2):
        """Rounds are the lots of the reviewed candidates 1, 2, ...; the last one is the current candidate."""
        w = self.wave(limit, seq=len(rounds), done=(), rounds_per_batch=True)
        w['socles'] = [dict(w['socles'][0], id=lot, depends_on=[], consumption_dependencies=[]) for lot in 'AB']
        w['batches'] = [['A', 'B']]
        w['reviews'] = [dict(review(seq), **({'batch': lot} if lot else {})) for seq, lot in enumerate(rounds, 1)]
        if rounds[-1]:
            w['candidate']['batch'] = rounds[-1]
        self.write(self.wave_path, w)
        return w

    def freeze(self, seq, lot=None):
        return set_op('candidate', dict(cand(seq), **({'batch': lot} if lot else {})))

    def test_a_lot_at_its_limit_leaves_the_other_lot_and_the_whole_wave_open(self):
        for lot, fragment in (('B', None), (None, None), ('A', '2 evaluated candidate rounds reach the limit 2')):
            with self.subTest(lot=lot):
                self.lots('A', 'A')
                if fragment:
                    self.refused_unchanged((fragment, 'counted for batch "A"'), self.freeze(3, lot))
                else:
                    self.accepted(self.freeze(3, lot))

    def test_a_round_without_lot_counts_for_every_lot(self):
        """Naming lots midway resets nothing, and an integrated round is charged to each lot."""
        self.lots(None, None)
        self.refused_unchanged('2 evaluated candidate rounds reach the limit 2', self.freeze(3, 'A'))
        self.lots('A', None)
        self.refused_unchanged('2 evaluated candidate rounds reach the limit 2', self.freeze(3, 'A'))
        self.accepted(self.freeze(3, 'B'))

    def test_an_evaluated_round_keeps_its_lot(self):
        self.lots('A', 'B')
        self.refused_unchanged('evaluated candidate_seq 1 cannot be removed',
                               {'op': 'update', 'path': 'reviews', 'match': {'candidate_seq': 1}, 'value': {'batch': 'B'}})
        self.refused_unchanged('evaluated candidate_seq 1, 2 cannot be removed', set_op('envelope.rounds_per_batch', False))

    def test_a_candidate_belongs_to_one_lot(self):
        """No review charges a round to another lot: not the current candidate's, not a recorded round's, and not the
        candidate replaced by the same write."""
        self.lots('A', 'B')
        for seq, lot in ((2, {}), (2, {'batch': 'A'}), (1, {}), (1, {'batch': 'B'})):
            with self.subTest(seq=seq, lot=lot):
                self.refused_unchanged('a candidate_seq belongs to one batch only',
                                       append('reviews', dict(review(seq, reference='second.md'), **lot)))
        w = self.lots('A', limit=1)
        w['reviews'] = []  # candidate 1 of A, whose review comes back with the freeze of the next one
        self.write(self.wave_path, w)
        self.refused_unchanged('a candidate_seq belongs to one batch only',
                               append('reviews', dict(review(1), batch='B')), self.freeze(2, 'A'))
        self.refused_unchanged('1 evaluated candidate rounds reach the limit 1',
                               append('reviews', dict(review(1), batch='A')), self.freeze(2, 'A'))
        self.accepted(append('reviews', dict(review(1), batch='A')), self.freeze(2, 'B'))

    def test_a_pending_review_binds_its_candidate_to_a_lot_without_counting(self):
        """The pending review of a replaced candidate is the trace of its lot: it cannot come back done under another."""
        w = self.lots('A', 'B', limit=1)
        w['reviews'] = [dict(review(1), batch='A', status='pending', disposition=None, reference=None)]
        self.write(self.wave_path, w)
        done = {'op': 'update', 'path': 'reviews', 'match': {'candidate_seq': 1}}
        fields = {k: review(1)[k] for k in ('status', 'disposition', 'reference')}
        for change in (dict(done, value=dict(fields, batch='B')), append('reviews', dict(review(1), batch='B'))):
            self.refused_unchanged('a candidate_seq belongs to one batch only', change, self.freeze(3, 'A'))
        self.refused_unchanged('1 evaluated candidate rounds reach the limit 1', dict(done, value=fields), self.freeze(3, 'A'))
        self.accepted(self.freeze(3, 'A'))  # a pending review is no evaluated round

    def test_without_the_option_a_batch_key_keeps_no_meaning(self):
        """States written before the option: a free batch key neither counts per lot nor blocks the wave."""
        w = self.wave(2, seq=1, done=(1,))
        w['candidate']['batch'] = 'A'
        w['reviews'].append(dict(review(None), batch=1))
        self.write(self.wave_path, w)
        self.assertEqual(self.ok('check', self.wave_path)['errors'], [])
        self.accepted(append('decisions', 'the wave goes on'))
        self.accepted(self.freeze(2, 'free text'), append('reviews', review(2)))
        self.refused_unchanged('2 evaluated candidate rounds reach the limit 2', self.freeze(3, 'B'))

    def test_an_unknown_lot_is_refused(self):
        for lot in ('C', ['A'], 1):
            with self.subTest(lot=lot):
                self.lots('A', 'B')
                self.refused_unchanged('expected null (whole wave) or a socle id (A, B)',
                                       set_op('candidate', dict(cand(3), batch=lot)))
        for name in ('1', '1 (not a string)'):  # a number never stands for a socle, whatever the socle is called
            with self.subTest(socle=name):
                w = self.lots('A')
                w['socles'][1]['id'], w['batches'] = name, [['A', name]]
                self.write(self.wave_path, w)
                self.refused_unchanged('1 (not a string)', set_op('candidate', dict(cand(2), batch=1)))
                self.accepted(self.freeze(2, name))


class Probes(EnvelopeBase):
    def test_probe1_a_reason_that_speaks_of_three_rounds_bounds_nothing(self):
        """Rule A1: without max_candidate_rounds the envelope stays free and unlimited; reason is never parsed."""
        self.wave()
        self.assertEqual(self.accepted(freeze(4))['candidate']['seq'], 4)

    def test_probe2_the_fourth_freeze_is_refused_once_three_rounds_are_evaluated(self):
        """Rule A3: a new freeze is refused when the evaluated rounds reach max_candidate_rounds."""
        self.wave(limit=3)
        self.refused_unchanged(('envelope.max_candidate_rounds', '3 evaluated candidate rounds reach the limit 3',
                                'envelope.overrides'), freeze(4))
        self.assertEqual(self.doc()['candidate']['seq'], 3)

    def test_probe3_a_prior_override_with_its_canonical_line_opens_exactly_one_more_round(self):
        """Rule A2/A3: an override recorded in a write of its own, with its exact decisions line, raises the limit;
        it is accepted even when the bound is already reached."""
        self.wave(limit=3)
        entry = override(4)
        self.assertEqual(line(entry), 'envelope-override:{"limit":4,"authority":"' + AUTHORITY + '","reason":"'
                         + REASON + '"}')
        self.accepted(*self.grant(entry))
        self.assertEqual(self.accepted(freeze(4))['candidate']['seq'], 4)
        self.accepted(append('reviews', review(4)))
        self.refused_unchanged('4 evaluated candidate rounds reach the limit 4', freeze(5))
        self.assertEqual(self.doc()['candidate']['seq'], 4)

    def test_probe3_an_override_that_also_removes_a_done_review_is_refused_whole(self):
        """Rule A3: the override is not consumed when the same write removes the last done review of a round."""
        self.wave(limit=3)
        self.refused_unchanged('evaluated candidate_seq 3 cannot be removed on a bounded wave', *self.grant(override(4)),
                               {'op': 'remove', 'path': 'reviews', 'match': {'candidate_seq': 3}})
        self.assertNotIn('overrides', self.doc()['envelope'])


class Bypasses(EnvelopeBase):
    def test_a_the_last_done_review_of_a_round_cannot_leave_or_change_status(self):
        """Rule D1-04: on a bounded wave the last done review of an evaluated candidate stays done."""
        w = self.wave(limit=3)
        fragment = 'evaluated candidate_seq 3 cannot be removed on a bounded wave'
        self.refused_unchanged(fragment, {'op': 'remove', 'path': 'reviews', 'match': {'candidate_seq': 3}})
        self.refused_unchanged(fragment, set_op('reviews', w['reviews'][:2]))
        self.refused_unchanged(fragment, {'op': 'update', 'path': 'reviews', 'match': {'candidate_seq': 3},
                                          'value': {'status': 'pending'}})

    def test_b_a_duplicate_done_review_may_leave_while_another_proves_the_round(self):
        """Rule D2-01: removing one of two done reviews of the same seq keeps the round evaluated."""
        w = self.wave(limit=3)
        w['reviews'].append(review(3, reference='second-review-3.md'))
        self.write(self.wave_path, w)
        after = self.accepted({'op': 'remove', 'path': 'reviews', 'match': {'reference': 'second-review-3.md'}})
        self.assertEqual([r['candidate_seq'] for r in after['reviews']], [1, 2, 3])

    def test_c_removing_a_review_then_freezing_is_blocked_in_two_writes_and_in_one(self):
        """Rule D1-04: the removal is refused in N, so the freeze stays refused in N+1; both in one write too."""
        self.wave(limit=3)
        removal = {'op': 'remove', 'path': 'reviews', 'match': {'candidate_seq': 3}}
        self.refused_unchanged('cannot be removed on a bounded wave', removal)
        self.refused_unchanged('reach the limit 3', freeze(4))
        self.refused_unchanged(('cannot be removed on a bounded wave', 'reach the limit 3'), removal, freeze(4))

    def test_d_a_third_done_review_added_with_the_fourth_freeze_counts(self):
        """Rule A3: done reviews added by the same write for earlier freezes count before the new freeze."""
        self.wave(limit=3, done=(1, 2))
        self.refused_unchanged('3 evaluated candidate rounds reach the limit 3', append('reviews', review(3)), freeze(4))
        self.assertEqual(self.accepted(freeze(4))['candidate']['seq'], 4)  # two rounds evaluated: one is left

    def test_e_two_done_reviews_of_one_seq_count_for_one_round(self):
        """Rule A3: a round is one evaluated seq, however many done reviews it holds."""
        w = self.wave(limit=3, done=(1, 2))
        w['reviews'] += [review(1, reference='again-1.md'), review(2, reference='again-2.md')]
        self.write(self.wave_path, w)
        self.assertEqual(rc._evaluated_rounds(w),
                         {(1, None), (2, None)})
        self.assertEqual(self.accepted(freeze(4))['candidate']['seq'], 4)

    def test_f_a_documentary_review_and_an_undisposed_one_count_for_nothing(self):
        """Rule A3: candidate_seq null, a bool seq and a review that is not done are no evaluated round."""
        w = self.wave(limit=3, done=(1, 2))
        w['reviews'] += [review(None), review(3, status='pending')]
        self.write(self.wave_path, w)
        self.assertEqual(rc._evaluated_rounds({'reviews': w['reviews'] + [dict(review(1), candidate_seq=True)]}),
                         {(1, None), (2, None)})
        self.assertEqual(rc._evaluated_rounds({'reviews': [dict(review(1), candidate_seq=True),
                                               dict(review(1), candidate_seq=False)]}), set())
        self.assertEqual(rc._evaluated_rounds(w),
                         {(1, None), (2, None)})
        self.assertEqual(self.accepted(freeze(4))['candidate']['seq'], 4)

    def test_g_skipped_seqs_count_the_evaluated_freezes_not_the_numbers(self):
        """Rule A3: seqs 1, 3 and 5 evaluated are three rounds; candidate.seq never stands for the count."""
        self.wave(limit=3, seq=5, done=(1, 3, 5))
        self.refused_unchanged('3 evaluated candidate rounds reach the limit 3', freeze(6))
        self.wave(limit=4, seq=5, done=(1, 3, 5))
        self.assertEqual(self.accepted(freeze(6))['candidate']['seq'], 6)

    def test_h_the_bound_alone_is_set_on_a_wave_already_at_three_rounds(self):
        """Rule A3: opting in without a freeze or a removal is accepted, even at the bound."""
        self.wave()
        after = self.accepted(set_op('envelope.max_candidate_rounds', 3))
        self.assertEqual(after['envelope']['max_candidate_rounds'], 3)
        self.assertEqual(self.ok('check', self.wave_path)['errors'], [])

    def test_i_opting_in_while_removing_the_last_done_review_of_a_round_is_refused(self):
        """Rule D2-01: the proof of a round is kept from the write that sets the bound."""
        self.wave()
        self.refused_unchanged('evaluated candidate_seq 3 cannot be removed on a bounded wave',
                               set_op('envelope.max_candidate_rounds', 3),
                               {'op': 'remove', 'path': 'reviews', 'match': {'candidate_seq': 3}})

    def test_j_opting_in_with_a_freeze_applies_the_new_bound_to_that_freeze(self):
        """Rule A3: a write that sets the bound and freezes is judged on that bound, overrides of the write ignored."""
        self.wave(seq=2, done=(1, 2))
        self.refused_unchanged('2 evaluated candidate rounds reach the limit 2',
                               set_op('envelope.max_candidate_rounds', 2), freeze(3))
        entry = override(3)
        self.refused_unchanged('2 evaluated candidate rounds reach the limit 2',
                               set_op('envelope', {'reason': 'two rounds', 'max_candidate_rounds': 2,
                                                   'overrides': [entry]}),
                               append('decisions', line(entry)), freeze(3))

    def test_k_a_write_without_freeze_passes_at_the_bound(self):
        """Rule A3: only a new freeze is refused; other writes, claim and transition go on at the bound."""
        self.wave(limit=3)
        self.accepted(set_op('state.next_action', 'integrate candidate 3'))
        self.ok('claim', self.wave_path, '--actor', OWNER, '--role', 'pilot', '--expect-revision', self.rev(self.wave_path))
        self.ok('transition', self.wave_path, '--actor', OWNER, '--expect-revision', self.rev(self.wave_path),
                '--to', 'integrating')
        self.assertEqual(self.ok('check', self.wave_path)['errors'], [])


class Overrides(EnvelopeBase):
    def test_canonical_lines_are_injective_and_hold_no_raw_line_break(self):
        """Rule D1-05: two different overrides never share a decisions line."""
        first, second = override(4, 'ABC reason=DEF', 'GHI'), override(4, 'ABC', 'DEF reason=GHI')
        self.assertNotEqual(line(first), line(second))
        broken = line(override(4, 'two\nlines\r', 'accentué "quoted"'))
        self.assertNotIn('\n', broken)
        self.assertNotIn('\r', broken)
        self.assertIn('accentué', broken)

    def test_only_the_exact_line_added_by_the_same_write_traces_an_override(self):
        """Rule D2-03: a contradictory decision, a loose mention or a line the state already held is no trace."""
        entry = override(4)
        for decision in ('the owner refuses any round beyond 3, 14 were asked', 'see envelope-override limit 4',
                         line(entry) + ' ', line(override(5))):
            with self.subTest(decision=decision):
                self.wave(limit=3)
                self.refused_unchanged(('a new override needs its exact line added to decisions', line(entry)),
                                       set_op('envelope.overrides', [entry]), append('decisions', decision))
        self.wave(limit=3)
        self.refused_unchanged(line(entry), set_op('envelope.overrides', [entry]))  # no line at all
        w = self.wave()  # the exact line was recorded while the wave was free
        w['decisions'].append(line(entry))
        self.write(self.wave_path, w)
        self.accepted(set_op('envelope.max_candidate_rounds', 3))
        self.refused_unchanged('never a line the state already held', set_op('envelope.overrides', [entry]))
        fresh = override(4, reason='another motive, written today')
        self.assertEqual(self.accepted(*self.grant(fresh))['envelope']['overrides'], [fresh])

    def test_the_canonical_line_of_a_recorded_override_cannot_leave_decisions(self):
        """Rule D2-03: the trace is durable; any later revision still holds the exact line."""
        self.wave(limit=3)
        entry = override(4)
        self.accepted(*self.grant(entry))
        self.refused_unchanged(('envelope.overrides[0]: decisions must hold its exact line', line(entry)),
                               set_op('decisions', ['synthetic decision']))
        w = self.doc()
        w['decisions'] = ['synthetic decision']
        self.write(self.wave_path, w)
        code, result = self.run_cli('check', self.wave_path)
        self.assertEqual(code, 1, result)
        self.assertIn(f'envelope.overrides[0]: decisions must hold its exact line {line(entry)}', result['errors'])

    def test_an_invalid_bound_is_refused_and_bounds_nothing(self):
        """Rule A2: max_candidate_rounds is null or an integer >= 1; a bool, a float or a text is neither."""
        for value, shown in ((True, 'bool'), (0, 'int'), (-1, 'int'), ('3', 'str'), (2.5, 'float')):
            with self.subTest(value=value):
                self.wave()
                self.assertIsNone(rc._bounded_limit({'max_candidate_rounds': value}))
                self.refused_unchanged(f'envelope.max_candidate_rounds: expected null or integer >= 1, got {shown}',
                                       set_op('envelope.max_candidate_rounds', value))
        self.assertEqual(rc._bounded_limit({'max_candidate_rounds': 1}), 1)
        self.assertIsNone(rc._bounded_limit(None))
        self.wave()
        self.accepted(set_op('envelope.max_candidate_rounds', None))  # null stays unbounded
        self.assertEqual(self.accepted(freeze(4))['candidate']['seq'], 4)

    def test_each_override_raises_the_limit(self):
        """Rule A2: new_limit is an integer strictly above the bound, then above the previous override."""
        for entry, fragment in ((override(3), 'envelope.overrides[0].new_limit: expected an integer above 3'),
                                (override(True), 'envelope.overrides[0].new_limit: expected integer, got bool'),
                                (override(4, authority='?'), 'envelope.overrides[0].authority: expected text with'),
                                (override(4, reason=None), 'envelope.overrides[0].reason: expected text with')):
            with self.subTest(entry=entry):
                self.wave(limit=3)
                ops = [append('envelope.overrides', entry)]
                if type(entry['new_limit']) is int and rc.meaningful(entry['authority']) and rc.meaningful(entry['reason']):
                    ops.append(append('decisions', line(entry)))
                self.refused_unchanged(fragment, set_op('envelope.overrides', []), *ops)
        self.wave(limit=3)
        self.accepted(*self.grant(override(5)))
        self.refused_unchanged('envelope.overrides[1].new_limit: expected an integer above 5',
                               *self.grant(override(5, reason='a second motive')))
        self.accepted(*self.grant(override(6, reason='a second motive')))

    def test_the_bound_is_immutable_once_set(self):
        """Rule A3: max_candidate_rounds cannot be changed, set to null or removed."""
        w = self.wave(limit=3)
        fragment = 'envelope.max_candidate_rounds is immutable once set (3)'
        for value in (4, 2, None, True, '3'):
            with self.subTest(value=value):
                self.refused_unchanged(fragment, set_op('envelope.max_candidate_rounds', value))
        self.refused_unchanged(fragment, set_op('envelope', {'reason': w['envelope']['reason']}))
        self.refused_unchanged(fragment, set_op('envelope', None))
        self.refused_unchanged(fragment, set_op('envelope', 3))  # malformed envelope: a refusal, no internal error

    def test_recorded_overrides_are_append_only(self):
        """Rule A3: a recorded override is neither edited nor removed, true never passes for 1."""
        w = self.wave(limit=3)
        entry = override(4, checked=True)
        w['envelope']['overrides'] = [entry]
        w['decisions'].append(line(entry))
        self.write(self.wave_path, w)
        fragment = 'envelope.overrides: recorded overrides are immutable'
        self.refused_unchanged(fragment, set_op('envelope.overrides', [dict(entry, checked=1)]))
        self.refused_unchanged(fragment, set_op('envelope.overrides', [dict(entry, note='added')]))
        self.refused_unchanged(fragment, set_op('envelope.overrides', []))
        self.refused_unchanged(fragment, set_op('envelope.overrides', None))
        self.refused_unchanged(fragment, {'op': 'remove', 'path': 'envelope.overrides', 'match': {'new_limit': 4}})
        second = override(5, reason='a second motive')
        self.refused_unchanged(fragment, set_op('envelope.overrides', [second, entry]), append('decisions', line(second)))
        self.assertEqual(self.accepted(*self.grant(second))['envelope']['overrides'], [entry, second])

    def test_an_override_never_serves_the_freeze_of_its_own_write(self):
        """Rule A3: the override comes first, in an earlier revision; with the freeze it is refused."""
        self.wave(limit=3)
        self.refused_unchanged('3 evaluated candidate rounds reach the limit 3', *self.grant(override(4)), freeze(4))
        self.accepted(*self.grant(override(4)))
        self.assertEqual(self.accepted(freeze(4))['candidate']['seq'], 4)

    def test_an_unbounded_wave_keeps_overrides_and_every_other_key_free(self):
        """Rule D1-06: without a bound, overrides is a free field like review_rounds: no shape, no immutability."""
        self.wave(overrides=['historique'], reason='revue locale', review_rounds=2)
        self.assertEqual(self.ok('check', self.wave_path)['errors'], [])
        self.accepted(set_op('envelope.overrides', ['historique', {'new_limit': 'free'}]))
        self.accepted(set_op('envelope.overrides', 7))
        self.accepted(set_op('envelope', {'reason': 'revue locale', 'max_candidate_rounds': None}))
        self.accepted(set_op('envelope', None))
        self.assertEqual(self.accepted(freeze(4))['candidate']['seq'], 4)

    def test_a_malformed_envelope_or_override_is_refused_cleanly(self):
        """Rule A1: any shape reaches a named refusal with exit 1, never an internal error."""
        self.wave()
        self.refused_unchanged('envelope: expected object {reason}, got int', set_op('envelope', 3))
        self.refused_unchanged('envelope: expected object {reason}, got list', set_op('envelope', [3]))
        self.wave(limit=3)
        for value, fragment in (([None], 'envelope.overrides[0]: expected object {authority, reason, new_limit}, got null'),
                                (['x'], 'envelope.overrides[0]: expected object {authority, reason, new_limit}, got str'),
                                ([{}], 'envelope.overrides[0].authority: expected text with'),
                                ('x', 'envelope.overrides: expected null or list of objects, got str'),
                                ({'a': 1}, 'envelope.overrides: expected null or list of objects, got object')):
            with self.subTest(value=value):
                self.refused_unchanged(fragment, set_op('envelope.overrides', value))
        self.refused_unchanged('reach the limit 3', set_op('decisions', 'not a list'), freeze(4))

    def test_the_wave_template_names_the_bound_and_its_trace(self):
        """Rule A4: init --template wave tells how to opt in and how an override is traced."""
        text = self.ok('init', '--template', 'wave')['spec']['envelope']
        for fragment in ('null or {reason: text, ...}', 'max_candidate_rounds: integer >= 1', 'envelope-override:{"limit"'):
            self.assertIn(fragment, text)


def padded(doc, key, size):
    """doc with a text under key so that its compact JSON weighs exactly size UTF-8 bytes."""
    doc = dict(doc, **{key: ''})
    return dict(doc, **{key: 'x' * (size - rc._compact_bytes(doc))})


class SizeWarnings(EnvelopeBase):
    def big_wave(self, size, phase='launched'):
        w = wave2(phase)
        w['envelope'] = padded(w['envelope'], 'notes', size)
        self.assertEqual(rc._compact_bytes(w['envelope']), size)
        self.write(self.wave_path, w)
        return w

    def resume(self):
        code, result = self.run_cli('resume', self.program_path)
        self.assertEqual(code, 0, result)
        self.assertNotIn('valid', result)
        self.assertEqual((result['consistency_errors'], result['uncertain_operations'], result['ok']), ([], [], True))
        return result

    def test_nominal_states_carry_no_size_warnings_key(self):
        """Rule B3: the key is omitted when nothing exceeds a threshold, at the threshold included."""
        for path in (self.wave_path, self.program_path):
            self.assertNotIn('size_warnings', self.ok('check', path))
        self.assertNotIn('size_warnings', self.resume())
        self.big_wave(rc.ENVELOPE_WARN_BYTES)
        self.assertNotIn('size_warnings', self.ok('check', self.wave_path))
        self.assertNotIn('size_warnings', self.ok('check', self.program_path))
        self.assertNotIn('size_warnings', self.resume())

    def test_thresholds_are_the_calibrated_ones(self):
        """Rule B1: 8 KiB per envelope, 16 KiB per outcome, 256 KiB for the outcomes list."""
        self.assertEqual((rc.ENVELOPE_WARN_BYTES, rc.OUTCOME_WARN_BYTES, rc.OUTCOMES_TOTAL_WARN_BYTES),
                         (8192, 16384, 262144))

    def test_a_large_envelope_of_an_open_wave_is_signalled_without_blocking(self):
        """Rule B2/B3: one byte above 8 KiB warns in check (target envelope), valid stays true, exit 0."""
        self.big_wave(rc.ENVELOPE_WARN_BYTES + 1)
        result = self.ok('check', self.wave_path)
        self.assertEqual((result['valid'], result['errors']), (True, []))
        self.assertEqual(result['size_warnings'], [{
            'kind': 'envelope_size', 'target': 'envelope', 'compact_bytes': 8193, 'threshold_bytes': 8192,
            'advice': rc.SIZE_ADVICE['envelope_size']}])
        self.accepted(set_op('state.next_action', 'a write still passes'))  # a warning never refuses a write

    def test_the_index_reports_each_wave_once_under_its_first_state_ref(self):
        """Rule B2/B3: two outcomes on one wave file give one warning, in check and resume of the index."""
        self.big_wave(rc.ENVELOPE_WARN_BYTES + 1)
        p = program()
        p['outcomes'][1].update(depends_on=[], status='admitted', state_ref='./waves/a/wave.json')
        self.write(self.program_path, p)
        expected = [{'kind': 'envelope_size', 'target': 'waves/a/wave.json', 'compact_bytes': 8193,
                     'threshold_bytes': 8192, 'advice': rc.SIZE_ADVICE['envelope_size']}]
        result = self.ok('check', self.program_path)
        self.assertEqual((result['valid'], result['errors']), (True, []))
        self.assertEqual(result['size_warnings'], expected)
        self.assertEqual(self.resume()['size_warnings'], expected)

    def test_a_terminal_wave_is_silent(self):
        """Rule B2: a closed wave is an archive; its envelope is not signalled, directly or through the index."""
        w = self.big_wave(rc.ENVELOPE_WARN_BYTES + 5000, phase='stopped')
        self.assertEqual(rc._size_warnings(w), [])
        self.assertNotIn('size_warnings', self.run_cli('check', self.wave_path)[1])
        self.assertNotIn('size_warnings', self.run_cli('check', self.program_path)[1])
        self.assertNotIn('size_warnings', self.run_cli('resume', self.program_path)[1])

    def test_an_unreadable_or_outside_reference_is_skipped(self):
        """Rule B3: collecting warnings tolerates what index_drifts tolerates and never leaves the index directory."""
        self.big_wave(rc.ENVELOPE_WARN_BYTES + 1)
        self.wave_path.write_text('{not json', encoding='utf-8')
        code, result = self.run_cli('check', self.program_path)
        self.assertNotIn('internal', result)
        self.assertNotIn('size_warnings', result)
        outside = {'outcomes': [{'id': 'A', 'state_ref': '../elsewhere/wave.json'}, {'id': 'B', 'state_ref': 7},
                                {'id': 'C', 'state_ref': 'waves/missing/wave.json'}, 'not an outcome']}
        self.assertEqual(rc._referenced_waves(outside, self.root), {})

    def test_one_large_outcome_is_signalled_alone(self):
        """Rule B2: an outcome above 16 KiB warns by its id while the list stays under 256 KiB."""
        p = program()
        p['outcomes'][1] = padded(p['outcomes'][1], 'notes', rc.OUTCOME_WARN_BYTES + 1)
        self.write(self.program_path, p)
        expected = [{'kind': 'outcome_size', 'target': 'B', 'compact_bytes': 16385, 'threshold_bytes': 16384,
                     'advice': rc.SIZE_ADVICE['outcome_size']}]
        result = self.ok('check', self.program_path)
        self.assertEqual((result['valid'], result['size_warnings']), (True, expected))
        self.assertEqual(self.resume()['size_warnings'], expected)
        p['outcomes'][1] = padded(p['outcomes'][1], 'notes', rc.OUTCOME_WARN_BYTES)
        self.write(self.program_path, p)
        self.assertNotIn('size_warnings', self.ok('check', self.program_path))

    def test_many_small_outcomes_are_signalled_by_their_total_alone(self):
        """Rule B2: outcomes of 16 KiB at most each warn once, on the list, when it exceeds 256 KiB."""
        p = program()
        extra = {'outcome': 'Small lot', 'depends_on': ['A'], 'status': 'pending', 'state_ref': None,
                 'waiting_on': None, 'resources': [], 'next_action': 'admit after A'}
        p['outcomes'] += [padded(dict(extra, id=f'S{n}'), 'notes', rc.OUTCOME_WARN_BYTES) for n in range(16)]
        self.write(self.program_path, p)
        total = rc._compact_bytes(p['outcomes'])
        self.assertGreater(total, rc.OUTCOMES_TOTAL_WARN_BYTES)
        expected = [{'kind': 'outcomes_total_size', 'target': 'outcomes', 'compact_bytes': total,
                     'threshold_bytes': 262144, 'advice': rc.SIZE_ADVICE['outcomes_total_size']}]
        result = self.ok('check', self.program_path)
        self.assertEqual((result['valid'], result['size_warnings']), (True, expected))
        self.assertEqual(self.resume()['size_warnings'], expected)

    def test_sizes_are_exact_utf8_and_survive_a_lone_surrogate(self):
        """Rule B2: the measure is the compact UTF-8 size; a lone surrogate admitted by strict JSON never blocks."""
        self.assertEqual(rc._compact_bytes({'a': 'é', 'b': [1, 2]}), len('{"a":"é","b":[1,2]}'.encode('utf-8')))
        self.assertEqual(rc._compact_bytes('\ud800'), len('"\\ud800"'))
        w = wave2()
        w['envelope']['notes'] = '\ud800' + 'x' * rc.ENVELOPE_WARN_BYTES
        self.wave_path.write_text(json.dumps(w), encoding='utf-8')
        result = self.ok('check', self.wave_path)
        self.assertEqual([s['kind'] for s in result['size_warnings']], ['envelope_size'])

    def test_an_invalid_state_keeps_its_errors_beside_the_warnings(self):
        """Rule B3: warnings add nothing to errors and remove none; an invalid document stays invalid."""
        w = self.big_wave(rc.ENVELOPE_WARN_BYTES + 1)
        w['state']['next_action'] = ''
        self.write(self.wave_path, w)
        code, result = self.run_cli('check', self.wave_path)
        self.assertEqual((code, result['valid']), (1, False))
        self.assertTrue(result['errors'])
        self.assertEqual([s['kind'] for s in result['size_warnings']], ['envelope_size'])

    def test_wave_with_legacy_outcomes_key_still_warns_on_its_own_envelope(self):
        """Rule B3 (A1-01/N1-01): check on a wave2 with an unknown outcomes key still measures its own envelope."""
        other = self.wave_path.parent / 'other.json'
        self.write(other, wave2())
        w = self.big_wave(rc.ENVELOPE_WARN_BYTES + 1)
        w['outcomes'] = [{'id': 'O1', 'state_ref': 'other.json'}]
        self.write(self.wave_path, w)
        code, result = self.run_cli('check', self.wave_path)
        self.assertEqual((code, result['valid']), (0, True))
        self.assertIn('outcomes', result['unknown_keys'])
        self.assertEqual(result['size_warnings'], [
            {'kind': 'envelope_size', 'target': 'envelope',
             'compact_bytes': rc._compact_bytes(w['envelope']),
             'threshold_bytes': rc.ENVELOPE_WARN_BYTES,
             'advice': rc.SIZE_ADVICE['envelope_size']}])
