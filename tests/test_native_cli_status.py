"""Exit-status regression coverage for the maintenance CLI."""
import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path

from test_native import Fixture


SOURCE = Path(__file__).resolve().parents[1]
WORKFLOW = SOURCE / 'workflow.py'


class DoctorExitStatusTests(Fixture):
    def run_doctor(self, home):
        return subprocess.run(
            [sys.executable, '-B', '-X', 'utf8', str(WORKFLOW), '--home', str(home), 'doctor'],
            capture_output=True,
            text=True,
            encoding='utf-8',
        )

    def write_manifest(self, home, files):
        state = home / '.ai-dev-workflow'
        state.mkdir(parents=True)
        (state / 'native-v4-managed.json').write_text(json.dumps({
            'schema': 4,
            'files': {str(path): {'sha256': digest} for path, digest in files.items()},
            'retired': [],
        }), encoding='utf-8')

    def test_doctor_drift_returns_two_and_keeps_json_report(self):
        home = self.scope / 'home'
        home.mkdir()
        managed = home / 'managed.txt'
        managed.write_text('changed', encoding='utf-8')
        self.write_manifest(home, {managed: '0' * 64})

        result = self.run_doctor(home)

        self.assertEqual(result.returncode, 2)
        report = json.loads(result.stdout)
        self.assertEqual(report['installation'], 'NEEDS_ATTENTION')
        self.assertEqual(report['drift'], [str(managed)])

    def test_doctor_valid_nonempty_manifest_returns_zero(self):
        home = self.scope / 'home'
        home.mkdir()
        managed = home / 'managed.txt'
        data = b'unchanged\n'
        managed.write_bytes(data)
        self.write_manifest(home, {managed: hashlib.sha256(data).hexdigest()})

        result = self.run_doctor(home)

        self.assertEqual(result.returncode, 0)
        report = json.loads(result.stdout)
        self.assertEqual(report['installation'], 'PASS')
        self.assertEqual(report['checked_files'], 1)


if __name__ == '__main__':
    unittest.main()
