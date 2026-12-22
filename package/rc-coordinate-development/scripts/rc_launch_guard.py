#!/usr/bin/env python3
"""Codex and Claude Code PreToolUse hook: refuse launches missing from the RC registry.

    python rc_launch_guard.py PATH/program.json     (hook event as JSON on standard input)

Exit 0 without output lets the call go on; a refusal is a `deny` decision on standard output.
"""
import json
import os
import re
import sys
from pathlib import Path

CLOSED_WAVE = {'completed', 'completed_partial', 'failed', 'stopped'}
LAUNCH_TOOLS = {'Agent', 'Task', 'spawn_agent', 'delegate_task'}
BETWEEN_WAVES = re.compile(r'(?:relais en cours|revue globale en cours), corrélation ([A-Za-z0-9._:/-]+)')


def typed(value, kind):
    """The value, or an error: a field of the wrong shape is unreadable, not empty."""
    if not isinstance(value, kind):
        raise TypeError(f'expected {kind.__name__}')
    return value


def load(path):
    return typed(json.loads(Path(path).read_bytes()), dict)


def announced(milestone, tool, request_id):
    """A milestone authorizes one correlation, never an anonymous launch or a word in the brief path."""
    if not isinstance(milestone, dict) or not (tool == 'delegate_task' or tool.endswith('__delegate_task')):
        return False
    summary, ref = milestone.get('summary'), milestone.get('ref')
    match = BETWEEN_WAVES.fullmatch(summary) if isinstance(summary, str) else None
    return bool(match and isinstance(ref, str) and ref.strip() and request_id == match[1])


def decide(event, program_path):
    """Reason of the refusal, or None. Raises on anything it cannot read."""
    if event.get('hook_event_name', 'PreToolUse') != 'PreToolUse':
        return None
    if event.get('agent_id') is not None:
        return None  # a subagent's own delegation is not the pilot's registry
    tool = typed(event['tool_name'], str)
    if tool not in LAUNCH_TOOLS and not tool.endswith('__delegate_task'):
        return None
    program = load(program_path)
    if program['status'] != 'active':
        return None
    tool_input = event.get('tool_input')
    request_id = None if tool_input is None else typed(tool_input, dict).get('clientRequestId')

    waves = []
    for outcome in typed(program['outcomes'], list):
        if outcome['status'] == 'admitted':
            path = program_path.parent / outcome['state_ref']
            wave = load(path)
            if typed(wave['state']['phase'], str) not in CLOSED_WAVE:
                waves.append((path, wave))
    if not waves:
        if announced(program.get('last_milestone'), tool, request_id):
            return None
        return (f'RC launch guard: program {program_path} is active but no admitted wave is open. '
                'Attach an admitted wave before launching an actor. Between waves only a recorded pilot '
                'relay or global review via delegate_task with its exact clientRequestId is covered. '
                'See pilot-relay.md. For work outside the program, tell the human.')

    pending = [intent['correlation'] for _, wave in waves for intent in typed(wave['intents'], list)
               if intent['op'] == 'launch' and intent['status'] == 'pending']
    path, wave = waves[0]
    record = (f'rc_state.py intent "{path}" add --actor <your ref> --expect-revision {wave["revision"]} '
              '--correlation <wave/lot/role/n> --op launch --target <lot>')
    if request_id is not None:
        if request_id in pending:
            return None
        return (f'RC launch guard: no pending launch intent carries the correlation "{request_id}" '
                f'(pending: {", ".join(pending) or "none"}). Record it before the call: {record}; or pass '
                'the recorded correlation as clientRequestId. Then repeat the call.')
    if pending:
        return None
    return ('RC launch guard: no pending launch intent in the registry. Record it before the call: '
            f'{record}. Then repeat the call.')


def main(argv):
    try:
        reason = decide(typed(json.loads(sys.stdin.buffer.read()), dict), Path(argv[1]))
        if reason:
            # ASCII (default ensure_ascii): the Windows console is not UTF-8. Unbuffered: a reader
            # that is gone must not turn into a failure when the interpreter flushes at exit.
            os.write(1, json.dumps({'hookSpecificOutput': {
                'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                'permissionDecisionReason': reason}}).encode('ascii'))
    except Exception:
        pass  # a guard that cannot read or answer must not stop a project
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
