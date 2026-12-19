"""Tests for rc_launch_guard.py; the registry and the intents come from the rc_state.py fixtures."""
import json
import os
import re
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

    def test_codex_native_launch_follows_intent_lifecycle(self):
        event = {'hook_event_name': 'PreToolUse', 'tool_name': 'spawn_agent',
                 'tool_input': {'task_name': 'review', 'message': 'inspect A'},
                 'tool_use_id': 'call_1', 'session_id': 'pilot', 'turn_id': 'turn_1'}
        self.assertIn('no pending launch intent', self.guard(event))
        self.assertIsNone(self.guard({**event, 'agent_id': 'child'}))
        self.assertIsNone(self.guard({**event, 'hook_event_name': 'PostToolUse'}))
        self.intent('add', 'w1/A/review/1', '--op', 'launch', '--target', 'A')
        self.assertIsNone(self.guard(event))
        self.intent('resolve', 'w1/A/review/1', '--status', 'absent', '--evidence', 'not launched')
        self.assertIn('no pending launch intent', self.guard(event))

    def test_codex_delegation_checks_request_id_not_tool_use_id(self):
        self.intent('add', 'w1/A/review/1', '--op', 'launch', '--target', 'A')
        for name in ('delegate_task', 'mcp__t3_code__delegate_task', 'mcp__t3_code_direct__delegate_task'):
            with self.subTest(name=name):
                event = {'hook_event_name': 'PreToolUse', 'tool_name': name, 'tool_use_id': 'call_1'}
                self.assertIn('call_1', self.guard({**event, 'tool_input': {'clientRequestId': 'call_1'}}))
                self.assertIsNone(self.guard({**event, 'tool_input': {'clientRequestId': 'w1/A/review/1'}}))

    def test_documented_hook_filters_the_same_launch_tools_as_the_script(self):
        annex = (GUARD.parent.parent / 'references' / 'launch-guard.md').read_text(encoding='utf-8')
        block = annex.split('## Garde de lancement', 1)[1].split('```json', 1)[1].split('```', 1)[0]
        entry, = json.loads(block)['hooks']['PreToolUse']
        self.assertIn('rc_launch_guard.py', entry['hooks'][0]['command'])
        for name in ('spawn_agent', 'Agent', 'Task', DELEGATE, 'delegate_task',
                     'mcp__t3_code_direct__delegate_task', 'mcp__t3__delegate_task',
                     'wait_agent', 'send_message', 'mcp__t3_code__task_status', 'TaskGet', 'spawn_agent_extra'):
            with self.subTest(name=name):
                matches = re.search(entry['matcher'], name) is not None
                self.assertEqual(matches, self.guard({'tool_name': name, 'tool_input': {}}) is not None)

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
        self.assertIsNotNone(self.guard(LAUNCH))
        self.assertIsNotNone(self.guard(delegation()))
        self.assertIsNotNone(self.guard({**delegation(clientRequestId='relay/1'), 'tool_name': 'spawn_agent'}))
        self.assertIsNone(self.guard(delegation(clientRequestId='relay/1')))
        for other in ('other', 'relay', '', 'corrélation', 'briefs/successor.md'):
            self.assertIsNotNone(self.guard(delegation(clientRequestId=other)), other)
        for summary, ref in (('Aucun relais en cours', 'reports/review.md'),
                             ('Point sur le relais', 'en cours de relecture')):
            self.write(self.program_path, {**doc, 'last_milestone': {'at': 'synthetic-time', 'summary': summary,
                                                                     'ref': ref}})
            self.assertIn('no admitted wave is open', self.guard(LAUNCH), summary)

    def test_program_launch_expires_with_owner_transfer_or_receipt(self):
        doc = state.program(outcome_status='pending')
        doc['outcomes'][0]['state_ref'] = None
        event = delegation(clientRequestId='review/1')
        for label in ('revue globale en cours', 'relais en cours'):
            milestone = dict(at='t', summary=label + ', corrélation review/1', ref='brief.md')
            self.write(self.program_path, dict(doc, last_milestone=milestone))
            self.assertIsNone(self.guard(event))
            for other in (delegation(), LAUNCH, delegation(clientRequestId='review/2')):
                self.assertIsNotNone(self.guard(other))
            self.ok('claim', self.program_path, '--actor', 'new-owner', '--role', 'pilot',
                    '--takeover', '--evidence', 'synthetic transfer', '--expect-revision', 0)
            self.assertIsNotNone(self.guard(event))
            self.assertIsNotNone(self.guard(LAUNCH))
            after = self.ok('resume', self.program_path)['last_milestone']
            self.assertEqual(after['ref'], milestone['ref'])
            self.assertIn('review/1', after['summary'])
        self.write(self.program_path, dict(doc, last_milestone=dict(milestone, summary='reçu review/1')))
        self.assertIsNotNone(self.guard(event))

    def test_separate_supervisor_recovers_pending_intent_after_transfer(self):
        self.intent('add', 'w1/supervisor', '--op', 'launch', '--target', 'supervisor')
        event = delegation(clientRequestId='w1/supervisor')
        self.assertIsNone(self.guard(event))
        self.ok('claim', self.wave_path, '--actor', 'child', '--role', 'supervisor', '--expect-revision', 1,
                '--takeover', '--evidence', 'transfer recorded in the index')
        self.ok('intent', self.wave_path, 'resolve', '--actor', 'child', '--expect-revision', 2,
                '--correlation', 'w1/supervisor', '--status', 'confirmed', '--role', 'supervisor',
                '--result-ref', 'child')
        self.assertIsNotNone(self.guard(event))
        self.ok('claim', self.wave_path, '--actor', state.OWNER, '--role', 'pilot', '--expect-revision', 3,
                '--takeover', '--evidence', 'child stopped')
        self.refused('actor', 'transition', self.wave_path, '--actor', state.OWNER, '--expect-revision', 4,
                     '--to', 'completed', '--next-action', 'finish')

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
