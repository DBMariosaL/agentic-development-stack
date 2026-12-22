"""Deterministic state tool for development programs and waves (stdlib only).

Commands validate, compute ready work, migrate formats, create initial states (init) and
perform guarded writes (owner + expected revision + locks + full validation + atomic replace
+ journal). `init --template program|wave` prints the expected format of each field.
Declarations are checked, never certified: the tool cannot prove authority,
review quality, runtime delivery or execution.
"""
import argparse
import contextlib
import copy
import datetime
import functools
import hashlib
import importlib.util
import json
import os
import posixpath
import secrets
import stat
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True  # never leave caches inside an installed skill
HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('rc_check_wave_v1', HERE / 'check_wave.py')
v1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v1)

PROGRAM_SCHEMA = 'rc-program/1'
WAVE_V2_PHASES = v1.PHASES | {'waiting_human', 'waiting_runtime', 'failed', 'stopped'}
WAITING_PHASES = {'waiting_children', 'waiting_quota', 'waiting_runtime', 'waiting_human'}
WAITLIKE = WAITING_PHASES | {'blocked'}
TERMINAL_PHASES = {'completed', 'completed_partial', 'failed', 'stopped'}
ACTIVE_FROM_WAIT = {'preparing', 'ready', 'launched', 'integrating'}
TRANSITIONS = {
    'planning': {'preparing', 'stopped'},
    'preparing': {'ready', 'stopped'},
    'ready': {'preparing', 'launched', 'stopped'},
    'launched': {'integrating', 'completed', 'completed_partial', 'failed', 'stopped', 'handed_off'},
    'handed_off': {'launched', 'integrating'},
}
TRANSITIONS['integrating'] = (TRANSITIONS['launched'] - {'integrating'}) | {'launched'}
for _active in ('planning', 'preparing', 'ready', 'launched', 'integrating'):
    TRANSITIONS[_active] |= WAITLIKE
for _wait in WAITLIKE:
    TRANSITIONS[_wait] = (ACTIVE_FROM_WAIT | WAITLIKE | {'failed', 'stopped'}) - {_wait}
ACTOR_STATUSES = {'running', 'waiting', 'completed', 'failed', 'cancelled', 'interrupted', 'unknown'}
LIVE_ACTOR = {'running', 'waiting', 'unknown'}
DOCUMENTARY_ROLE = 'reviewer'
PRE_LAUNCH_PHASES = {'planning', 'preparing', 'ready'}
INTENT_OPS = {'launch', 'send', 'write', 'promote'}
INTENT_STATUSES = {'pending', 'confirmed', 'absent', 'failed'}
OUTCOME_STATUSES = {'pending', 'admitted', 'accepted', 'accepted_partial', 'failed', 'abandoned', 'blocked'}
CLOSED_OUTCOMES = {'accepted', 'accepted_partial', 'abandoned'}
PROGRAM_STATUSES = {'active', 'waiting_human', 'waiting_quota', 'waiting_runtime', 'stopped', 'completed'}
WAIT_KINDS = {'human', 'quota', 'runtime', 'dependency', 'resource'}
WAVE_WAIT_KINDS = WAIT_KINDS | {'children'}
MANAGED_PATHS = ('owner', 'revision', 'schema', 'schema_version', 'migrated_from', 'state.owner')
LAUNCH_CONTEXT = ('project', 'authorization', 'socles', 'batches', 'artifacts', 'reviews', 'candidate')
CLOSED_KEYS = {
    'program': {'': {'schema', 'revision', 'owner', 'mandate', 'skills_consumed', 'status', 'status_reason',
                     'outcomes', 'decisions_pending', 'last_milestone'},
                'mandate': {'ref', 'sha256', 'scope', 'exclusions', 'end_criteria'}},
    'wave2': {'': {'schema_version', 'revision', 'mode', 'project', 'authorization', 'socles', 'batches', 'artifacts',
                   'reviews', 'decisions', 'state', 'program_ref', 'candidate', 'envelope', 'actors', 'intents',
                   'migrated_from'},
              'state': {'phase', 'owner', 'next_action', 'blockers', 'runtime_refs', 'consumed', 'launch_ready',
                        'waiting', 'legacy_runtime_refs'},
              'project': {'root', 'baseline', 'observed_at'},
              'authorization': {'launch', 'source', 'scope', 'exclusions'}},
}
LIMITS = ('Checks declarations, revisions and local files only. Cannot certify authority, '
          'review quality, runtime delivery, idempotence of runtime calls or execution. A motive is checked for '
          'three letters or decimal digits, never for its quality.')

text, digest, string_list, local_path, got = v1.text, v1.digest, v1.string_list, v1.local_path, v1.got


def member(value, options):
    return isinstance(value, str) and value in options


def sval(mapping, key):
    """String field or None, so malformed values never reach set/dict membership."""
    value = mapping.get(key) if isinstance(mapping, dict) else None
    return value if isinstance(value, str) else None


def relative_ref(value):
    """Relative path that may climb to a parent program directory; no drive, root or NUL."""
    if not text(value) or '\x00' in value or ':' in value:
        return False
    return not (value.startswith('/') or value.startswith('\\'))


def documentary_role(role):
    return isinstance(role, str) and role.strip().lower() == DOCUMENTARY_ROLE


def documentary_only(doc):
    """Why only documentary reviews may run in this wave, or '' when product actors may."""
    if not launch_authorized(doc):
        return 'without launch authorization (mode prepare or authorization.launch=false)'
    state = doc.get('state') if isinstance(doc.get('state'), dict) else {}
    if before_launch(state):
        return f'not launched yet (phase {sval(state, "phase")})'
    return ''


def before_launch(state):
    """True while the wave has not entered launched: a pre-launch phase, or a wait whose origin is one or null
    (entered from planning, or migrated). The origin is written only by the transition that opens the wait."""
    phase = sval(state, 'phase')
    if phase in WAITLIKE:
        phase = wait_origin(state)
    return phase is None or phase in PRE_LAUNCH_PHASES


def migrated_legacy(doc, actor):
    """Actor created by migrate for a v1 runtime_ref, still unknown: it predates any launch rule."""
    state = doc.get('state') if isinstance(doc.get('state'), dict) else {}
    refs, corr = state.get('legacy_runtime_refs'), actor.get('correlation')
    if not (isinstance(doc.get('migrated_from'), dict) and isinstance(refs, list) and actor.get('role') == 'legacy'
            and sval(actor, 'status') == 'unknown' and isinstance(corr, str) and corr.startswith('legacy/')
            and corr[len('legacy/'):].isdigit()):
        return False
    index = int(corr[len('legacy/'):])
    return index < len(refs) and actor.get('ref') == (refs[index] if text(refs[index]) else None)


def launch_authorized(doc):
    auth = doc.get('authorization') if isinstance(doc.get('authorization'), dict) else {}
    return doc.get('mode') == 'prepare-and-launch' and auth.get('launch') is True


class StateError(Exception):
    pass


class MalformedOwner(StateError):
    pass


class OpenOperation(StateError):
    """Failure after the prepare line was journaled: the operation stays open until reconcile."""


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')


def _no_constant(name):
    raise ValueError(f'{name} is not JSON')


def strict_json(data):
    """JSON as any strict reader accepts it: NaN, Infinity and -Infinity refused."""
    return json.loads(data, parse_constant=_no_constant)


def load(path):
    return strict_json(Path(path).read_text(encoding='utf-8-sig'))


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def pinned_file_matches(directory, ref, expected):
    """Read a pinned regular file only inside its registry directory, without following links."""
    if not (text(ref) and digest(expected)):
        return False
    try:
        base = Path(directory).resolve()
        path = base / ref.replace('\\', '/')
        rel = path.relative_to(base).as_posix()
        if not local_path(rel) or '..' in path.parts:
            return False
        check_ancestors(path)
        check_state_file(path)
        return sha256_file(path) == expected.lower()
    except (StateError, OSError, ValueError):
        return False


def candidate_errors(doc, directory):
    candidate = doc.get('candidate')
    if isinstance(candidate, dict):
        files = doc.get('artifacts')
        ref = files.get(candidate.get('artifact')) if isinstance(files, dict) and text(candidate.get('artifact')) else None
        if not pinned_file_matches(directory, ref, candidate.get('sha256')):
            return ['candidate artifact missing or sha256 mismatch with local file: restore the reviewed manifest '
                    'or reconcile the candidate before completion or acceptance']
    return []


def check_mandate(doc, directory):
    mandate = doc.get('mandate')
    if isinstance(mandate, dict) and 'sha256' in mandate and not pinned_file_matches(
            directory, mandate.get('ref'), mandate['sha256']):
        raise StateError('mandate.sha256: expected the agreed file inside the program directory; '
                         'reconcile its path and bytes with the handover before claiming')


def kind_of(doc):
    if isinstance(doc, dict) and doc.get('schema') == PROGRAM_SCHEMA:
        return 'program'
    if isinstance(doc, dict) and doc.get('schema_version') == 2 and type(doc.get('schema_version')) is int:
        return 'wave2'
    if isinstance(doc, dict) and doc.get('schema_version') == 1 and type(doc.get('schema_version')) is int:
        return 'wave1'
    return 'unknown'


def by_correlation(value):
    return {i['correlation']: i for i in _items(value) if text(i.get('correlation'))}


def _items(value):
    return [x for x in value if isinstance(x, dict)] if isinstance(value, list) else []


def unknown_keys(doc):
    """Keys of the closed objects of a program or v2 wave that its format does not define."""
    out = []
    for where, known in CLOSED_KEYS.get(kind_of(doc), {}).items():
        obj = doc.get(where) if where else doc
        if isinstance(obj, dict):
            out.extend(f'{where}.{k}' if where else k for k in obj if k not in known)
    return out


# ---------------------------------------------------------------- per-field messages

def _one_of(options):
    return (lambda v: member(v, options)), 'one of ' + ', '.join(sorted(options))


TEXT = (text, 'nonempty text')
DIGEST = (digest, '64 hex characters')
TEXT_OR_NULL = ((lambda v: v is None or text(v)), 'text or null')
STRINGS = (string_list, 'list of strings')
STRINGS_OR_NULL = ((lambda v: v is None or string_list(v)), 'list of strings or null')
BOOL = ((lambda v: type(v) is bool), 'bool')
OBJECT = ((lambda v: isinstance(v, dict)), 'object')
LIST = ((lambda v: isinstance(v, list)), 'list')
MANDATE_FIELDS = (('ref', TEXT), ('scope', STRINGS), ('exclusions', STRINGS), ('end_criteria', TEXT))
AUTHORIZATION_FIELDS = (('launch', BOOL), ('source', TEXT_OR_NULL), ('scope', STRINGS_OR_NULL), ('exclusions', STRINGS))
PROJECT_FIELDS = tuple((k, TEXT_OR_NULL) for k in ('root', 'baseline', 'observed_at'))


def list_shape(value, present=True, empty_ok=False):
    """Received shape of a list of objects: its type, 'empty list', or its first item that is not an object."""
    if not isinstance(value, list):
        return got(value, present)
    bad = next((i for i, item in enumerate(value) if not isinstance(item, dict)), None)
    return f'list with {got(value[bad])} at [{bad}]' if bad is not None else 'empty list' if not empty_ok else 'list'


def field_errors(obj, prefix, fields, present=True, only_missing=False):
    """One message per failing field: '<prefix>.<key>: expected <type>, got <type>'."""
    if not isinstance(obj, dict):
        keys = ', '.join(k for k, _ in fields)
        return [f'{prefix}: expected object {{{keys}}}, got {got(obj, present)}']
    out = []
    for key, (check, expected) in fields:
        here = key in obj
        if (not here) if only_missing else (not here or not check(obj.get(key))):
            shown = repr(obj[key]) if here and expected.startswith('one of') and isinstance(obj[key], str) else \
                got(obj.get(key), here, items=expected.startswith('list of strings'))
            out.append(f'{prefix + "." if prefix else ""}{key}: expected {expected}, got {shown}')
    return out


def _v1_details(doc):
    """Per-field replacements for shared v1 messages on the same document (same validity, more detail)."""
    auth, project, state = doc.get('authorization'), doc.get('project'), doc.get('state')
    sobj = state if isinstance(state, dict) else {}
    details = {
        'invalid authorization fields': field_errors(auth, 'authorization', AUTHORIZATION_FIELDS,
                                                     'authorization' in doc, only_missing=True),
        'invalid project fields': field_errors(project, 'project', PROJECT_FIELDS, 'project' in doc, only_missing=True),
        'invalid mode': field_errors(doc, '', (('mode', _one_of({'prepare', 'prepare-and-launch'})),)),
        'decisions must be a list of text': field_errors(doc, '', (('decisions', STRINGS),)),
        'socles must be a list': field_errors(doc, '', (('socles', LIST),)),
        'batches must be a list': field_errors(doc, '', (('batches', LIST),)),
        'reviews must be a list': field_errors(doc, '', (('reviews', LIST),)),
        'artifacts must be an object': field_errors(doc, '', (('artifacts', OBJECT),)),
        'state.launch_ready must be boolean': field_errors(sobj, 'state', (('launch_ready', BOOL),)),
        'state.blockers must be a list of text': field_errors(sobj, 'state', (('blockers', STRINGS),)),
        'state.next_action must be nonempty text': field_errors(sobj, 'state', (('next_action', TEXT),)),
        'state.consumed must be an object': field_errors(sobj, 'state', (('consumed', OBJECT),)),
    }
    if isinstance(state, dict):
        missing = sorted({'phase', 'owner', 'next_action', 'blockers', 'runtime_refs', 'consumed', 'launch_ready'} - set(state))
        details['invalid state fields'] = ['state: missing ' + ', '.join(missing)] if missing else []
    v1_auth = ('authorization.launch must be boolean', 'authorization.source: text or null required',
               'authorization.scope must be a list of actions/cibles or null',
               'authorization.exclusions must be a list of text')
    for message, field in zip(v1_auth, AUTHORIZATION_FIELDS):  # not an object: one message for the whole field
        details[message] = field_errors(auth, 'authorization', (field,)) if isinstance(auth, dict) \
            else details['invalid authorization fields']
    for field in PROJECT_FIELDS:
        details[f'project.{field[0]}: text or null required'] = field_errors(project, 'project', (field,)) \
            if isinstance(project, dict) else details['invalid project fields']
    return details


# ---------------------------------------------------------------- wave v2

def _wait_shape(value):
    return (isinstance(value, dict) and member(value.get('kind'), WAVE_WAIT_KINDS)
            and all(text(value.get(k)) for k in ('detail', 'trigger', 'resume'))
            and 'from' in value and (value['from'] is None or member(value['from'], ACTIVE_FROM_WAIT)))


def _program_back_reference(wave_path, program_path):
    """True when program_path is a program whose outcomes reference wave_path."""
    try:
        program = load(program_path)
    except (OSError, ValueError):
        return False
    if kind_of(program) != 'program':
        return False
    for outcome in _items(program.get('outcomes')):
        ref = outcome.get('state_ref')
        if text(ref) and local_path(ref) and (program_path.parent / ref).resolve() == wave_path:
            return True
    return False


def _require(errors, cond, msg):
    if not cond:
        errors.append(msg)


def _wave_member_errors(doc, actors, errors):
    """Actor and intent rules of a v2 wave, read from the document alone; returns its intents."""
    require = functools.partial(_require, errors)
    require(isinstance(doc.get('actors'), list) and len(actors) == len(doc['actors']), 'actors must be a list of objects')
    for index, actor in enumerate(actors):
        require(text(actor.get('role')) and text(actor.get('correlation')) and member(sval(actor, 'status'), ACTOR_STATUSES)
                and (actor.get('ref') is None or text(actor.get('ref')))
                and (actor.get('target') is None or text(actor.get('target'))),
                f'actors[{index}]: role, correlation, status, ref(text|null), target(text|null) required')
    where = documentary_only(doc)
    if where:
        for index, actor in enumerate(actors):
            require(sval(actor, 'status') not in LIVE_ACTOR or documentary_role(actor.get('role'))
                    or migrated_legacy(doc, actor),
                    f'actors[{index}]: live actor with role {actor.get("role")!r} in a wave {where}: only role '
                    '"reviewer" (documentary review) may be live; record its end with status and evidence, '
                    'or authorize and pass launched first')
    correlations = [a.get('correlation') for a in actors if text(a.get('correlation'))]
    for corr in sorted({c for c in correlations if correlations.count(c) > 1}):
        first = next(a for a in actors if a.get('correlation') == corr)
        errors.append(f'duplicate actor correlation {corr}: actor {corr} already exists (role {first.get("role")!r}, '
                      f'status {first.get("status")!r}; a confirmed launch resolution, intent resolve or write '
                      '--resolve-intent, creates it): change it with {"op":"update","path":"actors","match":'
                      f'{{"correlation":{json.dumps(corr, ensure_ascii=False)}}},"value":{{...}}}}, never append it again')
    intents = _items(doc.get('intents'))
    require(isinstance(doc.get('intents'), list) and len(intents) == len(doc['intents']), 'intents must be a list of objects')
    seen, pending_targets = set(), set()
    for index, intent in enumerate(intents):
        label = f'intents[{index}]'
        ok = (text(intent.get('correlation')) and member(intent.get('op'), INTENT_OPS)
              and text(intent.get('target')) and member(sval(intent, 'status'), INTENT_STATUSES))
        require(ok, label + ': correlation, op, target, status required')
        if not ok:
            continue
        require(intent['correlation'] not in seen, label + ': duplicate correlation')
        seen.add(intent['correlation'])
        if intent['status'] == 'confirmed':
            require(text(intent.get('result_ref')) or text(intent.get('evidence')),
                    label + ': confirmed intent requires result_ref, or an evidence of what was observed')
        if intent['status'] == 'pending':
            key = (intent['op'], intent['target'])
            require(key not in pending_targets, label + ': second pending intent for the same op/target')
            pending_targets.add(key)
    return intents


def _wave_phase_errors(doc, state, phase, actors, intents, frozen, errors):
    """Review, wait and closing rules of a v2 wave, read from the document alone; frozen is its well-formed
    candidate, or None."""
    require = functools.partial(_require, errors)
    reviews = _items(doc.get('reviews'))
    for index, review in enumerate(doc.get('reviews') if isinstance(doc.get('reviews'), list) else []):
        if not isinstance(review, dict):
            continue
        seq = review.get('candidate_seq')
        top = frozen['seq'] if frozen is not None else 0
        require(seq is None or (type(seq) is int and 1 <= seq <= top),
                f'reviews[{index}].candidate_seq: expected null or the seq of a frozen candidate (1 to {top}), got '
                + (repr(seq) if type(seq) is int else got(seq)))
    if member(phase, WAITLIKE):
        require(_wait_shape(state.get('waiting')),
                f'{phase} requires state.waiting {{kind, detail, trigger, resume, from}}')
    else:
        require(state.get('waiting') is None, 'state.waiting must be null outside blocked and waiting phases')
    live_targets = [a.get('target') for a in actors if sval(a, 'status') in LIVE_ACTOR and text(a.get('target'))]
    require(len(live_targets) == len(set(live_targets)), 'two live actors on the same target')
    if member(phase, TERMINAL_PHASES):
        live = [a.get('correlation') for a in actors if sval(a, 'status') in LIVE_ACTOR]
        require(not live, f'{phase} with live or unknown actors (reconcile them first): ' + ', '.join(map(str, live)))
        pending = [i.get('correlation') for i in intents if sval(i, 'status') == 'pending']
        require(not pending, f'{phase} with unresolved intents: ' + ', '.join(map(str, pending)))
    if phase in {'completed', 'completed_partial'}:
        require(isinstance(doc.get('candidate'), dict), f'{phase} requires a frozen candidate')
        if frozen is not None:
            covering = [r for r in reviews if r.get('candidate_seq') == frozen['seq'] and r.get('artifact') == frozen['artifact']
                        and isinstance(r.get('sha256'), str) and r['sha256'].lower() == frozen['sha256'].lower()]
            require(bool(covering) and all(member(sval(r, 'status'), v1.DISPOSED_STATUSES) for r in covering),
                    f'{phase} requires disposed reviews of candidate artifact {frozen["artifact"]} '
                    f'with its sha256 on candidate_seq {frozen["seq"]}')
    if phase in {'failed', 'completed_partial'}:
        require(isinstance(doc.get('decisions'), list) and any(text(d) for d in doc['decisions']),
                'failed requires a recorded cause and resumption condition in decisions' if phase == 'failed' else
                'completed_partial requires the unqualified scope named in decisions')


def validate_wave2(doc, directory=None, check_paths=False, self_path=None):
    errors = []
    require = functools.partial(_require, errors)
    if not isinstance(doc, dict):
        return ['wave must be an object']
    state = doc.get('state') if isinstance(doc.get('state'), dict) else {}
    phase = sval(state, 'phase')
    require(member(phase, WAVE_V2_PHASES), 'invalid phase')
    live_files = check_paths and phase not in TERMINAL_PHASES
    actors = _items(doc.get('actors'))
    # Shared v1 field rules: project v2 onto the frozen v1 validator.
    projected = copy.deepcopy(doc)
    projected['schema_version'] = 1
    if isinstance(projected.get('state'), dict):
        pstate = projected['state']
        pstate['runtime_refs'] = [a.get('ref') for a in actors] or None
        if phase in {'waiting_human', 'waiting_runtime'}:
            pstate['phase'] = 'waiting_children'
        elif phase in {'failed', 'stopped'}:
            pstate['phase'] = 'blocked'
        if phase in WAITLIKE and not before_launch(state):
            pstate['phase'] = 'launched'
        if pstate.get('launch_ready') is True and not before_launch(state):
            pstate['launch_ready'] = False
    details = _v1_details(projected)
    for message in v1.validate(projected, directory, check_paths=live_files):
        replacement = details.get(message)
        if replacement:  # same rule, one message per faulty field with expected and received types
            errors.extend(m for m in replacement if m not in errors)
        else:
            errors.append(message)  # v1 rule shared by v2; no version prefix in a v2 report

    require(kind_of(doc) == 'wave2', 'schema_version must be the integer 2')
    auth = doc.get('authorization') if isinstance(doc.get('authorization'), dict) else {}
    require(auth.get('launch') is not True or text(auth.get('source')),
            f'authorization.source: expected nonempty text when authorization.launch is true, '
            f'got {got(auth.get("source"), "source" in auth)}')
    require(type(doc.get('revision')) is int and doc['revision'] >= 0, 'revision must be a non-negative integer')
    artifacts = doc.get('artifacts') if isinstance(doc.get('artifacts'), dict) else {}
    ref = doc.get('program_ref')
    require(ref is None or relative_ref(ref), 'program_ref must be null or a relative path')
    if relative_ref(ref) and self_path is not None:
        target = (Path(self_path).resolve().parent / ref).resolve()
        require(target.is_file() and _program_back_reference(Path(self_path).resolve(), target),
                'program_ref must resolve to an existing program whose outcomes reference this wave')
    cand = doc.get('candidate')
    cand_errors = [] if cand is None else field_errors(cand, 'candidate', (
        ('seq', ((lambda v: type(v) is int and v >= 1), 'integer >= 1')), ('ref', TEXT),
        ('artifact', ((lambda v: member(v, set(artifacts))), 'key of artifacts')), ('sha256', DIGEST)))
    cand_ok = not cand_errors
    errors.extend(cand_errors)
    if cand_ok and isinstance(cand, dict) and check_paths and directory is not None:
        errors.extend(candidate_errors(doc, directory))
    if live_files and directory is not None:
        consumed = state.get('consumed') if isinstance(state.get('consumed'), dict) else {}
        documentary = {}
        for review in _items(doc.get('reviews')):
            name = review.get('artifact')
            if (review.get('candidate_seq') is None and member(name, set(artifacts)) and name not in consumed
                    and digest(review.get('sha256'))):
                documentary.setdefault(name, set()).add(review['sha256'].lower())
        base = Path(directory).resolve()
        for name, shas in sorted(documentary.items()):
            if not local_path(artifacts[name]):
                continue
            target = (base / artifacts[name].replace('\\', '/')).resolve()
            if target.is_file() and base in target.parents:
                require(sha256_file(target) in shas,
                        f'{name}: no documentary review sha256 matches the local artifact (its reviews cover other bytes)')
    env = doc.get('envelope')
    errors.extend([] if env is None else field_errors(env, 'envelope', (('reason', TEXT),)))
    errors.extend(_envelope_round_errors(env, _list_field(doc, 'decisions')))
    intents = _wave_member_errors(doc, actors, errors)
    _wave_phase_errors(doc, state, phase, actors, intents, cand if cand_ok and isinstance(cand, dict) else None, errors)
    return errors


# ---------------------------------------------------------------- program

def _suspended(doc):
    out = set()
    for dec in _items(doc.get('decisions_pending')):
        if string_list(dec.get('suspends')):
            out.update(dec['suspends'])
    return out


def _outcome_resources(by_id, oid):
    values = by_id[oid].get('resources')
    return {r for r in values if isinstance(r, str)} if isinstance(values, list) else set()


def _outcome_wave(by_id, oid):
    ref = by_id[oid].get('state_ref')
    return os.path.normcase(posixpath.normpath(ref.replace('\\', '/'))) if text(ref) else None


def ready_view(doc):
    outcomes = [o for o in _items(doc.get('outcomes')) if text(o.get('id'))]
    by_id = {o['id']: o for o in outcomes}
    suspended = _suspended(doc)
    ready, admitted, waiting, blocked = [], [], {}, []
    for o in outcomes:
        status = sval(o, 'status')
        if status == 'admitted':
            admitted.append(o['id'])
        elif status in {'blocked', 'failed'}:
            blocked.append(o['id'])
        deps = o.get('depends_on') if string_list(o.get('depends_on')) else []
        unmet = [dep for dep in deps if by_id.get(dep, {}).get('status') != 'accepted']
        if o.get('waiting_on'):
            waiting[o['id']] = o['waiting_on'].get('kind') if isinstance(o['waiting_on'], dict) else 'invalid'
        elif status == 'pending' and unmet:
            waiting[o['id']] = 'depends_on ' + ', '.join(unmet)
        if status == 'pending' and not o.get('waiting_on') and o['id'] not in suspended and not unmet:
            ready.append(o['id'])
    res, wave_of = functools.partial(_outcome_resources, by_id), functools.partial(_outcome_wave, by_id)
    conflicts = []
    for i, a in enumerate(ready):
        for b in ready[i + 1:]:
            if res(a) & res(b):
                conflicts.append({'kind': 'ready-ready', 'outcomes': [a, b], 'resources': sorted(res(a) & res(b))})
        for holder in admitted:
            if res(a) & res(holder):
                conflicts.append({'kind': 'ready-admitted', 'outcomes': [a, holder], 'resources': sorted(res(a) & res(holder))})
    for i, a in enumerate(admitted):  # two admitted outcomes of the same wave share its resources by design
        for b in admitted[i + 1:]:
            if res(a) & res(b) and (wave_of(a) is None or wave_of(a) != wave_of(b)):
                conflicts.append({'kind': 'admitted-admitted', 'outcomes': [a, b], 'resources': sorted(res(a) & res(b))})
    return {'ready': ready, 'admitted': admitted, 'waiting': waiting, 'blocked': blocked,
            'resource_conflicts': conflicts,
            'note': 'Declared resources only; reserve real resources yourself. Do not use this view while consistency errors exist.'}


def _program_listing_errors(doc, errors):
    """Skill, status, outcome list and pending decision rules of a program, read from the document alone; returns its
    outcomes by id and its pending decisions."""
    require = functools.partial(_require, errors)
    skills = doc.get('skills_consumed')
    bad_skills = [i for i, s in enumerate(skills) if not (isinstance(s, dict) and text(s.get('name'))
                                                           and digest(s.get('sha256'))
                                                           and ('tree_sha256' not in s or digest(s['tree_sha256'])))] \
        if isinstance(skills, list) else None
    if bad_skills != []:
        errors.append('skills_consumed must list {name, sha256 (64 hex)}: ' +
                      (f'got {got(skills, "skills_consumed" in doc)}' if bad_skills is None
                       else f'invalid item at [{bad_skills[0]}]'))
    errors.extend('invalid program status: ' + m for m in
                  field_errors(doc, '', (('status', _one_of(PROGRAM_STATUSES)),)))
    require(text(doc.get('status_reason')),
            f'status_reason required: expected nonempty text, got {got(doc.get("status_reason"), "status_reason" in doc)}')
    raw_outcomes = doc.get('outcomes')
    outcomes = _items(raw_outcomes)
    require(isinstance(raw_outcomes, list) and outcomes and len(outcomes) == len(raw_outcomes),
            'outcomes: expected nonempty list of objects, got ' + list_shape(raw_outcomes, 'outcomes' in doc))
    errors.extend(f'outcomes[{i}].id: expected nonempty text, got {got(o.get("id"), "id" in o)}'
                  for i, o in enumerate(outcomes) if not text(o.get('id')))
    ids = [o['id'] for o in outcomes if text(o.get('id'))]
    require(len(ids) == len(set(ids)), 'duplicate outcome ID')
    by_id = {o['id']: o for o in outcomes if text(o.get('id'))}
    raw_decisions = doc.get('decisions_pending')
    decisions = _items(raw_decisions)
    require(isinstance(raw_decisions, list) and len(decisions) == len(raw_decisions),
            'decisions_pending: expected list of objects, got ' + list_shape(raw_decisions, 'decisions_pending' in doc,
                                                                             empty_ok=True))
    for index, dec in enumerate(decisions):
        errors.extend(field_errors(dec, f'decisions_pending[{index}]', (
            ('id', TEXT), ('question', TEXT), ('option', (text, 'nonempty text (a concrete option)')),
            ('effects', TEXT), ('suspends', ((lambda v: string_list(v) and all(x in by_id for x in v)),
                                             'list of known outcome ids, empty when it suspends nothing')))))
    return by_id, decisions


def _closure_shape(closure):
    return isinstance(closure, dict) and text(closure.get('source')) and text(closure.get('remaining'))


def _outcome_field_errors(oid, o, by_id, suspended, errors):
    """Rules of one outcome read from the program alone; returns its valid dependencies."""
    require = functools.partial(_require, errors)
    st = sval(o, 'status')
    require(member(st, OUTCOME_STATUSES), f'{oid}: invalid status: ' +
            '; '.join(field_errors(o, 'outcomes.' + oid, (('status', _one_of(OUTCOME_STATUSES)),))))
    require(text(o.get('outcome')) and text(o.get('next_action')), f'{oid}: outcome and next_action required: ' +
            '; '.join(field_errors(o, 'outcomes.' + oid, (('outcome', TEXT), ('next_action', TEXT)))))
    deps = o.get('depends_on')
    valid_deps = string_list(deps) and all(d in by_id for d in deps)
    require(valid_deps, f'{oid}: depends_on: expected list of known outcome ids, got '
            + (f'unknown {sorted(set(deps) - set(by_id))}' if string_list(deps) else got(deps, 'depends_on' in o, True)))
    deps = deps if valid_deps else []
    require(string_list(o.get('resources')),
            f'{oid}: resources must be a list of strings, got {got(o.get("resources"), "resources" in o, items=True)}')
    ref = o.get('state_ref')
    require(ref is None or local_path(ref), f'{oid}: state_ref must be null or a local relative path')
    if st == 'admitted':
        require(text(ref), f'{oid}: admitted requires state_ref')
    if st in {'accepted', 'accepted_partial'} and not text(ref):
        require(_closure_shape(o.get('closure')),
                f'{oid}: {st} requires state_ref (its closed wave) or, accepted outside any wave, '
                'closure {source, remaining} naming that acceptance')
    if st in {'admitted', 'accepted', 'accepted_partial'}:
        for dep in deps:
            require(sval(by_id[dep], 'status') == 'accepted', f'{oid}: {st} while dependency {dep} is not accepted')
    if st in {'accepted_partial', 'abandoned', 'failed'}:
        require(_closure_shape(o.get('closure')),
                f'{oid}: {st} requires closure {{source, remaining}}')
    wait = o.get('waiting_on')
    errors.extend([] if wait is None else field_errors(wait, f'outcomes.{oid}.waiting_on', (
        ('kind', _one_of(WAIT_KINDS)), ('detail', TEXT), ('trigger', TEXT))))
    is_human = isinstance(wait, dict) and wait.get('kind') == 'human'
    if is_human:
        require(oid in suspended, f'{oid}: human wait requires a pending decision that suspends it')
    if oid in suspended:
        require(is_human, f'{oid}: suspended by a pending decision but waiting_on is not human')
    if st in CLOSED_OUTCOMES:
        require(wait is None, f'{oid}: closed outcome cannot wait')
    return deps


def _program_closing_errors(doc, by_id, suspended, decisions, graph, partial_waves, errors):
    """Program rules judged once every outcome is read: partial waves, dependency cycle, status and milestone."""
    require = functools.partial(_require, errors)
    status = sval(doc, 'status')
    for ref, members in partial_waves.values():  # partiality is carried by at least one outcome not fully accepted
        if all(st == 'accepted' for _, st in members):
            require(False, f'{", ".join(oid for oid, _ in members)}: contradictory state: wave {ref} is '
                    'completed_partial but every outcome referencing it is fully accepted; record as accepted_partial '
                    '(with its closure) the outcome that carries the unqualified scope')
    require(not v1.cyclic_groups(graph), 'outcome dependency cycle')
    view = ready_view(doc)
    for oid in suspended & set(by_id):
        require(sval(by_id[oid], 'status') not in CLOSED_OUTCOMES, f'{oid}: decision suspends a closed outcome')
    if member(status, {'waiting_human', 'waiting_quota', 'waiting_runtime'}):
        require(not view['ready'], f'{status} while outcomes are ready: ' + ', '.join(view['ready']))
        unwaited = [o for o in view['admitted'] if not by_id[o].get('waiting_on')]
        require(not unwaited, f'{status} while admitted outcomes are not waiting: ' + ', '.join(unwaited))
    if status == 'waiting_human':
        require(bool(decisions), 'waiting_human requires decisions_pending')
    if status == 'completed':
        open_ = [o for o, v in by_id.items() if sval(v, 'status') not in CLOSED_OUTCOMES]
        require(not open_, 'completed with open outcomes: ' + ', '.join(open_))
        require(not [d for d in decisions if d.get('suspends')], 'completed with pending decisions that suspend outcomes')
    if status == 'active':
        moving = view['ready'] or [o for o in view['admitted'] if not by_id[o].get('waiting_on')]
        require(bool(moving), 'active without ready or unwaited admitted outcomes: declare a waiting status, stopped or completed')
    milestone = doc.get('last_milestone')
    errors.extend([] if milestone is None else
                  field_errors(milestone, 'last_milestone', tuple((k, TEXT) for k in ('at', 'summary', 'ref'))))


def validate_program(doc, directory=None, check_paths=False, self_path=None, closures=None, previous=None):
    """With closures (a list), an outcome still admitted on a terminal wave is appended there as
    (outcome id, state_ref, phase, resolved wave path) instead of being an error: the expected window before the
    index records it."""
    errors = []
    require = functools.partial(_require, errors)
    if not isinstance(doc, dict):
        return ['program must be an object']
    require(doc.get('schema') == PROGRAM_SCHEMA, 'schema must be ' + PROGRAM_SCHEMA)
    require(type(doc.get('revision')) is int and doc['revision'] >= 0,
            f'revision must be a non-negative integer, got {got(doc.get("revision"), "revision" in doc)}')
    owner = doc.get('owner')
    require(owner is None or (isinstance(owner, dict) and text(owner.get('role')) and text(owner.get('ref'))),
            'owner must be null or {role, ref}')
    errors.extend(field_errors(doc.get('mandate'), 'mandate', MANDATE_FIELDS, 'mandate' in doc))
    mandate = doc.get('mandate') if isinstance(doc.get('mandate'), dict) else {}
    require('sha256' not in mandate or digest(mandate['sha256']),
            f'mandate.sha256: expected 64 hex characters or absent, got {got(mandate.get("sha256"))}')
    if check_paths and directory is not None:
        try:
            check_mandate(doc, directory)
        except StateError as exc:
            errors.append(str(exc))
    by_id, decisions = _program_listing_errors(doc, errors)
    prior = {o['id']: o for o in _items(previous.get('outcomes')) if text(o.get('id'))} if previous is not None else {}
    graph = {i: set() for i in by_id}
    suspended = _suspended(doc)
    base = Path(directory).resolve() if directory is not None else None
    program_path = Path(self_path).resolve() if self_path is not None else None
    partial_waves = {}
    for oid, o in by_id.items():
        graph[oid].update(_outcome_field_errors(oid, o, by_id, suspended, errors))
        st, ref = sval(o, 'status'), o.get('state_ref')
        if base is not None and text(ref) and local_path(ref):
            target = (base / ref.replace('\\', '/')).resolve()
            if not (target.is_file() and base in target.parents):
                require(False, f'{oid}: state_ref not found inside program directory')
                continue
            try:
                wave = load(target)
            except (OSError, ValueError) as exc:
                require(False, f'{oid}: state_ref unreadable: {exc}')
                continue
            wkind = kind_of(wave)
            if wkind == 'wave2':
                werrors = validate_wave2(wave, target.parent, check_paths, self_path=target if program_path else None)
                if previous is not None and st in {'accepted', 'accepted_partial'} and not werrors:
                    old = prior.get(oid, {})
                    if old.get('status') != st or old.get('state_ref') != ref:
                        werrors.extend(candidate_errors(wave, target.parent))
            elif wkind == 'wave1':
                werrors = v1.validate(wave, target.parent, check_paths=check_paths)
            else:
                werrors = ['unknown wave schema']
            for message in werrors:
                errors.append(f'{oid}: wave: {message}')
            wstate = wave.get('state') if isinstance(wave, dict) and isinstance(wave.get('state'), dict) else {}
            wphase = sval(wstate, 'phase')
            if st == 'admitted' and member(wphase, TERMINAL_PHASES):
                if closures is not None:
                    closures.append((oid, ref, wphase, target))
                else:
                    require(False, f'{oid}: contradictory state: outcome admitted but wave is {wphase}')
            if st in {'accepted', 'accepted_partial'} and wphase not in {'completed', 'completed_partial'}:
                require(False, f'{oid}: contradictory state: outcome {st} but wave is {wphase}')
            if wphase == 'completed_partial':
                partial_waves.setdefault(target, (ref, []))[1].append((oid, st))
    _program_closing_errors(doc, by_id, suspended, decisions, graph, partial_waves, errors)
    return errors


def validate_any(doc, directory=None, check_paths=False, self_path=None):
    k = kind_of(doc)
    if k == 'program':
        return validate_program(doc, directory, check_paths, self_path)
    if k == 'wave2':
        return validate_wave2(doc, directory, check_paths, self_path)
    if k == 'wave1':
        return v1.validate(doc, directory, check_paths=check_paths)
    return ['unknown document schema']


# ---------------------------------------------------------------- guarded writes

WRITE_EXAMPLES = '''examples (--ops takes a JSON list, or - to read it from standard input in UTF-8, which spares shell
quoting and ops files; a path names object keys only, never a list index):
  set a field:          [{"op":"set","path":"status_reason","value":"B1 admitted"}]
  change a list item:   [{"op":"update","path":"outcomes","match":{"id":"B1"},
                          "value":{"status":"admitted","state_ref":"waves/b1/wave.json"}}]
  add a list item:      [{"op":"append","path":"decisions","value":"lot B1 cut in two"}]
  remove a list item:   [{"op":"remove","path":"decisions_pending","match":{"id":"D2"}}]
update merges value into the single item whose fields equal match; it refuses zero or several matches.
remove deletes the single item that holds every match key with exactly that JSON value (true is not 1, a missing
key is not null) and keeps the order of the others; it takes no value and refuses zero or several matches.

ops and a wave phase change in one revision (wave.json only; --transition takes the options of transition):
  write FILE --actor A --expect-revision N --transition preparing [--next-action TEXT]
        --ops '[{"op":"set","path":"program_ref","value":"../../program.json"}]'
  write FILE --actor A --expect-revision N --transition ready
        --ops '[{"op":"set","path":"state.launch_ready","value":true}]'
  write FILE --actor A --expect-revision N --transition launched        (one intent per actor of this start)
        --ops '[{"op":"append","path":"intents","value":{"correlation":"w1/A/author/1","op":"launch","target":"A",
                 "status":"pending"}}, ...]'
  write FILE --actor A --expect-revision N --transition blocked --waiting-kind dependency --detail "input missing"
        --trigger "input delivered" --resume "resume preparing"
  The phase change applies after the ops, under the rules of transition. With --transition, ops leave state,
  state.phase and state.waiting to it, and a nonempty --next-action prevails over a state.next_action set by the ops.
  --ops may be omitted. Before the first launch, a launch-context change in the same write still resets state.launch_ready to false.

actor return in one command (signal receipt and application in a single revision; the launch receipt is already resolved):
  write FILE --actor A --expect-revision N --record-event ID --kind K [--candidate-seq S]
        --ops '[{"op":"update","path":"actors","match":{"correlation":"CORR"},
                "value":{"status":"completed","evidence":"report path or signal id"}}]'
  The signal is recorded first, as event does; the write runs only when it is new or received but unapplied on
  a wave not closed, otherwise its class is reported, nothing is written and the exit code is 1. After the write,
  event.effect reads "applied by this write". A refused write, invalid --ops included, leaves the event recorded
  and unapplied: rerun the same command once the cause is fixed. A failure after the prepare line leaves the event
  uncertain: run reconcile, never rerun.
  ops apply after the resolution and are judged from it: they never change an intent, the actor it creates or
  revives stays, and any actor status change needs that actor's own new "evidence", recorded nowhere in the state
  before the command nor by the resolution; an applied signal is no substitute. The tool checks that the evidence
  is declared and new, not that it is true, nor which actor a signal concerns.
  The same ops may also freeze the candidate and append the pending intent of its reviewer.
  Only while the launch intent is still pending, add --resolve-intent CORR --status confirmed --result-ref R to the
  same command: a resolved intent is immutable and would refuse it.
  A launch proven without receipt: --status confirmed --evidence "what was observed", no --result-ref; the actor
  is born with ref null and that evidence, then takes the status the ops give it, with their own evidence.'''


COMMAND_EXAMPLES = {
    'write': WRITE_EXAMPLES,
    'claim': '''example (--actor, --role and --expect-revision are required; N is the revision you read):
  claim FILE --actor A --role pilot --expect-revision N
  claim FILE --actor B --role pilot --expect-revision N --takeover --evidence "stop of A confirmed by task list"''',
    'transition': '''examples (--to, --actor and --expect-revision are required):
  transition FILE --actor A --expect-revision N --to preparing --next-action "write the mandates"
  transition FILE --actor A --expect-revision N --to blocked --waiting-kind dependency --detail "input missing"
             --trigger "input delivered" --resume "resume preparing"
  transition FILE --actor A --expect-revision N --to integrating --applies-event task-1:run-1''',
    'event': '''example (--actor, --id and --kind are required; event takes no --expect-revision):
  event FILE --actor A --id task-1:run-1 --kind review [--candidate-seq S] [--detail TEXT]
then apply it: write ... --applies-event task-1:run-1, or ack if it changes nothing.''',
    'intent': '''examples (FILE comes before the action; --actor, --expect-revision and --correlation are required):
  intent FILE add --actor A --expect-revision N --correlation w1/A/champion/1 --op launch --target A
  intent FILE resolve --actor A --expect-revision N --correlation w1/A/champion/1 --status confirmed
         --result-ref task-1 --role champion''',
    'reconcile': '''example (--actor, --op and --evidence are required; the op id is listed by resume):
  reconcile FILE --actor A --op op:wave.json:3:1a2b3c4d --evidence "state sha256 compared with the prepare line"
  add --declare committed|not_committed only when the bytes match neither side (the owner alone may declare)''',
    'dispose': '''example (--actor, --id, --disposition and --evidence are required; terminal waves only):
  dispose FILE --actor A --id task-1:run-1 --disposition late --evidence "wave stopped before this return"''',
    'ack': '''example (--actor, --expect-revision and --id are required):
  ack FILE --actor A --expect-revision N --id task-1:run-1 --reason "signal needs no state change"''',
}


def _list_in_path(path, parts, index):
    """Refusal for a path that walks into a list, pointing to update with match."""
    prefix = '.'.join(parts[:index])
    return StateError(f'{path}: {prefix} is a list; a path cannot index a list item. Use '
                      f'{{"op":"update","path":"{prefix}","match":{{"<key>":"<value>"}},"value":{{...}}}} '
                      '(see write --help)')


def _get(doc, path):
    node = doc
    parts = path.split('.')
    for index, part in enumerate(parts):
        if isinstance(node, list):
            raise _list_in_path(path, parts, index)
        if not isinstance(node, dict) or part not in node:
            raise StateError(f'path not found: {path}')
        node = node[part]
    return node


def _set(doc, path, value):
    parts = path.split('.')
    node = doc
    for index, part in enumerate(parts[:-1]):
        if isinstance(node.get(part) if isinstance(node, dict) else None, list):
            raise _list_in_path(path, parts, index + 1)
        if not isinstance(node, dict) or not isinstance(node.get(part), dict):
            raise StateError(f'path not found: {path}')
        node = node[part]
    node[parts[-1]] = value


def _exact_json_equal(a, b):
    """JSON equality that keeps true apart from 1 and false apart from 0, at any depth."""
    if type(a) is bool or type(b) is bool:
        return type(a) is type(b) and a is b
    if isinstance(a, dict) and isinstance(b, dict):
        return set(a) == set(b) and all(_exact_json_equal(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_exact_json_equal(x, y) for x, y in zip(a, b))
    return type(a) is type(b) and a == b


def _invalid_op(op):
    return not isinstance(op, dict) or not member(op.get('op'), {'set', 'append', 'update', 'remove'}) or not text(op.get('path'))


def apply_ops(doc, ops):
    """Apply set/append/update/remove operations; owner, revision and schema are tool-managed."""
    result = copy.deepcopy(doc)
    if not isinstance(ops, list) or not ops:
        raise StateError('ops must be a nonempty list')
    for op in ops:
        if _invalid_op(op):
            raise StateError(f'invalid op: {op!r}')
        path = op['path']
        for managed in MANAGED_PATHS:
            if path == managed or path.startswith(managed + '.'):
                raise StateError(f'{path} is managed by claim/migrate, not by ops')
        if op['op'] == 'set':
            _set(result, path, copy.deepcopy(op.get('value')))
        elif op['op'] == 'append':
            target = _get(result, path)
            if not isinstance(target, list):
                raise StateError(f'{path} is not a list')
            target.append(with_item_defaults(copy.deepcopy(op.get('value')), ITEM_DEFAULTS.get((kind_of(result), path))))
        elif op['op'] == 'remove':
            if 'value' in op:
                raise StateError('remove takes path and match, not value')
            target = _get(result, path)
            match = op.get('match')
            if not isinstance(target, list) or not isinstance(match, dict) or not match:
                raise StateError(f'remove needs a list path and a nonempty match: {path}')
            hits = [i for i, item in enumerate(target) if isinstance(item, dict)
                    and all(k in item and _exact_json_equal(item[k], v) for k, v in match.items())]
            if len(hits) != 1:
                raise StateError(f'remove on {path} must match exactly one item, matched {len(hits)}')
            del target[hits[0]]
        else:
            target = _get(result, path)
            match = op.get('match')
            if not isinstance(target, list) or not isinstance(match, dict) or not match:
                raise StateError(f'update needs a list path and a nonempty match: {path}')
            hits = [item for item in target if isinstance(item, dict) and all(item.get(k) == v for k, v in match.items())]
            if len(hits) != 1:
                raise StateError(f'update on {path} must match exactly one item, matched {len(hits)}')
            if not isinstance(op.get('value'), dict):
                raise StateError('update value must be an object')
            hits[0].update(copy.deepcopy(op['value']))
    return result


def _owner_of(doc):
    if kind_of(doc) == 'program':
        return doc.get('owner')
    return (doc.get('state') or {}).get('owner') if isinstance(doc.get('state'), dict) else None


def owner_ref(doc):
    owner = _owner_of(doc)
    if owner is None or isinstance(owner, dict):
        return (owner or {}).get('ref')
    raise MalformedOwner(f'owner is malformed (got {got(owner)}, expected null or {{role, ref}}): record the owner '
                         'again with claim --takeover --evidence')


def previous_owner(doc):
    owner = _owner_of(doc)
    return owner.get('ref') if isinstance(owner, dict) else owner


def wait_origin(state):
    waiting = state.get('waiting') if isinstance(state, dict) else None
    return waiting.get('from') if isinstance(waiting, dict) else None


def launch_context_changes(old, new):
    """Launch-context fields changed, before launch, by a write whose new version declares launch_ready true.
    launch_ready only guards the entry into launched: once the wave is launched it no longer moves."""
    ostate, nstate = old.get('state'), new.get('state')
    if not (isinstance(ostate, dict) and isinstance(nstate, dict) and nstate.get('launch_ready') is True
            and before_launch(ostate)):
        return []
    changed = [f for f in LAUNCH_CONTEXT if old.get(f) != new.get(f)]
    changed += [f'state.{k}' for k in ('consumed', 'blockers') if ostate.get(k) != nstate.get(k)]
    return changed


def evidences(value):
    """Every text recorded under an "evidence" key, at any depth."""
    if isinstance(value, dict):
        own = {value['evidence']} if isinstance(value.get('evidence'), str) else set()
        return own.union(*(evidences(v) for v in value.values()))
    if isinstance(value, list):
        return set().union(*(evidences(v) for v in value))
    return set()


def check_evolution(old, new, owner_change=False, before=None):
    """Invariants between two versions of the same document. With before, new is what ops made of old (before is the
    state preceding the resolution that produced old) and existing intents stay unchanged. An actor's status change
    needs its own evidence, recorded nowhere in old nor in before: declared and new, never certified true."""
    errors = []
    k = kind_of(old)
    if kind_of(new) != k:
        return ['document kind changed']
    for field in ('schema', 'schema_version', 'migrated_from'):
        if old.get(field) != new.get(field):
            errors.append(f'{field} is immutable')
    if not owner_change and _owner_of(old) != _owner_of(new):
        errors.append('owner changes only through claim')
    if k == 'wave2':
        ostate, nstate = old.get('state') or {}, new.get('state') or {}
        po, pn = sval(ostate, 'phase'), sval(nstate, 'phase')
        if po in TERMINAL_PHASES and not owner_change:
            index = old.get('program_ref')
            errors.append(f'wave is terminal ({po}); record late signals with event, start a new wave to resume; a '
                          'receipt after the closure (push, publication, late return) goes to the program index '
                          f'({"program_ref " + index if text(index) else "the program.json whose outcome references this wave"}): '
                          'write it there (last_milestone, outcome closure or decision), not in this wave')
        elif pn != po and pn not in TRANSITIONS.get(po, set()):
            hint = ('; a wait entered from planning keeps waiting.from=null and resumes to preparing'
                    if po in WAITLIKE and pn == 'planning' else '')
            errors.append(f'transition {po} -> {pn} not allowed{hint}')
        elif pn == 'launched' and po == 'ready' and nstate.get('launch_ready') is not True:
            errors.append('entering launched requires state.launch_ready=true, set by the owner after checking the launch context')
        if not before_launch(ostate) and nstate.get('launch_ready') != ostate.get('launch_ready'):
            errors.append('state.launch_ready only guards the entry into launched: it no longer changes once the wave '
                          'is launched')
        origin = wait_origin(ostate) if po in WAITLIKE else None
        if po not in WAITLIKE and pn in WAITLIKE:
            entered = wait_origin(nstate)
            expected = po if po in ACTIVE_FROM_WAIT else None
            if entered != expected:
                errors.append(f'entering {pn} from {po} requires waiting.from={expected}, not {entered}')
        if po in WAITLIKE and pn in WAITLIKE and wait_origin(nstate) != origin:
            errors.append(f'waiting origin {origin} cannot be changed while waiting')
        if po in WAITLIKE and pn in ACTIVE_FROM_WAIT and pn != (origin or 'preparing'):
            errors.append(f'wait was entered from {origin}; resume to {origin}, not {pn}' if origin else
                          f'wait was entered before launch (waiting.from=null); resume to preparing, not {pn}: the wave '
                          'enters launched only from ready, with state.launch_ready=true')
        if old.get('program_ref') is not None and new.get('program_ref') != old.get('program_ref'):
            errors.append('program_ref is immutable once set')
        oa = {a['correlation']: a for a in _items(old.get('actors')) if text(a.get('correlation'))}
        na = {a['correlation']: a for a in _items(new.get('actors')) if text(a.get('correlation'))}
        oi = {i['correlation']: i for i in _items(old.get('intents')) if text(i.get('correlation'))}
        ni = {i['correlation']: i for i in _items(new.get('intents')) if text(i.get('correlation'))}
        for corr, intent in ni.items():
            if corr not in oi and sval(intent, 'status') != 'pending':
                errors.append(f'intent {corr} must be created pending, before the runtime call')
        changed = sorted(c for c, intent in oi.items() if ni.get(c) != intent) if before is not None else []
        if changed:
            errors.append(f'intent {changed[0]} changes only through intent resolve or write --resolve-intent, which '
                          'record or revive its actor; ops leave existing intents unchanged')
        known = evidences(old) | evidences(before)
        for corr, actor in oa.items():
            if corr not in na:
                errors.append(f'actor {corr} removed (keep actors; mark their status)')
                continue
            for field in ('ref', 'target'):
                if actor.get(field) and na[corr].get(field) != actor.get(field):
                    errors.append(f'actor {corr}: known {field} is immutable')
            evidence = na[corr].get('evidence')
            if sval(na[corr], 'status') != sval(actor, 'status'):
                if not text(evidence) or evidence in known:
                    errors.append(f'actor {corr}: {actor.get("status")} -> {na[corr].get("status")} needs its own new '
                                  'evidence: an "evidence" recorded nowhere in the state before (report path, task '
                                  'status read, signal id); the tool checks it is declared and new, not that it is true')
                known.add(evidence)
        where = documentary_only(new)
        for corr, actor in sorted(na.items()):
            role = actor.get('role')
            if where and not documentary_role(role) and (corr not in oa or oa[corr].get('role') != role):
                errors.append(f'actor {corr}: role {role!r} refused in a wave {where}: only a documentary '
                              'review, --role reviewer')
        for corr in sorted(set(na) - set(oa)):
            linked = ni.get(corr)
            if not linked or sval(linked, 'status') != 'confirmed' or linked.get('op') != 'launch':
                errors.append(f'actor {corr} needs a confirmed launch intent with the same correlation')
            elif na[corr].get('target') != linked.get('target'):
                errors.append(f'actor {corr} target must be its launch intent target')
        for corr, intent in ni.items():
            if corr in oi or intent.get('op') != 'launch':
                continue
            for actor in na.values():
                if sval(actor, 'status') in LIVE_ACTOR and actor.get('target') == intent.get('target'):
                    errors.append(f'launch intent {corr}: actor {actor.get("correlation")} on {intent.get("target")} '
                                  f'is {sval(actor, "status")}; reconcile it first')
                elif sval(actor, 'status') == 'unknown' and actor.get('target') is None:
                    errors.append(f'launch intent {corr}: actor {actor.get("correlation")} has unknown status and no '
                                  'known target; reconcile it before any launch in this wave')
        oc, nc = old.get('candidate'), new.get('candidate')
        if isinstance(oc, dict):
            old_seq = oc.get('seq') if type(oc.get('seq')) is int else 0
            if not isinstance(nc, dict) or type(nc.get('seq')) is not int or nc['seq'] < old_seq:
                errors.append('candidate seq cannot decrease or disappear')
            elif nc.get('seq') == oc.get('seq') and nc != oc:
                errors.append('a frozen candidate is immutable; freeze a new seq')
        errors.extend(_check_envelope_evolution(old, new))
    elif k == 'program':
        oo = {o['id']: o for o in _items(old.get('outcomes')) if text(o.get('id'))}
        no = {o['id']: o for o in _items(new.get('outcomes')) if text(o.get('id'))}
        for oid, o in oo.items():
            if oid not in no:
                errors.append(f'outcome {oid} removed (close it with abandoned and a source)')
            elif sval(o, 'status') in CLOSED_OUTCOMES and sval(no[oid], 'status') != sval(o, 'status'):
                errors.append(f'outcome {oid} is closed ({o.get("status")})')
        if sval(old, 'status') in {'completed', 'stopped'} and sval(new, 'status') != sval(old, 'status'):
            errors.append(f'program is {old.get("status")}; a new mandate starts a new program')
    return errors


MOTIVE_MIN = 3


def meaningful(value):
    """At least three letters or decimal digits: the tool checks that a motive says something, never its worth."""
    return isinstance(value, str) and sum(ch.isalpha() or ch.isdecimal() for ch in value) >= MOTIVE_MIN


# ---------------------------------------------------------------- opt-in review bound

ROUND_LIMIT = ((lambda v: type(v) is int and v >= 1), 'integer >= 1')
ROUND_FIELDS = (('max_candidate_rounds', ((lambda v: v is None or ROUND_LIMIT[0](v)), 'null or ' + ROUND_LIMIT[1])),
                ('overrides', ((lambda v: v is None or isinstance(v, list)), 'null or list of objects')))
MOTIVE = (meaningful, f'text with at least {MOTIVE_MIN} letters or decimal digits')
OVERRIDE_FIELDS = (('authority', MOTIVE), ('reason', MOTIVE), ('new_limit', ((lambda v: type(v) is int), 'integer')))


def _list_field(mapping, key):
    """The list held under key, or [] when the mapping or the value has another shape."""
    value = mapping.get(key) if isinstance(mapping, dict) else None
    return value if isinstance(value, list) else []


def _bounded_limit(env):
    """envelope.max_candidate_rounds when the wave opted into a bound (an integer >= 1, never a bool), else None:
    without it the envelope stays free, reason and every other key included."""
    limit = env.get('max_candidate_rounds') if isinstance(env, dict) else None
    return limit if ROUND_LIMIT[0](limit) else None


def _override_decision(entry):
    """The exact decisions line that traces one override: compact JSON, so two different overrides never share a
    line and the line never holds a raw line break. Call it on a well-formed entry only."""
    payload = {'limit': entry['new_limit'], 'authority': entry['authority'], 'reason': entry['reason']}
    return 'envelope-override:' + json.dumps(payload, ensure_ascii=False, separators=(',', ':'))


def _lot(doc, entry):
    """Lot a candidate or a review is charged to: its batch when the wave opted into envelope.rounds_per_batch, else
    None, the whole wave. Without that option a batch key keeps no meaning, as before it existed."""
    env = doc.get('envelope')
    lot = entry.get('batch') if isinstance(env, dict) and env.get('rounds_per_batch') is True else None
    return lot if isinstance(lot, (str, type(None))) else (f'{lot!r} (not a string)',)  # a tuple equals no socle id


def _rounds(doc, entries, key):
    """(seq, lot) of each entry whose key holds a seq: the current candidate, or its reviews."""
    return {(e[key], _lot(doc, e)) for e in _items(entries) if type(e.get(key)) is int}


def _evaluated_rounds(doc):
    """Rounds a bound counts: the candidate seqs that hold at least one done review, each with its lot."""
    return _rounds(doc, [r for r in _items(doc.get('reviews')) if sval(r, 'status') == 'done'], 'candidate_seq')


def _envelope_round_errors(env, decisions):
    """Shape of the opt-in review bound. Overrides are checked only on a bounded wave: each one raises the limit
    and is traced by its exact line in decisions."""
    if not isinstance(env, dict):
        return []  # the envelope type has its own message
    declared = {'max_candidate_rounds': None, 'overrides': None, **env}  # an absent key reads as null
    limit = _bounded_limit(env)
    if limit is None:
        return field_errors(declared, 'envelope', ROUND_FIELDS[:1])
    errors = field_errors(declared, 'envelope', ROUND_FIELDS[1:])
    for index, entry in enumerate(_list_field(env, 'overrides')):
        label = f'envelope.overrides[{index}]'
        problems = field_errors(entry, label, OVERRIDE_FIELDS)
        if not problems:
            line = _override_decision(entry)
            if entry['new_limit'] <= limit:
                problems.append(f'{label}.new_limit: expected an integer above {limit} (each override raises the '
                                f'limit), got {entry["new_limit"]}')
            if line not in decisions:
                problems.append(f'{label}: decisions must hold its exact line {line}')
            limit = max(limit, entry['new_limit'])
        errors.extend(problems)
    return errors


def _check_envelope_evolution(old, new):
    """Rules of a bounded wave between two versions: done reviews of evaluated candidates stay, the bound and the
    recorded overrides are immutable, a new override brings its decisions line in the same write, and a new
    candidate freeze is refused once the evaluated rounds reach the limit in force before the write."""
    old_env = old.get('envelope')
    new_env = new.get('envelope')
    old_limit = _bounded_limit(old_env)
    new_limit = _bounded_limit(new_env)
    if (old_limit, new_limit) == (None, None):
        return []
    old_eval = _evaluated_rounds(old)
    new_eval = _evaluated_rounds(new)
    # Every recorded trace binds a seq to its lot, a pending review included; only done reviews count as rounds.
    rounds = (_rounds(old, [old.get('candidate')], 'seq') | _rounds(old, old.get('reviews'), 'candidate_seq')
              | _rounds(new, [new.get('candidate')], 'seq') | _rounds(new, new.get('reviews'), 'candidate_seq'))
    new_overrides = _list_field(new_env, 'overrides')
    old_overrides = _list_field(old_env, 'overrides') if old_limit is not None else []
    old_decisions, new_decisions = _list_field(old, 'decisions'), _list_field(new, 'decisions')
    socles = {str(s.get('id')) for s in _items(new.get('socles'))}
    named = dict(map(reversed, rounds)).keys()  # lots of these rounds, None for the whole wave
    errors = [f'batch {lot!r}: expected null (whole wave) or a socle id ({", ".join(sorted(socles))})'
              for lot in sorted(named - {None, *socles}, key=repr)]
    if len(dict(rounds)) < len(rounds):
        errors.append('a candidate_seq belongs to one batch only: give each review the batch of the candidate it '
                      'covers (envelope.rounds_per_batch), and set that option before naming a batch')
    if old_eval - new_eval:
        errors.append(f'evaluated candidate_seq {", ".join(map(str, sorted(dict(old_eval - new_eval))))} cannot be removed '
                      'on a bounded wave (envelope.max_candidate_rounds): keep at least one done review of each '
                      'evaluated candidate, with its batch unchanged')
    if old_limit not in (None, new_limit):
        return errors + [f'envelope.max_candidate_rounds is immutable once set ({old_limit}): it cannot be changed, '
                         'set to null or removed; raise the limit with a new envelope.overrides entry']
    if not _exact_json_equal(new_overrides[:len(old_overrides)], old_overrides):
        errors.append('envelope.overrides: recorded overrides are immutable; only append a new entry at the end')
    for entry in new_overrides[len(old_overrides):]:
        if not field_errors(entry, 'envelope.overrides', OVERRIDE_FIELDS):  # a malformed entry is left to validation
            line = _override_decision(entry)
            if line not in new_decisions or line in old_decisions:
                errors.append('envelope.overrides: a new override needs its exact line added to decisions in the '
                              f'same write, never a line the state already held: {line}')
    oc, nc = old.get('candidate'), new.get('candidate')
    if isinstance(nc, dict) and type(nc.get('seq')) is int and (
            not isinstance(oc, dict) or (type(oc.get('seq')) is int and nc['seq'] > oc['seq'])):
        # Limit in force before this write: the last recorded override, else the bound (new_limit equals old_limit
        # here, or is the bound this very write sets). An override added by this write does not count yet.
        limits = [new_limit] + [e['new_limit'] for e in _items(old_overrides[-1:]) if type(e.get('new_limit')) is int]
        # A round that names no lot covers the whole wave: it counts for every lot, so naming lots midway resets nothing.
        prior_eval = {seq for seq, lot in old_eval | new_eval if seq < nc['seq'] and lot in (None, _lot(new, nc))}
        if len(prior_eval) >= limits[-1]:
            errors.append(f'envelope.max_candidate_rounds: {len(prior_eval)} evaluated candidate rounds reach the '
                          f'limit {limits[-1]}, candidate seq {nc["seq"]} cannot be frozen (counted for batch '
                          f'{json.dumps(_lot(new, nc), ensure_ascii=False)}, null being the whole wave: rounds count per lot '
                          'when envelope.rounds_per_batch is true and the candidate and its reviews name their batch); '
                          'first record, in a write '
                          'of its own, an envelope.overrides entry {authority, reason, new_limit} with its exact '
                          'JSON line in decisions: envelope-override:{"limit":<new_limit>,"authority":"...",'
                          '"reason":"..."}')
    return errors


# ---------------------------------------------------------------- size warnings

ENVELOPE_WARN_BYTES = 8192  # compact UTF-8 bytes of one wave envelope
OUTCOME_WARN_BYTES = 16384  # compact UTF-8 bytes of one outcome
OUTCOMES_TOTAL_WARN_BYTES = 262144  # compact UTF-8 bytes of the whole outcomes list
SIZE_ADVICE = {
    'envelope_size': 'keep in envelope what bounds the wave; move reports, logs and review texts to files named in '
                     'artifacts',
    'outcome_size': 'keep in the outcome what the index needs; move its history and reports to its wave or to a '
                    'file it references',
    'outcomes_total_size': 'every resume reads the whole outcomes list: move the detail of closed outcomes to their '
                           'waves or to files they reference'}


def _compact_bytes(value):
    """UTF-8 size of the compact JSON of a value; a lone surrogate that strict JSON admits is counted escaped."""
    return len(json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode('utf-8', errors='backslashreplace'))


def _size_warning(kind, target, value, threshold):
    size = _compact_bytes(value)
    return [{'kind': kind, 'target': target, 'compact_bytes': size, 'threshold_bytes': threshold,
             'advice': SIZE_ADVICE[kind]}] if size > threshold else []


def _referenced_waves(doc, directory):
    """Documents of the waves an index references, by the first state_ref that names each file: read once per
    resolved file, inside the index directory only, an unreadable file being skipped as index_drifts does."""
    out, seen, base = {}, set(), Path(directory).resolve()
    for o in _items(doc.get('outcomes')):
        ref = o.get('state_ref')
        if local_path(ref):
            target = (base / ref.replace('\\', '/')).resolve()
            try:
                if target not in seen and base in target.parents:
                    out[ref] = load(target)
            except (OSError, ValueError):
                pass
            seen.add(target)
    return out


def _size_warnings(doc, waves=None):
    """Sizes worth a look, never a refusal: the envelope of each wave that is not terminal (waves maps a state_ref
    to its document; without it, doc itself under the target 'envelope'), each outcome of an index and its whole
    outcomes list. Only a size strictly above its threshold is reported."""
    out = []
    for target, wave in (waves or {'envelope': doc}).items():
        if kind_of(wave) == 'wave2' and sval(wave.get('state'), 'phase') not in TERMINAL_PHASES:
            out += _size_warning('envelope_size', target, wave.get('envelope'), ENVELOPE_WARN_BYTES)
    if kind_of(doc) == 'program':
        for o in _items(doc.get('outcomes')):
            out += _size_warning('outcome_size', o.get('id'), o, OUTCOME_WARN_BYTES)
        out += _size_warning('outcomes_total_size', 'outcomes', doc.get('outcomes'), OUTCOMES_TOTAL_WARN_BYTES)
    return out


def drifted_artifacts(doc, directory, closing=False):
    """Consumed artifacts whose file is present and no longer matches the recorded sha256. An absent or unreadable
    file is left to check --check-paths, as before; a closed wave, an archive, is not signalled."""
    if kind_of(doc) not in {'wave1', 'wave2'} or directory is None:
        return []
    state = doc.get('state') if isinstance(doc.get('state'), dict) else {}
    if sval(state, 'phase') in TERMINAL_PHASES and not closing:
        return []
    artifacts = doc.get('artifacts') if isinstance(doc.get('artifacts'), dict) else {}
    consumed = state.get('consumed') if isinstance(state.get('consumed'), dict) else {}
    base, out = Path(directory).resolve(), []
    for name, entry in sorted(consumed.items()):
        rel = artifacts.get(name)
        if not (isinstance(entry, dict) and digest(entry.get('sha256')) and local_path(rel)):
            continue
        target = (base / rel.replace('\\', '/')).resolve()
        try:
            actual = sha256_file(target) if target.is_file() and base in target.parents else None
        except OSError:
            actual = None
        if actual is not None and actual != entry['sha256'].lower():
            out.append({'artifact': name, 'path': rel, 'consumed_sha256': entry['sha256'], 'file_sha256': actual})
    return out


def index_drifts(doc, directory):
    """Drifted consumed artifacts of the active waves an index references, by outcome id."""
    out, base = {}, Path(directory).resolve()
    for o in _items(doc.get('outcomes')):
        ref = o.get('state_ref')
        if text(o.get('id')) and local_path(ref):
            target = (base / ref.replace('\\', '/')).resolve()
            try:
                inside = target.is_file() and base in target.parents  # the validator's own containment rule
                drifts = drifted_artifacts(load(target), target.parent) if inside else []
            except (OSError, ValueError):
                drifts = []
            if drifts:
                out[o['id']] = drifts
    return out


def _same_ref(a, b):
    """Two state_ref spellings of the same wave file (separator, '.' segments, case on Windows)."""
    def norm(ref):
        return os.path.normcase(posixpath.normpath(ref.replace('\\', '/')))
    return norm(a) == norm(b)


def _migration_of(directory, nref, ref):
    """True when the wave at nref is the migrate copy of the wave at ref (its migrated_from sha256 is ref's bytes):
    pointing an outcome to its canonical state at adoption is not leaving its wave."""
    if directory is None or not (local_path(nref) and local_path(ref)):
        return False
    base = Path(directory).resolve()
    try:
        source = sha256_file(base / ref.replace('\\', '/'))
        origin = load(base / nref.replace('\\', '/')).get('migrated_from')
    except (OSError, ValueError, AttributeError):
        return False
    return isinstance(origin, dict) and origin.get('sha256') == source


def _wave_phase(directory, ref):
    """Phase of the wave a state_ref designates, or None when it cannot be read."""
    if directory is None or not local_path(ref):
        return None
    try:
        wave = load(Path(directory).resolve() / ref.replace('\\', '/'))
    except (OSError, ValueError):
        return None
    return sval(wave.get('state'), 'phase') if isinstance(wave, dict) else None


def _changed_fields(old_items, new_items, identity, fields):
    """(index, field, value) that a write adds or changes in a list. A new entry identical to an inherited one is
    inherited; an entry of the same identity (same key fields) is an update, judged on the fields it changes; any
    other entry is added, judged on all fields. Each inherited entry is matched once."""
    def dump(value):
        return json.dumps(value, sort_keys=True, ensure_ascii=False)
    pool = [dump(item) for item in old_items]
    rest, pending = list(old_items), []
    for index, item in enumerate(new_items):
        if dump(item) in pool:
            pool.remove(dump(item))
            rest.remove(next(o for o in rest if dump(o) == dump(item)))
        else:
            pending.append((index, item))
    out = []
    for index, item in pending:
        twin = next((o for o in rest if dump([o.get(k) for k in identity]) == dump([item.get(k) for k in identity])),
                    None)
        if twin is not None:
            rest.remove(twin)
        out.extend((index, f, item.get(f)) for f in fields if twin is None or dump(twin.get(f)) != dump(item.get(f)))
    return out


def introduced_refusals(old, new, directory=None):
    """Refusals that fall only on what a write adds or changes (old None: a creation by init). A value the state
    already holds, unchanged, stays valid and never makes a write on a neighbouring field refused."""
    old, errors = old or {}, []

    def motive(label, value, how):
        if not meaningful(value):
            errors.append(f'{label}: expected a motive with at least {MOTIVE_MIN} letters or decimal digits, got '
                          f'{json.dumps(value, ensure_ascii=False)}; {how}')

    if kind_of(new) == 'wave2':
        for index, field, value in _changed_fields(_items(old.get('reviews')), _items(new.get('reviews')),
                                                   ('artifact', 'sha256', 'candidate_seq'), ('disposition', 'reference')):
            if value is not None:
                motive(f'reviews[{index}].{field}', value,
                       'write what the review found or why none is needed, and where it is recorded')
        env, oenv = new.get('envelope'), old.get('envelope')
        if isinstance(env, dict) and (not isinstance(oenv, dict) or env.get('reason') != oenv.get('reason')):
            motive('envelope.reason', env.get('reason'), 'say why this review bound fits the risk')
        state = new.get('state') if isinstance(new.get('state'), dict) else {}
        ostate = old.get('state') if isinstance(old.get('state'), dict) else {}
        wait, owait, phase, ophase = state.get('waiting'), ostate.get('waiting'), sval(state, 'phase'), sval(ostate, 'phase')
        if isinstance(wait, dict) and (phase != ophase or not isinstance(owait, dict)
                                       or wait.get('resume') != owait.get('resume')):
            motive('state.waiting.resume', wait.get('resume'), 'give transition --resume the step that resumes the wave')
        launching = phase == 'launched' and ophase != 'launched'
        flag = state.get('launch_ready') is True and ostate.get('launch_ready') is not True
        closing = phase in {'completed', 'completed_partial'} and ophase != phase
        if flag or (launching and ophase == 'ready'):
            consumed = state.get('consumed') if isinstance(state.get('consumed'), dict) else {}
            socles = {s['id']: s for s in _items(new.get('socles')) if text(s.get('id'))}
            batched = [i for batch in new.get('batches') or [] if isinstance(batch, list) for i in batch if text(i)]
            for sid in batched:
                socle, mandate = socles.get(sid, {}), socles.get(sid, {}).get('prompt_artifact')
                if socle.get('readiness') == 'blocked' and not (text(mandate) and mandate in consumed):
                    errors.append(f'{sid}: lot listed in batches (readiness blocked) without a consumed mandate: '
                                  'launch_ready and launched require the mandate of every lot of batches in '
                                  f'state.consumed; consume its prompt_artifact or remove {sid} from batches')
        if flag or launching or closing:
            if closing and directory is not None:
                errors.extend(candidate_errors(new, directory))
            drifts = drifted_artifacts(new, directory, closing)
            if closing:  # what the state before declared consumed, at its paths, whatever this write removes
                drifts += [d for d in drifted_artifacts(old, directory) if d not in drifts]
            for drift in drifts:
                errors.append(f'{drift["artifact"]}: file {drift["path"]} no longer matches its consumed sha256 '
                              f'{drift["consumed_sha256"]} (file {drift["file_sha256"]}): launch_ready, launched and '
                              'completion are refused until its bytes are restored or state.consumed records the new '
                              'version, reviewed on those bytes')
    elif kind_of(new) == 'program':
        before = {o['id']: o for o in _items(old.get('outcomes')) if text(o.get('id'))}
        decisions = _items(new.get('decisions_pending'))
        for o in _items(new.get('outcomes')):
            oid, st = o.get('id'), sval(o, 'status')
            if not text(oid):
                continue
            prior = before.get(oid, {})
            if st == 'admitted' and sval(prior, 'status') != 'admitted':
                holds = [str(d.get('id')) for d in decisions if string_list(d.get('suspends')) and oid in d['suspends']]
                if holds:
                    errors.append(f'{oid}: admitted while suspended by pending decision {", ".join(holds)}: settle the '
                                  'decision (decisions_pending) and set waiting_on to null first, then admit it')
                elif o.get('waiting_on') is not None:
                    errors.append(f'{oid}: admitted while waiting_on is '
                                  f'{json.dumps(o.get("waiting_on"), ensure_ascii=False)}: set waiting_on to null '
                                  'first, then admit it')
            closure, pclosure = o.get('closure'), prior.get('closure')
            if isinstance(closure, dict) and (not isinstance(pclosure, dict)
                                              or closure.get('source') != pclosure.get('source')):
                motive(f'outcomes.{oid}.closure.source', closure.get('source'), 'name the source of this closure')
            ref, nref = prior.get('state_ref'), o.get('state_ref')
            if text(ref) and not (text(nref) and (_same_ref(ref, nref) or _migration_of(directory, nref, ref))):
                wphase = _wave_phase(directory, ref)
                if wphase in {'completed', 'completed_partial'} and st in {'accepted', 'accepted_partial'}:
                    errors.append(f'{oid}: keep the completed wave state_ref for acceptance')
                if wphase is not None and wphase not in TERMINAL_PHASES:
                    errors.append(f'{oid}: state_ref {ref} ' + (f'replaced by {nref}' if text(nref) else 'cleared')
                                  + f' while that wave is {wphase}: keep it until the wave is terminal; abandoned or '
                                  'failed may keep it, the closure follows the wave')
        for index, _, value in _changed_fields(_items(old.get('decisions_pending')), decisions, ('id',),
                                               ('recommendation',)):
            motive(f'decisions_pending[{index}].recommendation', value,
                   f'decision {json.dumps(decisions[index].get("id"), ensure_ascii=False)} is added or changed: give '
                   'what the pilot advises and why')
    return errors


REPARSE_POINT = 0x400


def _is_link(st):
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, 'st_file_attributes', 0) & REPARSE_POINT)


def check_ancestors(path):
    """Refuse symbolic links and reparse points (junctions) on the existing ancestors of path."""
    for node in Path(path).parents:
        try:
            st = os.lstat(node)
        except FileNotFoundError:
            continue
        if _is_link(st):
            raise StateError(f'link or reparse point refused in ancestors: {node}')


def check_state_file(path):
    """The state file itself must be a regular file reached without link or reparse point."""
    st = os.lstat(path)
    if _is_link(st) or not stat.S_ISREG(st.st_mode):
        raise StateError(f'state file must be a regular file, not a link or reparse point: {path}')


def replace_file(source, target, attempts=10):
    """os.replace, retried briefly: under Windows a mere reader of target makes it fail with PermissionError."""
    for attempt in range(attempts):
        try:
            return os.replace(source, target)
        except PermissionError:
            if attempt == attempts - 1:
                raise
            time.sleep(0.05 * (attempt + 1))


def write_new_file(name, data):
    """Write data into a file created exclusively at name; False if an entry already exists there."""
    try:
        fd = os.open(name, os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, 'O_BINARY', 0))
    except FileExistsError:
        return False
    try:
        view = memoryview(data)
        while view:
            view = view[os.write(fd, view):]
        os.fsync(fd)
    finally:
        os.close(fd)
    return True


def write_exclusive_temp(directory, base, data):
    """Create a new temporary file that never reuses a pre-existing entry; return its path."""
    for _ in range(8):
        name = Path(directory) / f'.{base}.{os.getpid()}.{secrets.token_hex(8)}.tmp'
        if write_new_file(name, data):
            return name
    raise StateError(f'could not create an exclusive temporary file in {directory}')


def checked_path(path):
    """Check the path as given (links and junctions are not followed first), then return it resolved."""
    given = Path(path).absolute()
    check_ancestors(given)
    check_state_file(given)
    return given.resolve()


class Lock:
    def __init__(self, path):
        self.path = Path(str(path) + '.lock')
        self.fd = None

    def __enter__(self):
        try:
            self.fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            raise StateError(f'lock present: {self.path}. Another writer may be active; '
                             'verify no write is in progress before removing it')
        os.write(self.fd, json.dumps({'pid': os.getpid(), 'at': now()}).encode())
        return self

    def __exit__(self, *exc):
        os.close(self.fd)
        os.unlink(self.path)


def wave_identity(path, jpath):
    """Stable identity of a state file relative to its journal directory."""
    path, base = Path(path).resolve(), Path(jpath).resolve().parent
    try:
        return path.relative_to(base).as_posix()
    except ValueError:
        return str(path)


def journal_path(path, doc):
    path = Path(path).resolve()
    if kind_of(doc) == 'wave2' and relative_ref(doc.get('program_ref')):
        return (path.parent / doc['program_ref']).resolve().parent / 'journal.jsonl'
    return path.parent / 'journal.jsonl'


def append_journal(jpath, entry):
    """Append one line to a journal that is a regular, singly-linked file (created exclusively if absent)."""
    jpath = Path(jpath)
    problem = entry_problem(entry)
    if problem:
        raise StateError(f'journal entry refused before writing: it {problem}')
    check_ancestors(jpath)
    line = (json.dumps(entry, ensure_ascii=False, sort_keys=True, allow_nan=False) + '\n').encode('utf-8')
    flags = os.O_WRONLY | os.O_APPEND | getattr(os, 'O_BINARY', 0)
    try:
        if _is_link(os.lstat(jpath)):
            raise StateError(f'journal must not be a link or reparse point: {jpath}')
        fd = os.open(jpath, flags)
    except FileNotFoundError:
        fd = os.open(jpath, flags | os.O_CREAT | os.O_EXCL)
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
            raise StateError(f'journal refused: regular file with a single link required ({jpath}, links={st.st_nlink})')
        if st.st_size and unterminated_journal(jpath):
            line = b'\n' + line
        view = memoryview(line)
        while view:
            view = view[os.write(fd, view):]
        os.fsync(fd)
    finally:
        os.close(fd)


JOURNAL_TEXT_FIELDS = ('kind', 'commits', 'resolves', 'applies_event', 'attaches_event', 'pending_applies_event',
                       'wave', 'file', 'op_kind', 'outcome', 'classification', 'tmp')


def entry_problem(entry):
    """Why a journal entry is unusable, or None; the same rule for writing and reading."""
    if not isinstance(entry, dict):
        return f'is a JSON {got(entry)}, not an entry object'
    if not text(entry.get('id')):
        return f'has no text id (got {got(entry.get("id"), "id" in entry)})'
    bad = [k for k in JOURNAL_TEXT_FIELDS if entry.get(k) is not None and not isinstance(entry[k], str)]
    if entry.get('journals') is not None and not (isinstance(entry['journals'], list)
                                                   and all(isinstance(x, str) for x in entry['journals'])):
        bad.append('journals')
    return 'has malformed fields: ' + ', '.join(f'{k} ({got(entry[k])})' for k in bad) if bad else None


def journal_line_error(jpath, number, why):
    return StateError(f'journal {jpath} line {number} {why} (interrupted write?); move the damaged line aside with its '
                      'evidence before any other action')


def read_journal(jpath):
    if not Path(jpath).is_file():
        return []
    entries = []
    for number, raw in enumerate(Path(jpath).read_bytes().split(b'\n'), 1):
        try:
            line = raw.decode('utf-8')
        except UnicodeDecodeError:
            raise journal_line_error(jpath, number, 'is not valid UTF-8')
        if not line.strip():
            continue
        try:
            entry = strict_json(line)
        except ValueError:
            raise journal_line_error(jpath, number, 'is not valid JSON')
        problem = entry_problem(entry)
        if problem:
            raise journal_line_error(jpath, number, problem)
        entries.append(entry)
    return entries


def unterminated_journal(jpath):
    """True when the journal ends with a complete entry but no line feed; the next append terminates it first."""
    try:
        with open(jpath, 'rb') as stream:
            stream.seek(0, os.SEEK_END)
            if stream.tell() == 0:
                return False
            stream.seek(-1, os.SEEK_END)
            return stream.read(1) != b'\n'
    except FileNotFoundError:
        return False


def _carry_events_on_attach(old_j, new_j, entries, idents, actor, file_name):
    """First attachment of a wave to its program. Only events explicitly belonging to this wave (received with its
    identity, or legacy receipts attached to it by event --attach-legacy) are carried, as applied, into the program
    journal. A legacy receipt without identity that may concern this file blocks until it is attached with evidence;
    receipts known to belong to another file are left to that file. A settled local event whose id already belongs to
    another wave of the program is not carried (the program keeps one owner per id); it is returned, to be named."""
    statuses = _event_status(entries[old_j])
    legacy = sorted(k for k, v in statuses.items()
                    if v['wave'] is None and v['received'].get('file') in (None, file_name))
    if legacy:
        raise StateError('attach refused: legacy events without wave identity may concern this file; attach each one '
                         'to its wave with event --attach-legacy --evidence first: ' + ', '.join(legacy))
    own = {k: v for k, v in statuses.items() if v['wave'] == idents[old_j]}
    shared = _event_status(entries[new_j])
    elsewhere = {k: shared[k]['wave'] for k in own if k in shared and shared[k]['wave'] != idents[new_j]}
    unsettled = sorted(k for k, v in own.items() if not v['applied'] or v.get('uncertain'))
    if unsettled:
        raise StateError('attach refused: local events not yet applied or disposed: ' + ', '.join(
            f'{k} (its id already belongs to {elsewhere[k]} in the program journal: apply it on this wave first, '
            'with ack or write --applies-event, then attach; it will not be carried)' if k in elsewhere else k
            for k in unsettled))
    for event_id, status in sorted(own.items()):
        if event_id in shared:
            continue
        append_journal(new_j, {'id': event_id, 'at': now(), 'kind': 'event:carried', 'wave': idents[new_j],
                               'classification': 'carried', 'actor': actor, 'carried_from': str(old_j),
                               'original_wave': status['wave'], 'original_kind': status['received'].get('kind')})
    return [{'id': k, 'belongs_to': w} for k, w in sorted(elsewhere.items())]


def local_journal(path):
    return Path(path).resolve().parent / 'journal.jsonl'


def participating_journals(path, doc):
    """Journals that may hold an operation on this state file: its current journal, its local journal, and every
    journal listed by a prepare of this file found there that exists in the file's folder or one of its ancestors.
    A path listed by an older version is absolute: a copied or moved state never follows it out of its own tree."""
    path = Path(path).resolve()
    found = {journal_path(path, doc), local_journal(path)}
    own_tree = {folder / 'journal.jsonl' for folder in path.parents}
    resolved = {}
    for j in list(found):
        ident = None
        for e in read_journal(j):
            if e.get('kind') == 'prepare':
                if ident is None:
                    ident = wave_identity(path, j)
                if e.get('wave') == ident:
                    listed = set()
                    for x in e.get('journals') or []:
                        if x not in resolved:
                            resolved[x] = (path.parent / x).resolve()
                        listed.add(resolved[x])
                    found.update(x for x in listed & own_tree if x.is_file())
    return sorted(found, key=str)


def journal_refs(path, journals):
    """Journals named relative to the state file directory, so that moving the folder keeps them valid."""
    out = []
    for j in journals:
        try:
            out.append(os.path.relpath(j, Path(path).parent).replace(os.sep, '/'))
        except ValueError:  # another drive
            out.append(str(j))
    return out


def open_operations(path, journals):
    """(journal, prepare) pairs still open for this state file in the given journals."""
    return [(j, op) for j in journals for op in _unresolved_ops(read_journal(j), wave_identity(path, j))]


def _unresolved_ops(entries, ident=None):
    """Prepared state replacements with no commit or resolution entry."""
    closed = {e.get('commits') for e in entries} | {e.get('resolves') for e in entries}
    return [e for e in entries if e.get('kind') == 'prepare' and e.get('id') not in closed
            and (ident is None or e.get('wave') == ident)]


def guarded_write(path, actor, expected_revision, mutate, kind='write', detail=None, owner_check=True,
                  owner_change=False, applies_event=None):
    path = checked_path(path)
    with Lock(path):
        old_bytes = path.read_bytes()
        old = strict_json(old_bytes.decode('utf-8-sig'))
        if kind_of(old) not in {'program', 'wave2'}:
            raise StateError('guarded writes need a program or a v2 wave; migrate v1 first')
        if old.get('revision') != expected_revision:
            raise StateError(f'revision conflict: expected {expected_revision}, found {old.get("revision")}; '
                             're-read and reconcile before retrying')
        owner = owner_ref(old) if owner_check else None
        if owner_check and owner is None:
            raise StateError('no owner recorded: claim ownership first')
        if owner_check and owner != actor:
            raise StateError(f'actor {actor} is not the owner ({owner}); hand the need to the owner')
        new = mutate(copy.deepcopy(old))
        new['revision'] = old['revision'] + 1
        reset = launch_context_changes(old, new) if kind_of(old) == 'wave2' else []
        if reset:
            new['state']['launch_ready'] = False
        closures = [] if owner_change and kind_of(new) == 'program' else None
        errors = validate_program(new, path.parent, False, path, closures, old) if kind_of(new) == 'program' \
            else validate_any(new, path.parent, check_paths=False, self_path=path)
        inherited = []
        if owner_change:
            before = validate_any(old, path.parent, check_paths=False, self_path=path)
            inherited = [e for e in errors if e in before]
            errors = [e for e in errors if e not in before]
        if not errors:
            errors = check_evolution(old, new, owner_change=owner_change) + introduced_refusals(old, new, path.parent)
        if errors:
            raise StateError('refused: ' + '; '.join(errors))
        old_j, new_j = journal_path(path, old), journal_path(path, new)
        attaching = old_j != new_j  # only when program_ref is first set
        not_carried = []
        participants = sorted(set(participating_journals(path, old)) | {new_j}, key=str)
        jpaths = [old_j]  # the operation has a single copy, in the journal of the current state
        idents = {j: wave_identity(path, j) for j in participants}
        with contextlib.ExitStack() as stack:
            for j in participants:  # all participating journal locks held before the commit
                stack.enter_context(Lock(j))
            entries = {j: read_journal(j) for j in participants}
            for j in participants:
                pending_ops = _unresolved_ops(entries[j], idents[j])
                if pending_ops:
                    raise StateError(f'unresolved state operation {pending_ops[0]["id"]} on {idents[j]} ({j}): its '
                                     'effect may be committed without journal; run reconcile before any other write')
            if attaching:
                if applies_event is not None:
                    raise StateError('apply events before or after attaching the wave to its program, not in the same write')
                not_carried = _carry_events_on_attach(old_j, new_j, entries, idents, actor, path.name)
            jpath, ident = old_j, idents[old_j]
            if applies_event is not None:
                status = _event_status(entries[jpath]).get(applies_event)
                if status is None:
                    raise StateError(f'event {applies_event} was never received; record it with event first')
                if status['wave'] is None:
                    raise StateError(f'event {applies_event} has no wave identity (journal written by an older tool); '
                                     'attach it first with event --attach-legacy --evidence')
                if status['wave'] != ident:
                    raise StateError(f'event {applies_event} was received for {status["wave"]}, not for {ident}')
                if status['applied']:
                    raise StateError(f'event {applies_event} is already applied')
                seq = status['received'].get('candidate_seq')
                current = old['candidate'].get('seq') if isinstance(old.get('candidate'), dict) else None
                if type(seq) is int and type(current) is int and seq < current:
                    raise StateError(f'event {applies_event} was received for candidate_seq {seq}, older than the current '
                                     f'candidate {current}: it is stale and applies to nothing; record it as stale with '
                                     f'event --id {applies_event}')
            new_bytes = (json.dumps(new, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode('utf-8')
            op_id = f'op:{ident}:{new["revision"]}:{secrets.token_hex(4)}'
            tmp = write_exclusive_temp(path.parent, path.name, new_bytes)
            recorded = []
            for j in jpaths:  # the journal of the current state first: it is the one later writes consult
                try:
                    append_journal(j, {'id': op_id, 'at': now(), 'kind': 'prepare', 'op_kind': kind, 'file': path.name,
                                       'wave': idents[j], 'actor': actor, 'previous_owner': previous_owner(old),
                                       'from_revision': old['revision'], 'revision': new['revision'],
                                       'old_sha256': hashlib.sha256(old_bytes).hexdigest(),
                                       'new_sha256': hashlib.sha256(new_bytes).hexdigest(), 'tmp': tmp.name,
                                       'pending_applies_event': applies_event, 'journals': journal_refs(path, jpaths)})
                    recorded.append(j)
                except (OSError, StateError) as exc:
                    if not recorded:
                        os.unlink(tmp)
                        raise
                    raise OpenOperation(f'operation {op_id} prepared in {recorded[0]} only ({exc}); state not replaced: '
                                        'run reconcile before any other write')
            try:
                replace_file(tmp, path)
            except OSError as exc:
                raise OpenOperation(f'operation {op_id} prepared but the state replacement failed ({exc}): '
                                    'run reconcile before any other write')
            for j in jpaths:
                try:
                    append_journal(j, {'id': f'write:{idents[j]}:{new["revision"]}', 'at': now(), 'kind': kind,
                                       'file': path.name, 'wave': idents[j], 'actor': actor, 'revision': new['revision'],
                                       'detail': detail, 'applies_event': applies_event if j == jpath else None,
                                       'commits': op_id})
                except (OSError, StateError) as exc:
                    raise OpenOperation(f'state committed at revision {new["revision"]} but its journal commit failed in '
                                        f'{j}: {exc}; operation {op_id} stays unresolved: run reconcile before any other '
                                        'action')
        result = {'written': str(path), 'revision': new['revision']}
        if not_carried:
            result['events_not_carried'] = not_carried
        if inherited:
            result['consistency_errors'] = inherited
        if closures:
            result['closure_pending'] = closure_reports(closures, path, new)
        if reset:
            result['launch_ready_reset'] = {'changed': reset, 'effect': 'launch_ready set to false by this write; '
                                            'the owner sets it to true again once the launch conditions hold'}
        return result


# ---------------------------------------------------------------- commands

def closure_reports(closures, program_path, doc):
    """Waves closed before the index recorded their outcomes: one report per wave, with the write that closes it."""
    grouped = {}
    for oid, ref, phase, target in closures:
        grouped.setdefault(target, (ref, phase, []))[2].append(oid)
    reports = []
    for ref, phase, ids in grouped.values():
        closed = 'accepted or accepted_partial' if phase in {'completed', 'completed_partial'} else 'abandoned or failed'
        reports.append({'wave': ref, 'phase': phase, 'outcomes': ids, 'write': (
            f'write {program_path.name} --actor <index owner> --expect-revision {doc.get("revision")} --ops '
            '[{"op":"update","path":"outcomes","match":{"id":"<id>"},"value":{"status":"<status>", ...}}, ...] '
            f'with one update per outcome; status {closed}, or pending with '
            'state_ref null to keep it for a later wave; accepted_partial, abandoned and failed carry '
            'closure {source, remaining}')})
    return reports


def cmd_check(args):
    path = Path(args.file).resolve()
    doc = load(path)
    closures = [] if kind_of(doc) == 'program' else None
    errors = validate_program(doc, path.parent, args.check_paths, path, closures) if closures is not None \
        else validate_any(doc, path.parent, args.check_paths, self_path=path)
    result = {'valid': not errors, 'kind': kind_of(doc), 'errors': errors, 'limits': LIMITS}
    if closures:
        result['closure_pending'] = closure_reports(closures, path, doc)
    drifted = index_drifts(doc, path.parent) if kind_of(doc) == 'program' else drifted_artifacts(doc, path.parent)
    if drifted:
        result['drifted_artifacts'] = drifted
    if kind_of(doc) in CLOSED_KEYS:
        result['unknown_keys'] = unknown_keys(doc)
        warnings = _size_warnings(doc, _referenced_waves(doc, path.parent) if closures is not None else None)
        if warnings:
            result['size_warnings'] = warnings
    return result, bool(errors)


def cmd_ready(args):
    path = Path(args.program).resolve()
    doc = load(path)
    if kind_of(doc) != 'program':
        raise StateError('ready needs a program.json')
    closures = []
    errors = validate_program(doc, path.parent, self_path=path, closures=closures)
    result = dict(ready_view(doc), decisions_pending=_items(doc.get('decisions_pending')), consistency_errors=errors)
    if closures:
        result['closure_pending'] = closure_reports(closures, path, doc)
    return result, bool(errors)


def _event_status(entries):
    """Map event id -> {'received', 'applied', 'wave'}; 'wave' may come from a sourced legacy attachment."""
    status = {}
    for e in entries:
        kind = str(e.get('kind', ''))
        if kind.startswith('event:'):
            status.setdefault(e['id'], {'received': e, 'applied': e.get('classification') in {'stale', 'late', 'carried'},
                                        'wave': e.get('wave')})
        if kind == 'attach' and e.get('attaches_event') in status and status[e['attaches_event']]['wave'] is None:
            status[e['attaches_event']]['wave'] = e.get('wave')
        if e.get('applies_event') in status:
            status[e['applies_event']]['applied'] = True
    for op in _unresolved_ops(entries):
        event = op.get('pending_applies_event')
        if event in status and not status[event]['applied']:
            status[event]['uncertain'] = op['id']
    return status


def cmd_resume(args):
    program_path = Path(args.program).resolve()
    doc = load(program_path)
    if kind_of(doc) != 'program':
        ref = doc.get('program_ref') if kind_of(doc) == 'wave2' else None
        index = (f'its index: resume "{(program_path.parent / ref).resolve()}"' if relative_ref(ref) else
                 'the index whose outcome references it (state_ref), this wave being detached (program_ref null): '
                 'resume "<path of that program.json>"' if kind_of(doc) in {'wave1', 'wave2'} else
                 'a program.json: resume "<path of the program.json>"')
        raise StateError(f'resume needs a program.json, not a {kind_of(doc)} document: resume takes the program index '
                         f'and reports each of its waves; for {program_path.name}, run it on {index}')
    closures = []
    errors = validate_program(doc, program_path.parent, self_path=program_path, closures=closures)
    jpath = program_path.parent / 'journal.jsonl'
    successor = 'a successor first takes the file with claim --takeover --evidence'
    actions, waves, ops, known = [], [], [], {}
    shared, loaded = {}, {}
    for o in _items(doc.get('outcomes')):
        ref = o.get('state_ref')
        if text(ref) and local_path(ref) and (program_path.parent / ref).resolve().is_file():
            target = (program_path.parent / ref).resolve()
            shared.setdefault(target, {'ref': ref, 'outcomes': [], 'file': target})['outcomes'].append(o)
    for target, group in shared.items():
        wave = group['wave'] = load(target)
        ref, ids = group['ref'], [o.get('id') for o in group['outcomes']]
        loaded[ref] = wave  # read once here, measured by the size warnings below
        state = wave.get('state') if isinstance(wave.get('state'), dict) else {}
        phase = group['phase'] = sval(state, 'phase')
        group['ident'] = wave_identity(target, jpath)
        pending = [i for i in _items(wave.get('intents')) if sval(i, 'status') == 'pending']
        live = [a for a in _items(wave.get('actors')) if sval(a, 'status') in LIVE_ACTOR]
        closed = phase in TERMINAL_PHASES
        waves.append({'outcomes': ids, 'wave': ref, 'schema_version': wave.get('schema_version'), 'phase': phase,
                      'revision': wave.get('revision'), 'owner': state.get('owner'), 'candidate': wave.get('candidate'),
                      'waiting': state.get('waiting'), 'next_action': None if closed else state.get('next_action'),
                      **({'next_action_at_closure': state.get('next_action')} if closed else {}),
                      'pending_intents': pending, 'live_actors': live,
                      'legacy_runtime_refs': state.get('legacy_runtime_refs') or state.get('runtime_refs')
                      if kind_of(wave) == 'wave1' else state.get('legacy_runtime_refs')})
        label = f'{ref} (outcomes {", ".join(map(str, ids))})'
        actors = _items(wave.get('actors'))
        if phase == 'launched' and actors and not live:
            actions.append(f'{label}: signal: wave launched but none of its {len(actors)} actors is alive any more '
                           f'({", ".join(sorted({str(a.get("status")) for a in actors}))}): integrate, close or '
                           'relaunch it; nothing is refused')
        if kind_of(wave) == 'wave2':
            group['journal'] = journal_path(target, wave)
            known[(group['journal'], wave_identity(target, group['journal']))] = group
            ops += open_operations(target, participating_journals(target, wave))
        else:
            known[(jpath, group['ident'])] = group
        for intent in pending:
            actions.append(f'{label}: reconcile intent {intent["correlation"]} ({intent["op"]} {intent["target"]}) '
                           'by reading the real runtime/file state before any retry')
        for drift in drifted_artifacts(wave, target.parent):
            actions.append(f'{label}: consumed artifact {drift["artifact"]} ({drift["path"]}) no longer matches its '
                           'sha256: restore its bytes or record the new version in state.consumed before launch_ready, '
                           'launch or closure')
        for actor in live:
            actions.append(f'{label}: actor {actor["correlation"]} ref {actor.get("ref")} status {actor["status"]}: '
                           'confirm from a delivered signal or a targeted read; do not relaunch while it may be alive')
        if kind_of(wave) == 'wave1' and phase not in {'completed', 'completed_partial'}:
            actions.append(f'{label}: v1 registry (runtime_refs {state.get("runtime_refs")}); reconcile them, '
                           'migrate to a new file at a stable wave boundary')
    closure_pending = closure_reports(closures, program_path, doc)
    for report in closure_pending:
        actions.append(f'closure to record: wave {report["wave"]} is {report["phase"]} but the index still holds '
                       f'outcomes {", ".join(report["outcomes"])} as admitted: {report["write"]}; '
                       f'{successor} if its owner stopped')
    journal = read_journal(jpath)
    ops += open_operations(program_path, participating_journals(program_path, doc))
    ops += [(jpath, op) for op in _unresolved_ops(journal)]
    uncertain = {}
    for j, op in ops:
        uncertain.setdefault((op['id'], str(Path(j).resolve())),
                             dict(op, journal=str(j), state_file=str(Path(j).parent / str(op.get('wave')))))
    uncertain = list(uncertain.values())
    for op in uncertain:
        actions.insert(0, f'uncertain state operation {op["id"]} (revision {op.get("revision")}, event '
                          f'{op.get("pending_applies_event")}): run reconcile {op["state_file"]} --actor <you> '
                          f'--op {op["id"]} --evidence "..." before any other write of that file; its bytes decide the '
                          f'outcome for any actor, then {successor} if its owner stopped')
    unapplied = []
    for j in [jpath] + sorted({g['journal'] for g in shared.values() if 'journal' in g} - {jpath}, key=str):
        for status in _event_status(journal if j == jpath else read_journal(j)).values():
            group = known.get((j, status['wave']))
            if status['applied'] or status.get('uncertain') or (j != jpath and not group and status['wave']):
                continue
            event = dict(status['received'], wave=group['ident'] if group else status['wave'])
            unapplied.append(event)
            name = f'event {event["id"]} ({event.get("kind")})'
            cand = group['wave'].get('candidate') if group else None
            seq, current = event.get('candidate_seq'), cand.get('seq') if isinstance(cand, dict) else None
            if event['wave'] is None:
                actions.append(f'{name} was received by an older tool without wave identity and never applied: '
                               'establish its wave, attach it (event --attach-legacy), then process it')
            elif group and group['phase'] in TERMINAL_PHASES:
                actions.append(f'{name} received for {event["wave"]}, now {group["phase"]}, was never applied: dispose '
                               f'{group["file"]} --actor <owner> --id {event["id"]} --disposition '
                               f'late|handled_elsewhere|not_applicable --evidence "..." (the wave stays closed); '
                               f'{successor}')
            elif type(seq) is int and type(current) is int and seq < current:
                actions.append(f'{name} was received for candidate_seq {seq}, older than the current candidate '
                               f'{current}: record it as stale with event {group["file"]} --actor <owner> --id '
                               f'{event["id"]} --kind {str(event.get("kind"))[len("event:"):]}')
            else:
                actions.append(f'{name} for {event["wave"]} was received but never applied: process it on that wave now')
    view = ready_view(doc)
    if view['ready']:
        actions.append('ready outcomes (engage those not tied to a pending intent or unknown actor while '
                       'reconciling the others): ' + ', '.join(view['ready']))
    for dec in _items(doc.get('decisions_pending')):
        advice = f'; recommendation: {dec["recommendation"]}' if text(dec.get('recommendation')) else ''
        actions.append(f'decision {dec.get("id")} pending: {dec.get("question")} (suspends {dec.get("suspends")})'
                       + advice)
    if errors:
        actions.insert(0, 'consistency errors must be reconciled before using this summary to launch anything')
    actions = list(dict.fromkeys(actions))  # same text once, first position kept
    warnings = _size_warnings(doc, loaded)
    return {'owner': doc.get('owner'), 'status': sval(doc, 'status'), 'revision': doc.get('revision'),
            'last_milestone': doc.get('last_milestone'), 'ready': view, 'waves': waves,
            'unapplied_events': unapplied, 'uncertain_operations': uncertain, 'journal_entries': len(journal),
            'closure_pending': closure_pending, 'consistency_errors': errors, 'actions': actions,
            **({'size_warnings': warnings} if warnings else {}), 'limits': LIMITS}, \
        bool(errors or uncertain)


def migrate_v1(doc, source_path):
    errors = v1.validate(doc, Path(source_path).resolve().parent, check_paths=False)
    if errors:
        raise StateError('v1 source invalid; fix or record before migration: ' + '; '.join(errors))
    phase = sval(doc['state'], 'phase')
    if phase in {'completed', 'completed_partial'}:
        raise StateError(f'v1 wave is {phase}: keep it read-only as a historical v1 registry and reference it '
                         'from the program; no candidate or review is fabricated by migration')
    new = copy.deepcopy(doc)
    new.update(schema_version=2, revision=0, program_ref=None, candidate=None, envelope=None, intents=[])
    refs = doc['state'].get('runtime_refs') or []
    new['actors'] = [{'role': 'legacy', 'model': None, 'ref': ref if text(ref) else None,
                      'correlation': f'legacy/{index}', 'status': 'unknown', 'target': None}
                     for index, ref in enumerate(refs)]
    state = new['state']
    state['legacy_runtime_refs'] = doc['state'].get('runtime_refs')
    state['runtime_refs'] = None
    state['waiting'] = None
    if phase in WAITLIKE:
        kind = {'waiting_quota': 'quota', 'waiting_children': 'children', 'blocked': 'dependency'}.get(phase, 'runtime')
        state['waiting'] = {'kind': kind, 'detail': 'migrated from v1; verify', 'trigger': 'unknown after migration',
                            'resume': state.get('next_action') or 'reconcile before resuming', 'from': None}
    new['migrated_from'] = {'schema_version': 1, 'sha256': sha256_file(source_path), 'path': str(source_path)}
    return new


def cmd_migrate(args):
    source, dest = Path(args.source), Path(args.dest)
    if dest.exists():
        raise StateError(f'destination exists; migrations never overwrite: {dest}')
    doc = load(source)
    if kind_of(doc) != 'wave1':
        raise StateError('only wave schema_version 1 -> 2 is defined')
    new = migrate_v1(doc, source)
    errors = validate_wave2(new, dest.resolve().parent)
    if errors:
        raise StateError('migrated document invalid: ' + '; '.join(errors))
    with open(dest, 'x', encoding='utf-8', newline='\n') as stream:
        stream.write(json.dumps(new, ensure_ascii=False, indent=2, allow_nan=False) + '\n')
    return {'migrated': str(dest), 'from_sha256': new['migrated_from']['sha256'],
            'unknown_actors': [a['correlation'] for a in new['actors']]}, False


# ---------------------------------------------------------------- init

INIT_REASON = 'initialized by rc_state.py init'
OUTCOME_DEFAULTS = {'depends_on': [], 'status': 'pending', 'state_ref': None, 'waiting_on': None, 'resources': []}
SOCLE_DEFAULTS = {'depends_on': [], 'resources': [], 'source_refs': []}
REVIEW_DEFAULTS = {'disposition': None, 'reference': None}
ITEM_DEFAULTS = {('program', 'outcomes'): OUTCOME_DEFAULTS, ('wave2', 'socles'): SOCLE_DEFAULTS,
                 ('wave2', 'reviews'): REVIEW_DEFAULTS}


def with_item_defaults(item, defaults):
    """List item completed with the defaults init applies to its missing fields."""
    if not (defaults and isinstance(item, dict)):
        return item
    return {**item, **{k: copy.deepcopy(v) for k, v in defaults.items() if k not in item}}


INIT_TEMPLATES = {
    'program': {
        'mandate': {'ref': 'required: nonempty text', 'sha256': 'optional: 64 hex characters',
                    'scope': 'required: list of strings', 'exclusions': 'required: list of strings (may be empty)',
                    'end_criteria': 'required: nonempty text'},
        'outcomes': [{'id': 'required: nonempty text, unique', 'outcome': 'required: nonempty text',
                      'next_action': 'required: nonempty text',
                      'depends_on': 'default []: list of outcome ids',
                      'status': 'default "pending": one of ' + ', '.join(sorted(OUTCOME_STATUSES)),
                      'state_ref': 'default null: null or local relative path of a wave.json (required when admitted; '
                                   'accepted or accepted_partial needs it, or a closure for an acceptance outside '
                                   'any wave)',
                      'waiting_on': 'default null: null or {kind: one of ' + ', '.join(sorted(WAIT_KINDS)) +
                                    ', detail: text, trigger: text}',
                      'resources': 'default []: list of strings',
                      'closure': 'when accepted_partial, abandoned or failed, or accepted without state_ref: '
                                 '{source: text, remaining: text}'}],
        'skills_consumed': 'default []: list of {name: text, sha256: 64 hex of its SKILL.md, tree_sha256: optional 64 hex from fingerprint}',
        'status': 'default "active": one of ' + ', '.join(sorted(PROGRAM_STATUSES)),
        'status_reason': f'default "{INIT_REASON}": nonempty text',
        'decisions_pending': 'default []: list of {id, question, option, effects, recommendation: text (what the pilot '
                             'advises and why, required on a new entry), suspends: list of outcome ids, '
                             'empty for a decision that suspends nothing and does not prevent completion}',
        'last_milestone': 'default null: null or {at, summary, ref: text}'},
    'wave': {
        'mode': 'default "prepare": one of prepare, prepare-and-launch',
        'project': {k: 'default null: text or null' for k in ('root', 'baseline', 'observed_at')},
        'authorization': {'launch': 'default false: bool (true needs prepare-and-launch and a source)',
                          'source': 'default null: text or null', 'scope': 'default null: list of strings or null',
                          'exclusions': 'required: list of strings (may be empty)'},
        'socles': [{'id': 'required: nonempty text, unique', 'outcome': 'required: nonempty text',
                    'readiness': 'required: one of blocked, partial, ready',
                    'depends_on': 'default []: list of socle ids', 'resources': 'default []: list',
                    'source_refs': 'default []: list', 'prompt_artifact': 'required before launch_ready=true: key of artifacts naming the champion mandate',
                    'ready_scope': 'text, required when partial', 'blocked_scope': 'text, required when partial',
                    'consumption_dependencies': 'optional: list of {producer, artifact, consumer_scope, continue_scope}'}],
        'batches': 'default []: list of lists of socle ids',
        'artifacts': 'default {}: object name -> local relative path',
        'reviews': 'default []: list of {artifact: key of artifacts, sha256: 64 hex, status: one of ' +
                   ', '.join(sorted(v1.REVIEW_STATUSES)) + ', disposition: default null: text or null, reference: '
                   'default null: text or null (both text when status is done or not_required), '
                   'candidate_seq: null (documentary review) or the seq of a frozen candidate, 1 to the current seq, '
                   'batch: optional, the lot of that candidate under envelope.rounds_per_batch}',
        'decisions': 'default []: list of strings',
        'envelope': 'default null: null or {reason: text, ...}; optional max_candidate_rounds: integer >= 1, immutable '
                    'once set, bounds the candidates that hold a done review; optional rounds_per_batch: true '
                    'counts them per socle named in batch, a round without batch counting for all; optional overrides: list of '
                    '{authority, reason, new_limit}, append-only, each with its exact line in decisions: '
                    'envelope-override:{"limit":<new_limit>,"authority":"...","reason":"..."}',
        'state': {'next_action': 'required: nonempty text', 'blockers': 'default []: list of strings',
                  'consumed': 'default {}: object artifact -> {version: text, sha256: 64 hex}'}},
}
INIT_SET = {
    'program': {'schema': PROGRAM_SCHEMA, 'revision': 0, 'owner': '{role: --role, ref: --actor}'},
    'wave': {'schema_version': 2, 'revision': 0, 'program_ref': None,
             'candidate': 'null; frozen later with write: {seq: int >= 1, increasing; ref: text, exact reference of the '
                          'frozen candidate (commit SHA, branch@SHA or manifest name); artifact: key of artifacts naming '
                          'its manifest; sha256: 64 hex of that artifact; batch: optional, the only socle it covers under envelope.rounds_per_batch}',
             'actors': [], 'intents': [],
             'state.phase': 'planning', 'state.owner': '{role: --role, ref: --actor}', 'state.launch_ready': False,
             'state.waiting': None, 'state.runtime_refs': None},
}


def init_template(kind):
    return {'kind': kind, 'command': f'init FILE --kind {kind} --actor REF --role ROLE --spec SPEC.json',
            'spec': INIT_TEMPLATES[kind], 'set_by_init': INIT_SET[kind],
            'note': 'SPEC is a partial document: give the required fields, omit defaults you accept. A field set by '
                    'init may appear in SPEC only with the value init sets. Unknown value: null, never a plausible '
                    'identifier. Later changes go through claim, write, transition, intent.'}


def _differs(a, b):
    return type(a) is not type(b) or a != b


def _need(missing, obj, prefix, keys):
    obj = {} if obj is None else obj
    if isinstance(obj, dict):
        missing.extend(f'{prefix}.{k}' for k in keys if k not in obj)


def build_initial(kind, spec, actor, role):
    """Complete a partial spec with structural fields; refuse missing business fields by name."""
    if not isinstance(spec, dict):
        raise StateError(f'spec must be a JSON object, got {got(spec)}')
    owner = {'role': role, 'ref': actor}
    if kind == 'program':
        managed = {'schema': PROGRAM_SCHEMA, 'revision': 0, 'owner': owner}
        defaults = {'skills_consumed': [], 'status': 'active', 'status_reason': INIT_REASON,
                    'decisions_pending': [], 'last_milestone': None}
        nested = {}
    else:
        managed = {'schema_version': 2, 'revision': 0, 'program_ref': None, 'candidate': None, 'actors': [], 'intents': []}
        defaults = {'mode': 'prepare', 'socles': [], 'batches': [], 'artifacts': {}, 'reviews': [], 'decisions': [],
                    'envelope': None}
        nested = {'project': ({'root': None, 'baseline': None, 'observed_at': None}, {}),
                  'authorization': ({'launch': False, 'source': None, 'scope': None}, {}),
                  'state': ({'blockers': [], 'consumed': {}},
                            {'phase': 'planning', 'owner': owner, 'launch_ready': False, 'waiting': None,
                             'runtime_refs': None})}
    fixed = [k for k, v in managed.items() if k in spec and _differs(spec[k], v)]
    fixed += ['migrated_from'] if 'migrated_from' in spec else []
    for key, (_, values) in nested.items():
        part = spec.get(key)
        if isinstance(part, dict):
            fixed += [f'{key}.{k}' for k, v in values.items() if k in part and _differs(part[k], v)]
    if fixed:
        raise StateError('init sets these fields itself; remove them from the spec: ' + ', '.join(fixed) +
                         f' (see init --template {kind})')
    missing = []
    need = functools.partial(_need, missing)
    if kind == 'program':
        need(spec.get('mandate'), 'mandate', ('ref', 'scope', 'exclusions', 'end_criteria'))
        if 'outcomes' not in spec:
            missing.append('outcomes')
        for index, outcome in enumerate(spec.get('outcomes') if isinstance(spec.get('outcomes'), list) else []):
            need(outcome, f'outcomes[{index}]', ('id', 'outcome', 'next_action'))
    else:
        need(spec.get('authorization'), 'authorization', ('exclusions',))
        need(spec.get('state'), 'state', ('next_action',))
        for index, socle in enumerate(spec.get('socles') if isinstance(spec.get('socles'), list) else []):
            need(socle, f'socles[{index}]', ('id', 'outcome', 'readiness'))
    if missing:
        raise StateError('init needs these business fields, absent from the spec (init never invents them): ' +
                         ', '.join(missing) + f' (see init --template {kind})')
    doc = copy.deepcopy(managed)
    doc.update(copy.deepcopy(defaults))
    doc.update({key: copy.deepcopy(base) for key, (base, _) in nested.items()})
    doc.update(copy.deepcopy(spec))
    for key, (base, values) in nested.items():
        if isinstance(doc[key], dict):
            doc[key] = {**copy.deepcopy(base), **doc[key], **copy.deepcopy(values)}
    for item_kind, defaults in ITEM_DEFAULTS.items():
        if item_kind[0] == kind_of(managed) and isinstance(doc.get(item_kind[1]), list):
            doc[item_kind[1]] = [with_item_defaults(item, defaults) for item in doc[item_kind[1]]]
    doc.update(copy.deepcopy(managed))
    return doc


def replaceable_state(path, actor, kind):
    """Old state that init --replace-invalid may replace: readable, invalid, revision 0, no owner but the actor."""
    old_bytes = path.read_bytes()
    try:
        old = strict_json(old_bytes.decode('utf-8-sig'))
    except ValueError as exc:
        raise StateError(f'--replace-invalid refused: {path.name} is not readable JSON ({exc}); its revision and owner '
                         'cannot be checked: move it aside yourself with its evidence, then run init')
    if not isinstance(old, dict):
        raise StateError(f'--replace-invalid refused: {path.name} is not a JSON object; move it aside yourself, then run init')
    old_kind, expected = kind_of(old), ('program' if kind == 'program' else 'wave2')
    if old_kind not in {expected, 'unknown'}:
        raise StateError(f'--replace-invalid refused: {path.name} is a {old_kind} document, not a {kind}')
    errors = validate_any(old, path.parent, check_paths=False, self_path=path)
    if not errors:
        raise StateError(f'--replace-invalid refused: {path.name} is valid; change it with claim, write or transition')
    if type(old.get('revision')) is not int or old['revision'] != 0:
        raise StateError(f'--replace-invalid refused: revision is {old.get("revision")!r}, not 0; only an initial '
                         'state never written by the tool can be replaced')
    state = old.get('state') if isinstance(old.get('state'), dict) else {}
    owners = [value for value in (old.get('owner'), state.get('owner')) if value is not None]
    for value in owners:
        if not (isinstance(value, dict) and value.get('ref') == actor):
            raise StateError(f'--replace-invalid refused: {path.name} has an owner other than {actor} ({value!r}); '
                             'only that owner may replace it')
    return {'bytes': old_bytes, 'errors': errors, 'previous_owner': actor if owners else None}


def preserve_copy(path, data):
    """Byte-identical copy of a replaced state under a new exclusive name <stem>.invalid-<n><suffix>."""
    for number in range(1, 1000):
        name = path.with_name(f'{path.stem}.invalid-{number}{path.suffix}')
        if write_new_file(name, data):
            return name
    raise StateError(f'no free name to preserve {path.name}; nothing replaced')


def create_exclusive(tmp, path):
    """Publish tmp at path only if path does not exist (hard link, or Windows rename which never replaces)."""
    try:
        try:
            os.link(tmp, path)
        except FileExistsError:
            raise
        except OSError:
            if os.name != 'nt':
                raise
            os.rename(tmp, path)
            return
        os.unlink(tmp)
    except FileExistsError:
        os.unlink(tmp)
        raise StateError(f'{path} appeared during init: nothing written')
    except OSError:
        if tmp.exists():
            os.unlink(tmp)
        raise


def check_journal_writable(jpath):
    """Refuse, before any publication, a journal that append_journal would refuse (link, reparse point, hard links)."""
    jpath = Path(jpath)
    check_ancestors(jpath)
    try:
        st = os.lstat(jpath)
    except FileNotFoundError:
        return
    if _is_link(st) or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        raise StateError(f'journal refused before any write: regular file with a single link required '
                         f'({jpath}, links={st.st_nlink})')


def state_history(path, journals):
    """(journal, entry) of the first record about this state file, or None. An init whose prepare was resolved
    not_committed left no state and does not count."""
    local = local_journal(path)
    for j in journals:
        ident = wave_identity(path, j)
        entries = read_journal(j)
        inits = {e.get('id') for e in entries if e.get('kind') == 'prepare' and e.get('op_kind') == 'init'
                 and e.get('wave') == ident}
        void = inits & {e.get('resolves') for e in entries
                        if e.get('kind') == 'resolve' and e.get('outcome') == 'not_committed'}
        for e in entries:
            mine = e.get('wave') == ident or (e.get('wave') is None and j == local and e.get('file') == path.name)
            if mine and e.get('id') not in void and e.get('resolves') not in void:
                return j, e
    return None


def cmd_init(args):
    if args.template:
        return init_template(args.template), False
    doc = build_initial(args.kind, load(args.spec) if args.spec else {}, args.actor, args.role)
    given = Path(args.file).absolute()
    check_ancestors(given)
    if not given.parent.is_dir():
        raise StateError(f'directory not found: {given.parent}')
    path = given.parent.resolve() / given.name
    exists = os.path.lexists(given)
    if exists and not args.replace_invalid:
        raise StateError(f'{path} exists: init never overwrites. An invalid revision-0 state without owner (or owned '
                         'by the actor) can be replaced with --replace-invalid --evidence')
    if args.replace_invalid and not exists:
        raise StateError(f'--replace-invalid: no file to replace at {path}; run init without it')
    if exists:
        check_state_file(given)
    errors = validate_program(doc, path.parent, self_path=path, previous={}) if kind_of(doc) == 'program' \
        else validate_any(doc, path.parent, check_paths=False, self_path=path)
    errors += [f'unknown key {key}' for key in unknown_keys(doc)] + introduced_refusals(None, doc, path.parent)
    if errors:
        raise StateError('refused: initial state invalid: ' + '; '.join(errors))
    new_bytes = (json.dumps(doc, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode('utf-8')
    jpath = journal_path(path, doc)
    with Lock(path):
        old = replaceable_state(path, args.actor, args.kind) if exists else None
        journals = set(participating_journals(path, doc)) | {jpath}
        if old is not None:
            try:
                journals |= set(participating_journals(path, strict_json(old['bytes'].decode('utf-8-sig'))))
            except (StateError, TypeError, AttributeError):
                pass
        journals = sorted(journals, key=str)
        with contextlib.ExitStack() as stack:
            for j in journals:  # all participating journal locks held, as for guarded writes
                stack.enter_context(Lock(j))
            ident = wave_identity(path, jpath)
            check_journal_writable(jpath)  # before any copy, temporary or publication
            pending_ops = open_operations(path, journals)
            if pending_ops:
                raise StateError(f'unresolved state operation {pending_ops[0][1]["id"]} on {ident} ({pending_ops[0][0]}): '
                                 'run reconcile first')
            history = state_history(path, journals)
            if history and old is None:
                raise StateError(f'journal {history[0]} already records operations on {ident} but the file is missing: '
                                 'restore its last known version instead of re-creating it')
            if history:
                raise StateError(f'--replace-invalid refused: journal {history[0]} already records operations on {ident} '
                                 f'({history[1].get("kind")} {history[1].get("id")}): this state went through the tool; '
                                 'reconcile its inconsistency (check, then write under its owner) instead of '
                                 're-initializing it')
            preserved = preserve_copy(path, old['bytes']) if old is not None else None
            replaced = None if old is None else {
                'preserved_as': preserved.name, 'old_sha256': hashlib.sha256(old['bytes']).hexdigest(),
                'old_errors': old['errors'], 'previous_owner': old['previous_owner'], 'evidence': args.evidence}
            new_sha = hashlib.sha256(new_bytes).hexdigest()
            token = secrets.token_hex(4)
            op_id = f'op:{ident}:0:{token}'
            tmp = write_exclusive_temp(path.parent, path.name, new_bytes)
            try:
                append_journal(jpath, {'id': op_id, 'at': now(), 'kind': 'prepare', 'op_kind': 'init', 'file': path.name,
                                       'wave': ident, 'actor': args.actor, 'role': args.role, 'state_kind': args.kind,
                                       'previous_owner': None, 'from_revision': None, 'revision': 0,
                                       'old_sha256': replaced['old_sha256'] if replaced else None,
                                       'new_sha256': new_sha, 'tmp': tmp.name, 'pending_applies_event': None,
                                       'journals': journal_refs(path, [jpath]), 'replaces': replaced})
            except (OSError, StateError):
                os.unlink(tmp)
                raise
            try:
                if old is not None:
                    replace_file(tmp, path)
                else:
                    create_exclusive(tmp, path)
            except (OSError, StateError) as exc:  # not published: remove only our own temporary, keep the evidence copy
                if tmp.is_file() and not _is_link(os.lstat(tmp)) and \
                        hashlib.sha256(tmp.read_bytes()).hexdigest() == new_sha:
                    os.unlink(tmp)
                raise StateError(f'init not published ({exc}); own temporary removed' +
                                 (f', evidence copy kept as {preserved.name}' if preserved else '') +
                                 f'; operation {op_id} stays open: run reconcile --op {op_id} --evidence, then retry')
            try:
                append_journal(jpath, {'id': f'init:{ident}:0:{token}', 'at': now(), 'kind': 'init', 'file': path.name,
                                       'wave': ident, 'actor': args.actor, 'role': args.role, 'state_kind': args.kind,
                                       'revision': 0, 'new_sha256': new_sha, 'replaces': replaced, 'commits': op_id})
            except (OSError, StateError) as exc:
                raise StateError(f'{path} published at revision 0 but its journal commit failed in {jpath}: {exc}; '
                                 f'operation {op_id} stays unresolved: run reconcile before any other action')
    return {'written': str(path), 'revision': 0, 'kind': args.kind, 'owner': args.actor, 'journal': str(jpath),
            'operation': op_id, 'replaced': replaced}, False


def read_ops(args):
    try:
        if args.ops == '-':
            ops = strict_json(sys.stdin.buffer.read().decode('utf-8-sig'))
        else:
            ops = load(args.ops_file) if args.ops_file else strict_json(args.ops) if args.ops is not None else None
    except (OSError, ValueError) as exc:
        source = '-file' if args.ops_file else ' - (standard input, UTF-8)' if args.ops == '-' else ''
        raise StateError(f'--ops{source} unreadable or not valid JSON: {exc}')
    if (args.ops_file or args.ops is not None) and not (isinstance(ops, list) and ops):
        raise StateError(f'ops must be a nonempty list, got {got(ops)}')
    return ops


TRANSITION_PATHS = ('state', 'state.phase', 'state.waiting')


def _refuse_transition_paths(ops):
    """With write --transition, the phase and its wait belong to the transition: ops are checked for form first,
    as apply_ops does, then refused on those paths."""
    for op in ops:
        if _invalid_op(op):
            raise StateError(f'invalid op: {op!r}')
        if op['path'] in TRANSITION_PATHS or op['path'].startswith('state.waiting.'):
            raise StateError(f'refused: {op["path"]} is set by --transition in this write; drop that op, or change '
                             'the phase in a separate transition')


COURSE = 'references/wave-course.md'
REMINDERS = {step: {'reminder': line} for step, line in (  # shown at the step it concerns, never a refusal
    ('ready', 'once state.launch_ready is true, and only if this wave is authorized to launch (a prepare wave stops here), next write: '
              f'--transition launched with every launch intent of this start appended in its ops ({COURSE})'),
    ('candidate', 'before accepting this candidate: rc_footprint.py on base..candidate, review-brief.md handed intact, '
                  f'targeted replay of the checks this wave touches and only the full control runs ({COURSE})'),
    *((phase, 'next: write the outcome in the index, with the product waves since the last global review and since the '
              f'last gardening examination in last_milestone; examine frictions now if several authors worked ({COURSE})')
      for phase in ('completed', 'completed_partial')))}


def _write_mutate(args, ops, effects, doc):
    mid = resolve_intent(doc, args.resolve_intent, args, effects) if args.resolve_intent else doc
    if args.transition:
        wave_only(mid, 'transition')
        _refuse_transition_paths(ops or [])
    new = apply_ops(mid, ops) if ops else mid
    if args.transition:
        new = apply_ops(new, _transition_ops(new, args.transition, args))
    created = [k for k in unknown_keys(new) if k not in unknown_keys(doc)]
    if created:
        raise StateError(f'refused: unknown key {", ".join(created)}: the {kind_of(doc)} format does not define it. '
                         'A path joins object keys with ".", never "/" (state.next_action, not state/next_action); '
                         'see write --help and init --template')
    errors = check_evolution(mid, new, before=doc) if ops or args.transition else []
    if errors:
        raise StateError('refused: ' + '; '.join(errors))
    effects.update(REMINDERS['candidate'] if new.get('candidate') != doc.get('candidate') else {})
    effects.update(REMINDERS.get(args.transition, {}))
    return new


def _write_detail(args):
    """Journal detail of a write: its historical shape, an object naming the transition when one is asked."""
    resolved = {'correlation': args.resolve_intent, 'status': args.status} if args.resolve_intent else {}
    if args.transition:
        return {'reason': args.reason, 'transition': args.transition, **resolved}
    return {'reason': args.reason, **resolved} if resolved else args.reason


def cmd_write(args):
    effects = {}
    event, applies = None, args.applies_event
    if args.record_event:
        event, _ = cmd_event(argparse.Namespace(file=args.file, actor=args.actor, id=args.record_event, kind=args.kind,
                                                candidate_seq=args.candidate_seq, detail=None, attach_legacy=False,
                                                evidence=None))
        if event['classification'] not in {'new', 'unapplied'} or event.get('wave_phase') in TERMINAL_PHASES:
            return {'event': event, 'written': None}, True
        applies = args.record_event
    try:
        mutate = functools.partial(_write_mutate, args, read_ops(args), effects)
        result = guarded_write(args.file, args.actor, args.expect_revision, mutate, detail=_write_detail(args),
                               applies_event=applies)
    except OpenOperation as exc:
        if event is None:
            raise
        raise OpenOperation(f'{exc}; event {args.record_event} is now uncertain: run reconcile, do not rerun this '
                            'command')
    except StateError as exc:
        if event is None:
            raise
        raise StateError(f'{exc}; event {args.record_event} is recorded and stays unapplied: rerun this command '
                         'once the cause is fixed')
    result.update(effects)
    if event:
        event = dict(event, applied=True, effect=f'applied by this write (revision {result["revision"]})')
    return dict(result, event=event) if event else result, False


def _claim_mutate(args, previous, doc):
    try:
        current, malformed = owner_ref(doc), False
    except MalformedOwner:
        current, malformed = previous_owner(doc), True
    previous['owner'] = current
    if (malformed or current not in (None, args.actor)) and not (args.takeover and text(args.evidence)):
        raise StateError(f'owner is {current}; takeover requires --takeover and --evidence '
                         'of a confirmed stop or recorded transfer')
    owner = {'role': args.role, 'ref': args.actor}
    if kind_of(doc) == 'program':
        if isinstance(doc.get('owner'), dict) and doc['owner'].get('role') == 'onboarding':
            check_mandate(doc, Path(args.file).parent)
        milestone = doc.get('last_milestone')
        if isinstance(milestone, dict) and (current != args.actor or args.takeover):
            summary = sval(milestone, 'summary') or ''
            if summary.startswith(('relais en cours, corrélation ', 'revue globale en cours, corrélation ')):
                milestone.update(at=now(), summary=f'Prise par {args.actor}, reçu à rapprocher · {summary}')
        doc['owner'] = owner
    elif isinstance(doc.get('state'), dict):
        doc['state']['owner'] = owner
    else:
        raise StateError(f'state must be an object, got {got(doc.get("state"), "state" in doc)}: restore the last '
                         'known version of this file; no owner can be recorded in it')
    return doc


def cmd_claim(args):
    previous = {}
    result = guarded_write(args.file, args.actor, args.expect_revision, functools.partial(_claim_mutate, args, previous),
                           kind='claim', detail={'evidence': args.evidence, 'takeover': bool(args.takeover)},
                           owner_check=False, owner_change=True)
    result.update(owner=args.actor, previous_owner=previous.get('owner'))
    return result, False


def wave_only(doc, command):
    """Wave-only commands refuse a program explicitly instead of failing on a missing wave field."""
    if kind_of(doc) == 'program':
        raise StateError(f'{command} refused: a program.json has no ' +
                         ('intents; intents live in the wave.json of an outcome (its state_ref): run intent on that wave'
                          if command == 'intent' else 'phase; change program status with write, wave phases with '
                          'transition on the wave.json'))


def _transition_ops(doc, to_phase, args):
    """Ops of a wave phase change: the phase, its wait (origin kept while waiting) and the optional next action."""
    wave_only(doc, 'transition')
    state = doc['state']
    current = sval(state, 'phase')
    ops = [{'op': 'set', 'path': 'state.phase', 'value': to_phase}]
    if to_phase in WAITLIKE:
        origin = current if current in ACTIVE_FROM_WAIT else wait_origin(state)
        ops.append({'op': 'set', 'path': 'state.waiting', 'value': {
            'kind': args.waiting_kind, 'detail': args.detail, 'trigger': args.trigger,
            'resume': args.resume, 'from': origin}})
    else:
        ops.append({'op': 'set', 'path': 'state.waiting', 'value': None})
    if args.next_action:
        ops.append({'op': 'set', 'path': 'state.next_action', 'value': args.next_action})
    return ops


def _transition_mutate(args, doc):
    return apply_ops(doc, _transition_ops(doc, args.to, args))


def cmd_transition(args):
    result = guarded_write(args.file, args.actor, args.expect_revision, functools.partial(_transition_mutate, args),
                           kind='transition', detail={'to': args.to}, applies_event=args.applies_event)
    return dict(result, **REMINDERS.get(args.to, {})), False


def resolve_intent(doc, correlation, args, effects):
    """Resolve a pending intent; effects (a dict) receives under 'actor' the actor created or revived, if any."""
    wave_only(doc, 'intent')
    current = next((i for i in _items(doc.get('intents')) if i.get('correlation') == correlation), None)
    if current is not None and sval(current, 'status') != 'pending':
        raise StateError(f'intent {correlation} is resolved and immutable ({current.get("status")}): '
                         'a new attempt takes a new correlation')
    observed = {'evidence': args.evidence} if text(args.evidence) else {}
    doc = apply_ops(doc, [{'op': 'update', 'path': 'intents', 'match': {'correlation': correlation},
                           'value': {'status': args.status, 'result_ref': args.result_ref, 'resolved_at': now(),
                                     **observed}}])
    intent = next(i for i in _items(doc['intents']) if i.get('correlation') == correlation)
    if (args.role or args.model) and not (args.status == 'confirmed' and intent.get('op') == 'launch'):
        raise StateError(f'--role and --model describe the actor of a confirmed launch; intent {correlation} is '
                         f'{intent.get("op")} resolved {args.status}: drop them')
    if args.status == 'confirmed' and intent.get('op') == 'launch':
        if not isinstance(doc.get('actors'), list):
            raise StateError(f'actors must be a list, got {got(doc.get("actors"), "actors" in doc)}: repair it with '
                             'write --ops (set actors) before confirming a launch')
        doc['actors'].append({'role': args.role or 'unspecified', 'model': args.model, 'ref': args.result_ref,
                              'correlation': correlation, 'status': 'running',
                              'target': intent.get('target'), 'candidate_seq': None, **observed})
        effects['actor'] = {'correlation': correlation, 'role': args.role or 'unspecified',
                            'effect': 'created running by this resolution: change it with update match correlation, '
                                      'never append it'}
    if args.status == 'confirmed' and intent.get('op') == 'send':
        reached = [a for a in _items(doc.get('actors')) if a.get('target') == intent.get('target')]
        if not reached:
            raise StateError(f'send {correlation} reaches no recorded actor on target {intent.get("target")!r}: '
                             'a send revives the last actor of its target; record that launch first, or '
                             'resolve this send absent')
        if sval(reached[-1], 'status') not in LIVE_ACTOR:
            reached[-1].update(status='running', evidence=f'send {correlation} confirmed: '
                               f'{args.result_ref or args.evidence}')
            effects['actor'] = {'correlation': reached[-1].get('correlation'), 'role': reached[-1].get('role'),
                                'effect': 'revived running by this resolution'}
    return doc


def _intent_add_mutate(args, doc):
    wave_only(doc, 'intent')
    if not isinstance(doc.get('intents'), list):
        raise StateError(f'intents must be a list, got {got(doc.get("intents"), "intents" in doc)}: '
                         'repair it with write --ops (set intents) before adding one')
    for intent in _items(doc['intents']):
        if intent.get('correlation') == args.correlation:
            raise StateError(f'correlation {args.correlation} already used ({intent.get("status")}); '
                             'reconcile it, then use a new attempt suffix')
        if sval(intent, 'status') == 'pending' and intent.get('op') == args.op and intent.get('target') == args.target:
            raise StateError(f'pending intent {intent["correlation"]} for the same {args.op} {args.target}: reconcile first')
    if args.op == 'launch':
        for actor in _items(doc.get('actors')):
            if actor.get('target') == args.target and sval(actor, 'status') in LIVE_ACTOR:
                raise StateError(f'actor {actor.get("correlation")} on {args.target} is {actor.get("status")}: '
                                 'reconcile or record its end before another launch')
    doc['intents'].append({'correlation': args.correlation, 'op': args.op, 'target': args.target,
                           'status': 'pending', 'result_ref': None, 'created_at': now()})
    return doc


def cmd_intent(args):
    effects = {}
    if args.action == 'add':
        mutate = functools.partial(_intent_add_mutate, args)
        detail = {'correlation': args.correlation, 'op': args.op}
    else:
        mutate = functools.partial(resolve_intent, correlation=args.correlation, args=args, effects=effects)
        detail = {'correlation': args.correlation, 'status': args.status}
    result = guarded_write(args.file, args.actor, args.expect_revision, mutate, kind='intent', detail=detail)
    return dict(result, **effects), False


def _event_wave(path, args):
    doc = load(path)
    if kind_of(doc) != 'wave2':
        raise StateError('events are recorded against a v2 wave')
    owner = owner_ref(doc)
    if owner is not None and owner != args.actor:
        raise StateError(f'actor {args.actor} is not the owner ({owner})')
    return doc


def cmd_event(args):
    path = checked_path(args.file)
    while True:
        jpath = journal_path(path, _event_wave(path, args))
        with Lock(jpath):
            doc = _event_wave(path, args)  # read again under the lock: an attachment may have moved the journal
            if journal_path(path, doc) == jpath:
                return _record_event(args, path, doc, jpath)


def _record_event(args, path, doc, jpath):
    ident = wave_identity(path, jpath)
    status = _event_status(read_journal(jpath)).get(args.id)
    if args.attach_legacy:
        if not text(args.evidence):
            raise StateError('--attach-legacy needs --evidence showing which wave received this event')
        if status is None or status['wave'] is not None:
            raise StateError(f'event {args.id} is not a received legacy event without wave identity')
        origin = status['received'].get('file')
        if origin is not None and origin != path.name:
            raise StateError(f'legacy event {args.id} was received for file {origin}, not {path.name}; '
                             'attach it from that file')
        append_journal(jpath, {'id': f'attach:{args.id}', 'at': now(), 'kind': 'attach', 'attaches_event': args.id,
                               'wave': ident, 'actor': args.actor, 'evidence': args.evidence})
        return {'classification': 'attached', 'effect': f'legacy event now belongs to {ident}; process or ack it'}, False
    if status and status['wave'] is None:
        return {'classification': 'legacy-unattached',
                'effect': 'received by an older tool without wave identity: attach it with --attach-legacy and evidence',
                'received': status['received']}, False
    if status and status['wave'] != ident:
        raise StateError(f'event {args.id} belongs to {status["wave"]}, not {ident}; handle it on that wave')
    if status and status['applied']:
        return {'classification': 'duplicate', 'effect': 'none: already applied'}, False
    if status and status.get('uncertain'):
        return {'classification': 'uncertain', 'operation': status['uncertain'],
                'effect': 'an application may be committed without journal: run reconcile, do not reprocess'}, False
    phase = sval(doc.get('state'), 'phase')
    current = doc['candidate'].get('seq') if isinstance(doc.get('candidate'), dict) else None
    current = current if type(current) is int else None
    if status:
        seq = status['received'].get('candidate_seq')
        if args.candidate_seq is not None and seq is not None and args.candidate_seq != seq:
            raise StateError(f'event {args.id} was received for candidate_seq {seq}, not {args.candidate_seq}')
        seq = args.candidate_seq if seq is None else seq
        if type(seq) is int and type(current) is int and seq < current:
            append_journal(jpath, {'id': f'reclassify:{args.id}', 'at': now(), 'kind': 'reclassify',
                                   'wave': ident, 'actor': args.actor,
                                   'classification': 'stale', 'applies_event': args.id})
            return {'classification': 'stale',
                    'effect': 'received earlier for an older candidate; now recorded as stale, no closure'}, False
        if phase in TERMINAL_PHASES:
            return {'classification': 'unapplied', 'received': status['received'], 'wave_phase': phase,
                    'effect': f'received before the wave became {phase}: record its disposition with dispose '
                              f'{path} --actor {args.actor} --id {args.id} --disposition '
                              'late|handled_elsewhere|not_applicable --evidence ...'}, False
        return {'classification': 'unapplied', 'effect': 'received earlier but never applied: process it now',
                'received': status['received']}, False
    if phase in TERMINAL_PHASES:
        cls = 'late'
    elif args.candidate_seq is not None and current is not None and args.candidate_seq < current:
        cls = 'stale'
    else:
        cls = 'new'
    append_journal(jpath, {'id': args.id, 'at': now(), 'kind': 'event:' + args.kind, 'file': path.name,
                           'wave': ident,
                           'actor': args.actor, 'classification': cls, 'candidate_seq': args.candidate_seq,
                           'wave_revision': doc.get('revision'), 'detail': args.detail})
    effect = {'new': 'process it, then write with --applies-event (or ack) using the read revision',
              'stale': 'recorded; does not close the current candidate',
              'late': 'recorded; terminal wave, no relaunch'}[cls]
    return {'classification': cls, 'effect': effect, 'wave_revision': doc.get('revision')}, False


def _journal_only_context(args, need_terminal=None, owner_check=True):
    """Owner-checked context for journal-only records on a v2 wave (no state replacement)."""
    path = checked_path(args.file)
    doc = load(path)
    if kind_of(doc) not in {'wave2', 'program'}:
        raise StateError('needs a v2 wave or a program')
    owner = owner_ref(doc) if owner_check else None
    if owner_check and owner != args.actor:
        raise StateError(f'actor {args.actor} is not the owner ({owner}); hand the need to the owner')
    phase = sval(doc.get('state'), 'phase') if kind_of(doc) == 'wave2' else None
    if need_terminal is True and phase not in TERMINAL_PHASES:
        raise StateError(f'wave is {phase}: dispose applies to terminal waves; apply events with ack or --applies-event')
    if not text(args.evidence):
        raise StateError('--evidence is required')
    jpath = journal_path(path, doc)
    return path, doc, jpath, wave_identity(path, jpath)


def cmd_reconcile(args):
    """Resolve a prepared state replacement left open in any participating journal of this file.

    The operation is found by its identity in every participating journal, even where a copy is already closed.
    Missing closures are completed with the outcome already recorded, verified against the state bytes; a repeated
    reconciliation of a fully closed operation reports it and changes nothing. An outcome the bytes decide is recorded
    for any actor with evidence (a successor included); a declaration is the owner's, or for an init its author's.
    An init's file may be absent (not_committed) or still hold the invalid state it was replacing."""
    given = Path(args.file).absolute()
    check_ancestors(given)
    if os.path.lexists(given):
        check_state_file(given)
    if not text(args.evidence):
        raise StateError('--evidence is required')
    path = given.parent.resolve() / given.name
    with Lock(path):
        # An init may leave no file (never published) or the invalid file it was replacing: still reconcilable.
        try:
            doc = load(path) if path.is_file() else None
        except ValueError:
            doc = None
        ident = wave_identity(path, journal_path(path, doc))
        participants = participating_journals(path, doc)
        with contextlib.ExitStack() as stack:
            for j in participants:
                stack.enter_context(Lock(j))
            copies, closures = {}, {}
            for j in participants:
                entries, wid = read_journal(j), wave_identity(path, j)
                for e in entries:
                    if e.get('kind') == 'prepare' and e.get('id') == args.op and e.get('wave') == wid:
                        copies.setdefault(j, []).append(e)
                if j in copies:
                    found = [e for e in entries if args.op in (e.get('commits'), e.get('resolves'))]
                    if found:
                        closures[j] = found
            if not copies:
                raise StateError(f'no operation {args.op} on {ident} in its participating journals')
            every = [c for found in copies.values() for c in found]
            op = every[0]
            if any(c.get(k) != op.get(k) for c in every
                   for k in ('old_sha256', 'new_sha256', 'revision', 'actor', 'file', 'op_kind')):
                raise StateError(f'operation {args.op} has prepare lines that differ (between or within journals): '
                                 'inspect them before reconciling')
            recorded = {('committed' if e.get('commits') else e.get('outcome')) for found in closures.values()
                        for e in found}
            if len(recorded) > 1:
                raise StateError(f'operation {args.op} has contradictory closures {sorted(recorded)}: inspect the journals')
            recorded = next(iter(recorded)) if recorded else None
            open_js = [j for j in participants if j in copies and j not in closures]
            if not open_js:
                return {'operation': args.op, 'outcome': recorded, 'already_resolved': True, 'resolved_in': [],
                        'closed_in': [str(j) for j in closures]}, False
            if op.get('op_kind') != 'init' and kind_of(doc) not in {'wave2', 'program'}:
                raise StateError('needs a v2 wave or a program')
            current = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
            computed = ('committed' if current is not None and current == op.get('new_sha256') else
                        'not_committed' if current == op.get('old_sha256') else None)  # init: absent == no old bytes
            if recorded and computed and computed != recorded:
                raise StateError(f'state bytes show {computed} but {args.op} is already closed as {recorded}: inspect')
            expected = recorded or computed
            if expected and args.declare and args.declare != expected:
                raise StateError(f'{args.op} is {expected} by its bytes or closures; a contrary declaration is refused')
            if expected is None:
                try:
                    owner = op.get('actor') if op.get('op_kind') == 'init' else owner_ref(doc)
                except MalformedOwner:
                    owner = None
                if owner != args.actor:
                    raise StateError(f'uncertain application: {ident} matches neither the bytes before nor after '
                                     f'{args.op}, and actor {args.actor} is not the owner ({owner}), who alone may declare its outcome '
                                     '(reconcile --declare committed|not_committed --evidence)')
                if not args.declare:
                    raise StateError(f'uncertain application: {ident} matches neither the bytes before nor after '
                                     f'{args.op}; inspect state and journal, then rerun with --declare '
                                     'committed|not_committed --evidence')
            outcome = expected or args.declare
            for j in open_js:
                entry = {'id': f'resolve:{args.op}', 'at': now(), 'kind': 'resolve', 'resolves': args.op,
                         'wave': wave_identity(path, j), 'outcome': outcome, 'declared': expected is None,
                         'state_sha256': current, 'actor': args.actor, 'evidence': args.evidence,
                         'revision': op.get('revision'),
                         'completes_closure': recorded is not None}
                event = op.get('pending_applies_event')
                if outcome == 'committed' and event and event in _event_status(read_journal(j)):
                    entry['applies_event'] = event
                append_journal(j, entry)
            leftover = path.parent / str(op.get('tmp'))
            removed = None
            if op.get('tmp') and leftover.is_file() and not _is_link(os.lstat(leftover)) and \
                    hashlib.sha256(leftover.read_bytes()).hexdigest() == op.get('new_sha256'):
                os.unlink(leftover)
                removed = leftover.name
    return {'operation': args.op, 'outcome': outcome, 'declared': expected is None, 'already_resolved': False,
            'resolved_in': [str(j) for j in open_js], 'closed_in': [str(j) for j in closures],
            'event_marked_applied': op.get('pending_applies_event') if outcome == 'committed' else None,
            'removed_own_temporary': removed}, False


def cmd_dispose(args):
    """Record the disposition of an event left unapplied on a terminal wave, without reopening it."""
    path, doc, jpath, ident = _journal_only_context(args, need_terminal=True)
    with Lock(jpath):
        status = _event_status(read_journal(jpath)).get(args.id)
        if status is None:
            raise StateError(f'event {args.id} was never received')
        if status['wave'] is None:
            raise StateError(f'event {args.id} has no wave identity: attach it first with event --attach-legacy')
        if status['wave'] != ident:
            raise StateError(f'event {args.id} belongs to {status["wave"]}, not {ident}')
        if status.get('uncertain'):
            raise StateError(f'event {args.id} has an uncertain application ({status["uncertain"]}): reconcile first')
        if status['applied']:
            raise StateError(f'event {args.id} is already applied')
        append_journal(jpath, {'id': f'dispose:{args.id}', 'at': now(), 'kind': 'dispose', 'applies_event': args.id,
                               'wave': ident, 'disposition': args.disposition, 'evidence': args.evidence,
                               'actor': args.actor, 'wave_phase': sval(doc.get('state'), 'phase')})
    return {'disposed': args.id, 'disposition': args.disposition, 'wave_unchanged': True}, False


def cmd_ack(args):
    """Mark a received event as applied when it needs no state change."""
    return guarded_write(args.file, args.actor, args.expect_revision, lambda d: copy.deepcopy(d), kind='ack',
                         detail=args.reason, applies_event=args.id), False


def _collect_skill_files(folder, files, parent):
    for child in parent.iterdir():
        if _is_link(child.lstat()):
            raise StateError(f'link or reparse point in skill: {child}')
        if child.is_dir():
            if child.name != '__pycache__':
                _collect_skill_files(folder, files, child)
        elif child.suffix != '.pyc':
            check_state_file(child)
            files[child.relative_to(folder).as_posix()] = sha256_file(child)


def skill_identity(root, name):
    if not local_path(name) or name in {'.', '..'} or '/' in name or '\\' in name:
        raise StateError(f'invalid skill name: {name}')
    folder = root / name
    entry = folder / 'SKILL.md'
    check_ancestors(entry)
    check_state_file(entry)
    files = {}
    _collect_skill_files(folder, files, folder)
    data = json.dumps(files, sort_keys=True, separators=(',', ':')).encode('ascii')
    return {'name': name, 'sha256': files['SKILL.md'], 'tree_sha256': hashlib.sha256(data).hexdigest()}


def cmd_fingerprint(args):
    return {'skills_consumed': [skill_identity(HERE.parent.parent, name) for name in dict.fromkeys(args.names)]}, False


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('fingerprint', help='identify loaded skills by entry file and complete directory')
    p.add_argument('names', nargs='+', metavar='NAME')
    p.set_defaults(func=cmd_fingerprint)
    p = sub.add_parser('check', help='validate a program.json or wave.json (v1 or v2)')
    p.add_argument('file')
    p.add_argument('--check-paths', action='store_true', help='also check artifact files and hashes')
    p.set_defaults(func=cmd_check)
    p = sub.add_parser('ready', help='ready/admitted/waiting outcomes and declared resource conflicts')
    p.add_argument('program')
    p.set_defaults(func=cmd_ready)
    p = sub.add_parser('resume', help='cold-restart summary: owner, waves, intents, live actors, unapplied events')
    p.add_argument('program')
    p.set_defaults(func=cmd_resume)
    p = sub.add_parser('reconcile', help='resolve an unresolved prepared write (commit missing from journal)',
                       epilog=COMMAND_EXAMPLES['reconcile'], formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('file')
    p.add_argument('--actor', required=True)
    p.add_argument('--op', required=True, help='id of the prepare entry listed by resume')
    p.add_argument('--evidence', required=True)
    p.add_argument('--declare', choices=['committed', 'not_committed'],
                   help='sourced declaration, only when the state bytes match neither side')
    p.set_defaults(func=cmd_reconcile)
    p = sub.add_parser('dispose', help='record the disposition of an unapplied event of a terminal wave',
                       epilog=COMMAND_EXAMPLES['dispose'], formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('file')
    p.add_argument('--actor', required=True)
    p.add_argument('--id', required=True)
    p.add_argument('--disposition', required=True, choices=['late', 'handled_elsewhere', 'not_applicable'])
    p.add_argument('--evidence', required=True)
    p.set_defaults(func=cmd_dispose)
    p = sub.add_parser('init', help='create a program.json or a detached v2 wave at revision 0, owned by --actor; '
                       '--template prints the field formats')
    p.add_argument('file', nargs='?', help='state file to create (never overwritten, except --replace-invalid)')
    p.add_argument('--kind', choices=['program', 'wave'])
    p.add_argument('--actor', help='runtime reference of the new owner')
    p.add_argument('--role', help='owner role, e.g. pilot')
    p.add_argument('--spec', help='JSON file: partial document with the business fields (see --template)')
    p.add_argument('--template', choices=['program', 'wave'], help='print the spec skeleton and field types; writes nothing')
    p.add_argument('--replace-invalid', action='store_true',
                   help='replace an existing invalid revision-0 state without owner (or owned by --actor); the old '
                        'file is kept as <name>.invalid-<n>.json')
    p.add_argument('--evidence', help='required with --replace-invalid: why the initial file is replaced')
    p.set_defaults(func=cmd_init)
    p = sub.add_parser('migrate', help='write a v2 copy of a non-terminal v1 wave.json into a new file')
    p.add_argument('source')
    p.add_argument('dest')
    p.set_defaults(func=cmd_migrate)
    specs = (('write', cmd_write, 'apply set/append/update/remove ops under owner+revision, with an optional '
                                  'wave phase change (--transition)'),
             ('claim', cmd_claim, 'set owner (takeover needs evidence)'),
             ('transition', cmd_transition, 'change wave phase along allowed transitions'),
             ('intent', cmd_intent, 'add a pending intent before a call, or resolve it'),
             ('event', cmd_event, 'classify and journal a received signal'),
             ('ack', cmd_ack, 'mark a received event applied without state change'))
    for name, func, help_ in specs:
        p = sub.add_parser(name, help=help_, epilog=COMMAND_EXAMPLES.get(name),
                           formatter_class=argparse.RawDescriptionHelpFormatter)
        p.add_argument('file')
        p.add_argument('--actor', required=True, help='runtime reference of the acting owner')
        if name != 'event':
            p.add_argument('--expect-revision', type=int, required=True)
        p.set_defaults(func=func)
        if name in {'write', 'transition'}:
            p.add_argument('--applies-event', help='id of the received event this write applies')
        if name == 'write':
            group = p.add_mutually_exclusive_group()
            group.add_argument('--ops', help='JSON list of {op:set|append|update|remove, path, value, match}; "--ops -" reads '
                                             'that list from standard input, in UTF-8, with the same checks')
            group.add_argument('--ops-file')
            p.add_argument('--reason')
            p.add_argument('--resolve-intent', metavar='CORRELATION',
                           help='resolve this pending intent in the same write, as intent resolve does')
            p.add_argument('--status', choices=['confirmed', 'absent', 'failed'])
            p.add_argument('--result-ref')
            p.add_argument('--evidence', help='what was observed: confirms a launch without receipt (no --result-ref)')
            p.add_argument('--role', help='actor role recorded when a launch is confirmed')
            p.add_argument('--model')
            p.add_argument('--record-event', metavar='ID',
                           help='record this signal as event does, then write only if it is new or unapplied, '
                                'applying it')
            p.add_argument('--kind', help='signal kind, with --record-event')
            p.add_argument('--candidate-seq', type=int, help='with --record-event')
            p.add_argument('--transition', choices=sorted(WAVE_V2_PHASES),
                           help='also change the wave phase in this write, after the ops, as transition --to does')
            p.add_argument('--waiting-kind', choices=sorted(WAVE_WAIT_KINDS), help='with --transition to a wait')
            p.add_argument('--detail', help='with --transition to a wait')
            p.add_argument('--trigger', help='with --transition to a wait')
            p.add_argument('--resume', help='with --transition to a wait')
            p.add_argument('--next-action', help='with --transition: state.next_action, prevailing over the ops if nonempty')
        elif name == 'claim':
            p.add_argument('--role', required=True)
            p.add_argument('--takeover', action='store_true')
            p.add_argument('--evidence')
        elif name == 'transition':
            p.add_argument('--to', required=True, choices=sorted(WAVE_V2_PHASES))
            p.add_argument('--waiting-kind', choices=sorted(WAVE_WAIT_KINDS))
            p.add_argument('--detail')
            p.add_argument('--trigger')
            p.add_argument('--resume')
            p.add_argument('--next-action')
        elif name == 'intent':
            p.add_argument('action', choices=['add', 'resolve'])
            p.add_argument('--correlation', required=True)
            p.add_argument('--op', choices=sorted(INTENT_OPS))
            p.add_argument('--target')
            p.add_argument('--status', choices=['confirmed', 'absent', 'failed'])
            p.add_argument('--result-ref')
            p.add_argument('--evidence', help='what was observed: confirms a launch without receipt (no --result-ref)')
            p.add_argument('--role', help='actor role recorded when a launch is confirmed')
            p.add_argument('--model')
        elif name in {'event', 'ack'}:
            p.add_argument('--id', required=True, help='stable signal id (taskId+runId or equivalent)')
            if name == 'event':
                p.add_argument('--kind', required=True)
                p.add_argument('--candidate-seq', type=int)
                p.add_argument('--detail')
                p.add_argument('--attach-legacy', action='store_true',
                               help='attach a received legacy event (no wave identity) to this wave, with --evidence')
                p.add_argument('--evidence')
            else:
                p.add_argument('--reason')
    return parser


def _write_usage_error(args):
    """Message for a write whose options do not pair, or None."""
    waits = sum(value is not None for value in (args.waiting_kind, args.detail, args.trigger, args.resume))
    if args.ops is None and args.ops_file is None and not args.resolve_intent and not args.transition:
        return 'write needs --ops, --ops-file, --resolve-intent or --transition'
    if bool(args.resolve_intent) != bool(args.status) or \
            (not args.resolve_intent and (args.result_ref or args.role or args.model or args.evidence)):
        return ('--resolve-intent goes with --status; --result-ref, --evidence, --role and --model need '
                '--resolve-intent')
    if bool(args.record_event) != bool(args.kind) or (args.candidate_seq is not None and not args.record_event):
        return '--record-event goes with --kind; --candidate-seq needs --record-event'
    if args.record_event and args.applies_event:
        return '--record-event already applies the event it records; drop --applies-event'
    if not args.transition and (waits or args.next_action is not None):
        return '--waiting-kind, --detail, --trigger, --resume and --next-action need --transition'
    if waits != (4 if args.transition in WAITLIKE else 0):
        return ('write --transition takes --waiting-kind, --detail, --trigger and --resume together for a waiting or '
                'blocked phase, and none of them for another phase')
    return None


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == 'intent':
        if args.action == 'add' and not (args.op and args.target):
            parser.error('intent add needs --op and --target')
        if args.action == 'add' and any((args.status, args.result_ref, args.evidence, args.role, args.model)):
            parser.error('--status, --result-ref, --evidence, --role and --model belong to intent resolve')
        if args.action == 'resolve' and not args.status:
            parser.error('intent resolve needs --status')
    if args.command == 'write':
        message = _write_usage_error(args)
        if message:
            parser.error(message)
    if args.command == 'init':
        if args.template and any((args.file, args.kind, args.actor, args.role, args.spec, args.replace_invalid)):
            parser.error('init --template only prints a template; it takes no FILE or other option')
        if not args.template and not all((args.file, args.kind, args.actor, args.role)):
            parser.error('init needs FILE, --kind, --actor and --role (or --template program|wave)')
        if args.replace_invalid and not (args.evidence and args.evidence.strip()):
            parser.error('init --replace-invalid needs --evidence')
    if args.command == 'transition' and args.to in WAITLIKE:
        if not all((args.waiting_kind, args.detail, args.trigger, args.resume)):
            parser.error('waiting and blocked phases need --waiting-kind, --detail, --trigger and --resume')
    try:
        result, failed = args.func(args)
    except (StateError, OSError, ValueError, KeyError) as exc:
        print(json.dumps({'ok': False, 'error': str(exc), 'limits': LIMITS}, ensure_ascii=False))
        return 1
    except (TypeError, AttributeError) as exc:  # malformed input that escaped validation: reported, not hidden
        print(json.dumps({'ok': False, 'error': f'internal error on malformed input: {type(exc).__name__}: {exc}',
                          'internal': True, 'limits': LIMITS}, ensure_ascii=False))
        return 2
    print(json.dumps(dict(result, ok=not failed), ensure_ascii=False, indent=2))
    return 1 if failed else 0


if __name__ == '__main__':
    for stream in (sys.stdout, sys.stderr):  # agents read this text raw: UTF-8 whatever the console code page
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8', errors='backslashreplace')
    raise SystemExit(main())
