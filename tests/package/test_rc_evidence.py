"""Black-box tests on synthetic archives, without external tools or live projects."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / 'package/rc-coordinate-development/scripts/rc_evidence.py'
COMMIT, TREE = 'a' * 40, 'b' * 40
RUN = '20261201T150000Z-abcdef01'
PLAN = """doctor npm-ci build unit-tests tooling-guards db-fresh db-tests media-decode
s1-identity s1-s2-integration db-upgrade s5-media-decode s5-browser s5-secret-scan
processes android android-release s3-live-raccord live-secret-scan live-media-decode
bench-markers cross-verdicts""".split()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, obj):
    path.write_text(json.dumps(obj), encoding='utf-8')


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.steps = [dict(id=k, status='passed', seconds=1.5, observed='ok') for k in PLAN]
        self.steps[3]['observed'] = 'vitest unit : 1 réussis / 1, 0 ignoré'
        self.summary = dict(run=RUN, revision=COMMIT, tree=TREE, workingTreeDirty=False, steps=self.steps)
        self.unit = dict(success=True, numTotalTests=1, numPassedTests=1, numFailedTests=0,
                         numPendingTests=0, numTodoTests=0, numTotalTestSuites=1, numPassedTestSuites=1,
                         numFailedTestSuites=0, numPendingTestSuites=0,
                         testResults=[dict(status='passed', assertionResults=[dict(status='passed')])])
        self.build()

    def build(self, code=0, compact=False):
        prefix = '' if compact else 'controle-aaaaaaa-essai1-'
        self.run_dir = self.root / (('rapports-' if compact else prefix + 'run-') + RUN)
        self.run_dir.mkdir(exist_ok=True)
        self.console = self.root / (prefix + 'console.log')
        self.state = self.root / (prefix + 'etat.txt')
        self.native = self.run_dir / 'check-summary.json'
        self.double = self.root / 'check-summary-aaaaaaa-essai1.json'
        self.tests = self.run_dir / 'vitest-unit.json'
        write(self.tests, self.unit)
        write(self.native, self.summary)
        counts = [sum(s['status'] == v for s in self.steps) for v in ('passed', 'failed', 'not-run')]
        lines = [f"[{s['status']}] {s['id']} (1,5s) {s['observed']}" for s in self.steps]
        selection = ' ; sélection -Only build' if code == 2 else ''
        suffix = selection + ', partielle' if selection else ''
        lines.append(f'[check] révision {COMMIT} : {counts[0]} réussies, {counts[1]} en échec, '
                     f'{counts[2]} non exécutées{suffix}')
        self.console.write_text('\n'.join(lines), encoding='utf-8')
        pointer = dict(run=RUN, revision=COMMIT)
        if compact:
            latest = self.root / 'latest.json'
            write(latest, pointer)
            self.state.write_text(f'début T commit={COMMIT} arbre={TREE} racine=x\n'
                                  f'fin T code={code} HEAD={COMMIT} status= ports occupés=0 pg=0', encoding='utf-8')
            (self.root / 'SHA256-G1.txt').write_text(''.join(
                f'{sha(f)}  {f.relative_to(self.root).as_posix()}\n'
                for f in (self.native, self.tests, self.console, self.state, latest)), encoding='utf-8')
        else:
            write(self.double, self.summary)
            self.state.write_text(f'debut T ; commit {COMMIT}{selection}\n'
                                  f'fin T code {code} ; tête après : {COMMIT} ; status du checkout après : 0 ligne(s)\n'
                                  f'pointeur du résumé : {json.dumps(pointer)}\n'
                                  f'copie des rapports {RUN} : 2 fichier(s) copié(s) sur 2', encoding='utf-8')

    def check(self, expected, *options, commit=COMMIT, tree=TREE):
        p = subprocess.run([sys.executable, '-I', '-S', '-B', SCRIPT, self.run_dir,
                            '--commit', commit, '--tree', tree, *options], capture_output=True)
        self.assertEqual(p.returncode, expected, (p.stdout, p.stderr))
        doc = json.loads(p.stdout)
        self.assertEqual(doc['result'], ('consistent', 'discrepancy', 'inconclusive', 'failed_or_partial')[expected])
        self.assertIn('consistency_only', doc['limits'])
        self.assertNotIn('accepted', doc)
        return doc

    def test_complete_read_only(self):
        def snapshot():
            return {p: sha(p) for p in self.root.rglob('*') if p.is_file()}
        before = snapshot()
        doc = self.check(0)
        self.assertEqual(doc['unit']['assertions'], 1)
        self.assertEqual(before, snapshot())
        self.assertIn('wave_not_checked', doc['limits'])

    def test_independent_git_identity(self):
        self.check(1, commit='c' * 40)
        self.check(1, tree='d' * 40)
        self.summary['workingTreeDirty'] = True
        self.build()
        self.check(1)

    def test_two_documentary_anomalies(self):
        write(self.double, dict(self.summary, tree='c' * 40))
        self.console.write_text(self.console.read_text(encoding='utf-8').replace('build (1,5s)', 'build (8,5s)'),
                                encoding='utf-8')
        doc = self.check(1)
        self.assertIn('duplicate: tree', doc['alerts'])
        self.assertTrue(any('build' in a and '8,5' in a for a in doc['alerts']))

    def test_missing_corrupt_or_ambiguous(self):
        self.double.unlink()
        self.check(2)
        for raw in (b'{', b'{"run":1,"run":2}', b'[]', b'\xff'):
            self.native.write_bytes(raw)
            self.check(2)

    def test_failed_is_not_success(self):
        self.steps[-1]['status'] = 'failed'
        self.build(1)
        self.assertEqual(self.check(3)['failed_steps'], ['cross-verdicts'])
        self.build(0)
        self.check(1)

    def test_partial_never_complete(self):
        self.summary.update(partial=True, selection=dict(requested='-Only build', retained=self.steps[:3]))
        for s in self.steps[3:]:
            s['status'] = 'not-run'
        self.build(2)
        self.assertEqual(self.check(3)['reported'], 'partial')
        self.build(0)
        self.check(1)

    def test_plan_reordered_even_in_both_copies(self):
        self.steps.reverse()
        self.build()
        self.check(2)

    def test_unit_status_and_collection(self):
        write(self.tests, dict(self.unit, numTotalTestSuites=True, numPassedTestSuites=True))
        self.check(1)
        write(self.tests, dict(self.unit, testResults=[]))
        self.check(1)
        self.unit['testResults'][0]['assertionResults'][0]['status'] = 'skipped'
        write(self.tests, self.unit)
        self.check(1)

    def test_ambiguous_state_and_truncated_copy(self):
        initial = self.state.read_text(encoding='utf-8')
        for old, new in [('code 0', 'code 0 code=1'), ('2 fichier(s) copié(s) sur 2', '1 fichier(s) copié(s) sur 1'),
                         ('tête après : ' + COMMIT, 'tête après : ' + TREE), ('debut', 'debut T\ndebut'),
                         ('0 ligne(s)', '0 ligne(s) status=dirty'), (RUN, 'bad')]:
            with self.subTest(new=new):
                self.state.write_text(initial.replace(old, new), encoding='utf-8')
                self.check(1)

    def test_compact_manifest(self):
        self.build(compact=True)
        self.check(0)
        self.tests.write_bytes(self.tests.read_bytes() + b' ')
        self.assertTrue(any('SHA256-G1' in a for a in self.check(1)['alerts']))

    def test_wave_binding_and_escape(self):
        artifact = self.root / 'delivery.md'
        artifact.write_bytes(b'candidate')
        path = self.root / 'wave.json'
        wave = dict(candidate=dict(ref='branch@' + COMMIT, artifact='out', sha256=sha(artifact)),
                    artifacts={'out': artifact.name})
        write(path, wave)
        opts = ('--wave', self.root, '--wave-sha256')
        self.check(0, *opts, sha(path))
        self.check(1, *opts, '0' * 64)
        artifact.write_bytes(b'changed')
        self.check(1, *opts, sha(path))
        wave['artifacts']['out'] = '../delivery.md'
        write(path, wave)
        self.assertIn('unsafe path', str(self.check(2, *opts, sha(path))['alerts']))
        wave['candidate']['ref'] = 'branch@' + TREE
        write(path, wave)
        self.check(1, *opts, sha(path))
