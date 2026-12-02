"""Tests for rc_launch_guard.py; the registry and the intents come from the rc_state.py fixtures."""
import json
import os
import subprocess
import sys

import test_rc_state as state

GUARD = state.SCRIPT.parent / 'rc_launch_guard.py'
DELEGATE = 'mcp__t3-code__delegate_task'
LAUNCH = {'tool_name': 'Agent', 'tool_input': {'prompt': 'x'}}


def delegation(**tool_input):
    return {'tool_name': DELEGATE, 'tool_input': {'task': 'x', **tool_input}}


class LaunchGuardTests(state.Base):
    def guard(self, event, raw=None, argv=None):
        """Reason of the refusal, or None when the guard lets the call go on."""
        run = subprocess.run(
            [sys.executable, '-I', '-B', str(GUARD), *([str(self.program_path)] if argv is None else argv)],
            input=(json.dumps(event) if raw is None else raw).encode('utf-8'), capture_output=True)
        self.assertEqual((run.returncode, run.stderr), (0, b''))
        if not run.stdout:
            return None
        out = json.loads(run.stdout.decode('ascii'))['hookSpecificOutput']
        self.assertEqual((out['hookEventName'], out['permissionDecision']), ('PreToolUse', 'deny'))
        return out['permissionDecisionReason']

    def intent(self, action, correlation, *more):
        self.ok('intent', self.wave_path, action, '--actor', state.OWNER,
                '--expect-revision', self.rev(self.wave_path), '--correlation', correlation, *more)

    def test_launch_is_refused_until_the_engine_records_an_intent_and_again_once_resolved(self):
        self.assertIn(f'intent "{self.wave_path}" add', self.guard(LAUNCH))
        self.assertIsNotNone(self.guard({'tool_name': 'Task', 'tool_input': {}}))
        self.assertIsNotNone(self.guard(delegation()))
        self.intent('add', 'w1/A/champion/1', '--op', 'launch', '--target', 'A')
        self.assertIsNone(self.guard(LAUNCH))
        self.assertIsNone(self.guard(delegation()))
        self.intent('resolve', 'w1/A/champion/1', '--status', 'absent', '--evidence', 'synthetic: not launched')
        self.assertIn('--expect-revision 2', self.guard(LAUNCH))

    def test_a_request_id_must_be_the_recorded_correlation(self):
        self.intent('add', 'w1/A/champion/1', '--op', 'launch', '--target', 'A')
        self.assertIsNone(self.guard(delegation(clientRequestId='w1/A/champion/1')))
        self.assertIn('"other"', self.guard(delegation(clientRequestId='other')))
        self.assertIsNotNone(self.guard(delegation(clientRequestId='')))

    def test_launch_outside_any_open_wave_is_refused(self):
        self.write(self.program_path, state.program(outcome_status='pending'))
        self.assertIn('no admitted wave is open', self.guard(LAUNCH))
        self.write(self.program_path, state.program())
        for phase in ('completed', 'completed_partial', 'failed', 'stopped'):
            self.write(self.wave_path, state.wave2(phase=phase))
            self.assertIn('no admitted wave is open', self.guard(LAUNCH), phase)

    def test_pilot_relay_recorded_in_the_index_passes(self):
        doc = state.program(outcome_status='pending')
        doc['last_milestone'] = {'at': 'synthetic-time', 'summary': 'relais en cours, corrélation relay/1',
                                 'ref': 'briefs/successor.md'}
        self.write(self.program_path, doc)
        self.assertIsNone(self.guard(LAUNCH))
        self.assertIsNone(self.guard(delegation(clientRequestId='relay/1')))
        for other in ('other', 'relay', ''):
            self.assertIsNotNone(self.guard(delegation(clientRequestId=other)), other)
        for summary, ref in (('Aucun relais en cours', 'reports/review.md'),
                             ('Point sur le relais', 'en cours de relecture')):
            self.write(self.program_path, {**doc, 'last_milestone': {'at': 'synthetic-time', 'summary': summary,
                                                                     'ref': ref}})
            self.assertIn('no admitted wave is open', self.guard(LAUNCH), summary)

    def test_guard_stays_silent_outside_its_business(self):
        self.assertIsNotNone(self.guard(LAUNCH))
        self.assertIsNone(self.guard({'tool_name': 'Bash', 'tool_input': {'command': 'ls'}}))
        self.assertIsNone(self.guard({'tool_name': 'mcp__t3-code__task_status', 'tool_input': {}}))
        self.assertIsNone(self.guard({**LAUNCH, 'agent_id': 'synthetic-subagent'}))
        self.assertIsNone(self.guard({**LAUNCH, 'agent_id': ''}))
        self.assertIsNone(self.guard(LAUNCH, argv=[]))
        for status in ('completed', 'stopped', 'waiting_human', 'waiting_quota', 'waiting_runtime'):
            self.write(self.program_path, state.program(status=status))
            self.assertIsNone(self.guard(LAUNCH), status)

    def test_guard_stays_silent_on_what_it_cannot_read(self):
        self.assertIsNone(self.guard(None, raw='not json'))
        self.assertIsNone(self.guard(None, raw='[]'))
        self.assertIsNone(self.guard({'tool_input': {}}))
        self.assertIsNone(self.guard({**LAUNCH, 'tool_input': []}))
        for field, value in (('intents', {}), ('state', {'phase': None})):
            self.write(self.wave_path, {**state.wave2(), field: value})
            self.assertIsNone(self.guard(LAUNCH), field)
        self.wave_path.write_text('{ broken', encoding='utf-8')
        self.assertIsNone(self.guard(LAUNCH))
        self.wave_path.unlink()
        self.assertIsNone(self.guard(LAUNCH))
        for broken in ({**state.program(), 'status': ['active']}, {**state.program(), 'outcomes': 'A'},
                       {**state.program(), 'outcomes': {}}, {**state.program(), 'last_milestone': []}, []):
            self.write(self.program_path, broken)
            self.assertIsNone(self.guard(LAUNCH), broken)
        self.program_path.unlink()
        self.assertIsNone(self.guard(LAUNCH))

    def test_a_reader_that_is_gone_does_not_fail_the_hook(self):
        read, write = os.pipe()
        os.close(read)
        try:
            run = subprocess.run([sys.executable, '-I', '-B', str(GUARD), str(self.program_path)],
                                 input=json.dumps(LAUNCH).encode('utf-8'), stdout=write, stderr=subprocess.PIPE)
        finally:
            os.close(write)
        self.assertEqual((run.returncode, run.stderr), (0, b''))
