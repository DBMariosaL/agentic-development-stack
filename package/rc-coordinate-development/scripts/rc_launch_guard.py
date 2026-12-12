#!/usr/bin/env python3
"""Codex and Claude Code PreToolUse hook: refuse launches missing from the RC registry.

    python rc_launch_guard.py PATH/program.json     (hook event as JSON on standard input)

Exit 0 without output lets the call go on; a refusal is a `deny` decision on standard output.
"""
import json
import os
import sys
from pathlib import Path

CLOSED_WAVE = {'completed', 'completed_partial', 'failed', 'stopped'}
LAUNCH_TOOLS = {'Agent', 'Task', 'spawn_agent', 'delegate_task'}
RELAY = 'relais en cours'


def typed(value, kind):
    """The value, or an error: a field of the wrong shape is unreadable, not empty."""
    if not isinstance(value, kind):
        raise TypeError(f'expected {kind.__name__}')
    return value


def load(path):
    return typed(json.loads(Path(path).read_bytes()), dict)


def relay_announced(milestone, request_id):
    """engine.md, pilot relay: the summary opens with the marker; a given request id is one of its words."""
    if milestone is None:
        return False
    summary, ref = typed(milestone['summary'], str), typed(milestone['ref'], str)
    if not summary.strip().casefold().startswith(RELAY):
        return False
    words = {word.strip(',;.:()[]"\'`') for word in f'{summary} {ref}'.split()}
    return request_id is None or request_id in words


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
        if relay_announced(program.get('last_milestone'), request_id):
            return None  # pilot relay, recorded in the index because no wave is open
        return (f'RC launch guard: program {program_path} is active but no admitted wave is open, so the '
                'registry does not cover this launch. Open the wave in the registry and attach it to the '
                'index before launching an actor. A pilot relay is recorded first: last_milestone.summary '
                f'starts with "{RELAY}" and carries the correlation passed as clientRequestId. If '
                'this work is outside the program, tell the human instead of working around the registry.')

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
