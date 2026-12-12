"""Read-only cross-check of one archived check-summary run. Never grants acceptance."""
import argparse
import hashlib
import json
import math
import re
import stat
import sys
from pathlib import Path

PLAN = """doctor npm-ci build unit-tests tooling-guards db-fresh db-tests media-decode
s1-identity s1-s2-integration db-upgrade s5-media-decode s5-browser s5-secret-scan
processes android android-release s3-live-raccord live-secret-scan live-media-decode
bench-markers cross-verdicts""".split()
RUN_ID = r'\d{8}T\d{6}Z-[a-f0-9]{8}'
GIT = r'[0-9a-f]{40}'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError('duplicate key')
    return obj


def parse(data):
    return json.loads(data.decode('utf-8-sig'), object_pairs_hook=unique)


def checked_info(path):
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & 1024:
        raise ValueError('link')
    return info


def read(root, name):
    # Only the artifact reference comes from an archive. Never open a reported checkout.
    path = root
    for part in name.split('/'):
        if not part or part in ('.', '..') or any(c in part for c in '\\:') or part.endswith((' ', '.')):
            raise ValueError('unsafe path')
        path = path / part
        info = checked_info(path)
    if not stat.S_ISREG(info.st_mode):
        raise ValueError('not a file')
    return path.read_bytes()


def check_wave(args, report):
    raw = read(args.wave, 'wave.json')
    if digest(raw) != args.wave_sha256:
        report['alerts'].append('wave.json: sha256')
        return
    wave = parse(raw)
    candidate = wave['candidate']
    if candidate['ref'].split('@')[-1] != args.commit:
        report['alerts'].append('wave.json: candidate.ref')
        return
    artifact = read(args.wave, wave['artifacts'][candidate['artifact']])
    report['wave_sha256'] = digest(raw)
    report['artifact_sha256'] = digest(artifact)
    if digest(artifact) != candidate['sha256']:
        report['alerts'].append('wave.json: candidate.sha256')


def units(data, observed, report):
    doc = parse(data)
    files = doc['testResults']
    assertions = [a for f in files for a in f['assertionResults']]
    count = len(assertions)
    report['unit'] = {'files': len(files), 'assertions': count}
    totals = {'numTotalTests': count, 'numPassedTests': count, 'numFailedTests': 0,
              'numPendingTests': 0, 'numTodoTests': 0, 'numFailedTestSuites': 0,
              'numPendingTestSuites': 0}
    if not (count and doc['success'] is True
            and all(type(doc[k]) is int and doc[k] == n for k, n in totals.items())
            and all(type(doc[k]) is int for k in ('numTotalTestSuites', 'numPassedTestSuites'))
            and doc['numTotalTestSuites'] == doc['numPassedTestSuites'] >= len(files)
            and isinstance(files, list)
            and all(f['status'] == 'passed' and isinstance(f['assertionResults'], list)
                    and f['assertionResults'] for f in files)
            and all(a['status'] == 'passed' for a in assertions)
            and observed == f'vitest unit : {count} réussis / {count}, 0 ignoré'):
        report['alerts'].append('vitest-unit.json: assertions / totals / unit-tests')


def verify(args, report):
    alerts = report['alerts']
    run = args.run
    base = run.parent
    for root in (base, args.wave):
        if root:
            for path in reversed([root.absolute(), *root.absolute().parents]):
                checked_info(path)
    name = run.name
    legacy = re.fullmatch(r'(controle|relance-db-upgrade|db-tests)-([a-f0-9]{7,40})(?:-essai\d+)?-run-(' + RUN_ID + ')', name)
    compact = re.fullmatch('rapports-(' + RUN_ID + ')', name)
    if not legacy and not compact:
        raise ValueError('layout')
    run_id = legacy[3] if legacy else compact[1]
    prefix = name.split('-run-')[0] + '-' if legacy else ''
    files = {}

    def get(filename):
        data = read(base, filename)
        files[filename] = digest(data)
        return data

    raw = get(name + '/check-summary.json')
    doc = parse(raw)
    report.update(run=run_id, summary_sha256=digest(raw))
    if doc['run'] != run_id or doc['revision'] != args.commit or doc['tree'] != args.tree:
        alerts.append('check-summary.json: run / revision / tree')
    if doc['workingTreeDirty'] is not False:
        alerts.append('workingTreeDirty')
    if legacy and not args.commit.startswith(legacy[2]):
        alerts.append('directory: commit')
    if legacy and legacy[1] == 'controle':
        other = get('check-summary-' + prefix[9:-1] + '.json')
        if other != raw:
            alerts.append('check-summary: duplicate differs')
            if parse(other).get('tree') != args.tree:
                alerts.append('duplicate: tree')

    state = get(prefix + 'etat.txt').decode('utf-8-sig')
    console = get(prefix + 'console.log').decode('utf-8-sig').splitlines()
    start, end = state.splitlines()[:2]
    finish = re.match(r'^fin \S+ code[ =](\d+)\b', end)
    if (not re.match(r'^d[eé]but ', start) or len(re.findall(r'^d[eé]but ', state, re.M)) != 1
            or re.findall(r'\bcommit[ =](\S+)', start) != [args.commit]
            or not finish or len(re.findall(r'^fin ', state, re.M)) != 1
            or len(re.findall(r'\bcode[ =]', end)) != 1 or end.count('status') != 1):
        alerts.append('etat: start / commit / end')
        return 1
    code = int(finish[1])
    heads = re.findall(r'(?:tête après : |HEAD=)(\S+)', end)
    if compact:
        pointer = parse(get('latest.json'))
        if pointer['run'] != run_id or pointer['revision'] != args.commit:
            alerts.append('latest.json: run / revision')
        if re.findall(r' arbre=(\S+)', start) != [args.tree] or ' status= ports ' not in end:
            alerts.append('etat: tree / status')
    else:
        copies = re.findall(r'^copie des rapports (\S+) : (\d+) fichier\(s\) copié\(s\) sur (\d+)', state, re.M)
        minimum = 2 if doc['steps'][3]['status'] == 'passed' else 1
        if (len(copies) != 1 or copies[0][0] != run_id or copies[0][1] != copies[0][2]
                or int(copies[0][1]) < minimum):
            alerts.append('etat: run / copy')
        if legacy[1] == 'controle':
            pointer = state.split('pointeur du résumé : ', 1)[1].split('copie des rapports ', 1)[0]
            pointer = parse(pointer.encode('utf-8'))
            if pointer['run'] != run_id or pointer['revision'] != args.commit:
                alerts.append('etat: pointer')
        if not re.search(r'status du (checkout|clone) après : 0 ligne\(s\)', end):
            alerts.append('etat: status')
    if heads != [args.commit]:
        if not heads and not compact and 'tête après' not in end and 'HEAD=' not in end:
            report['limits'].append('final_head_not_recorded')
        else:
            alerts.append('etat: final HEAD')

    rows = doc['steps']
    if [step['id'] for step in rows] != PLAN:
        raise ValueError('plan')
    counts = dict.fromkeys(('passed', 'failed', 'not-run'), 0)
    for step in rows:
        counts[step['status']] += 1
    report.update(counts=counts, exit_code=code, failed_steps=[s['id'] for s in rows if s['status'] == 'failed'])
    # A partial run can be coherent. It can never become a complete run.
    partial = doc.get('partial', False)
    if type(partial) is not bool or partial != ('selection' in doc):
        alerts.append('selection / partial')
    expected = 1 if counts['failed'] else 2 if partial or counts['not-run'] else 0
    if code != expected or (expected == 2 and not partial):
        alerts.append('etat: exit / partial')
    passed, failed, skipped = counts.values()
    total = f'[check] révision {args.commit} : {passed} réussies, {failed} en échec, {skipped} non exécutées'
    if partial:
        selection = doc['selection']
        requested = selection['requested']
        total += f' ; sélection {requested}, partielle'
        retained = [s['id'] for s in selection['retained']]
        if (not requested.startswith('-Only ') or requested not in start or not retained
                or retained != [s['id'] for s in rows if s['status'] != 'not-run']):
            alerts.append('partial: selection / steps')
    elif '-Only ' in start or '-SkipAndroid' in start:
        alerts.append('etat: restricted plan')
    lines = [line for line in console if line.strip()]
    if len(lines) != len(PLAN) + 1 or lines[-1] != total:
        alerts.append('console: step count / totals')
    for step, line in zip(rows, lines):
        key = step['id']
        seconds = step['seconds']
        if type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds < 0:
            raise ValueError('duration')
        match = re.fullmatch(r'\[(passed|failed|not-run)\] (\S+) \((\d+(?:[,.]\d+)?)s\) (.*)', line)
        if not match or (match[1], match[2], match[4]) != (step['status'], key, step['observed']):
            alerts.append('console: ' + key)
        elif float(match[3].replace(',', '.')) != seconds:
            alerts.append(f'console: {key} {match[3]}s vs {seconds}s')
    if rows[3]['status'] == 'passed':
        units(get(name + '/vitest-unit.json'), rows[3]['observed'], report)
    if compact:
        manifest = read(base, 'SHA256-G1.txt').decode('utf-8-sig')
        for filename, sha in files.items():
            hashes = re.findall(r'^([a-f0-9]{64})  ' + re.escape(filename) + r'\r?$', manifest, re.M)
            if hashes != [sha]:
                alerts.append('SHA256-G1: ' + filename)
    if args.wave:
        check_wave(args, report)
    else:
        report['limits'].append('wave_not_checked')
    report['reported'] = 'failed' if failed else 'partial' if expected == 2 else 'complete'
    return 1 if alerts else 3 if expected else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('run', type=Path, help='*-run-ID or rapports-ID directory')
    parser.add_argument('--commit', required=True, help='expected full Git commit')
    parser.add_argument('--tree', required=True, help='expected full Git tree')
    parser.add_argument('--wave', type=Path, help='optional directory containing wave.json')
    parser.add_argument('--wave-sha256', help='expected digest from the program index')
    args = parser.parse_args()
    if not all(re.fullmatch(GIT, ref) for ref in (args.commit, args.tree)):
        parser.error('expected full commit and tree (40 lowercase hex digits)')
    if bool(args.wave) != bool(args.wave_sha256) or (args.wave and not re.fullmatch('[a-f0-9]{64}', args.wave_sha256)):
        parser.error('provide --wave and --wave-sha256 together')
    report = {'commit': args.commit, 'tree': args.tree, 'alerts': [], 'limits': ['consistency_only']}
    try:
        code = verify(args, report)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError, OverflowError, RecursionError) as exc:
        code = 2
        detail = type(exc).__name__
        if isinstance(exc, OSError) and exc.filename:
            detail += ': ' + Path(exc.filename).name
        elif type(exc) is ValueError and str(exc) in ('plan', 'layout', 'link', 'unsafe path', 'duplicate key'):
            detail += ': ' + str(exc)
        report['alerts'].append('unreadable or unsupported: ' + detail)
    report['result'] = ('consistent', 'discrepancy', 'inconclusive', 'failed_or_partial')[code]
    print(json.dumps(report, ensure_ascii=True))
    return code


if __name__ == '__main__':
    sys.exit(main())
