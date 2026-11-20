"""Regression coverage for retiring deployed controllers without losing recovery."""
import json
import subprocess
import sys
from pathlib import Path
from test_native import Fixture
from native.deploy import reset_plan, tree_hash, doctor
from native.transaction import apply_plan, rollback, sha


class MaintenanceTests(Fixture):
    def synthetic_home(self):
        source = Path(__file__).resolve().parents[1]
        home = self.scope / 'home'
        state = home / '.ai-dev-workflow'
        records = {}
        policy = json.loads((source / 'config/native-policy.json').read_text())
        for ident in policy['global_methods']:
            folder = state / 'catalog' / ident
            folder.mkdir(parents=True)
            (folder / 'SKILL.md').write_text('---\nname: ' + ident + '\n---\nSynthetic audited fixture.\n')
            evidence = state / (ident + '-review.json')
            evidence.write_text('{}')
            records[ident] = {'identity': 'VERIFIED', 'scripts_review': 'REVIEWED',
                'repo': 'https://example.invalid/test', 'commit': 'a' * 40,
                'license': 'RECOGNIZED_UPSTREAM_FILE', 'tree_hash': tree_hash(folder),
                'review_evidence': str(evidence), 'review_evidence_sha256': sha(evidence.read_bytes())}
        (state / 'catalog-state.json').write_text(json.dumps(records))
        return source, home, state

    def test_fresh_sync_does_not_install_a_runtime_program_copy(self):
        source, home, state = self.synthetic_home()
        preview = reset_plan(source, home)
        apply_plan(preview, state / '.local-backups', preview['digest'])
        self.assertFalse((state / 'native-helper').exists())
        self.assertFalse((state / 'kit/workflow.py').exists())
        self.assertTrue((state / 'global/AGENTS.md').is_file())
        self.assertTrue((state / 'CATALOG-INDEX.md').is_file())
        self.assertEqual(doctor(home)['installation'], 'PASS')
        self.assertEqual(reset_plan(source, home)['operations'], [])

    def test_old_programs_archive_without_touching_unknown_files_and_can_be_restored(self):
        source, home, state = self.synthetic_home()
        programs = {
            state / 'kit/engine/core.py': b'old controller\r\n',
            state / 'kit/workflow.py': b'old compatibility entry\r\n',
            state / 'native-helper/workflow.py': b'duplicate helper\r\n',
            state / 'native-helper/config/native-policy.json': b'{"old": true}\r\n',
        }
        for path, data in programs.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        unknown = state / 'native-helper/personal-note.txt'
        unknown.write_bytes(b'preserve unknown material')
        legacy = {str(path): {'sha256': sha(data)} for path, data in programs.items() if path.is_relative_to(state / 'kit')}
        current = {str(path): {'sha256': sha(data)} for path, data in programs.items() if path.is_relative_to(state / 'native-helper')}
        (state / 'managed.json').write_text(json.dumps(legacy))
        (state / 'native-v4-managed.json').write_text(json.dumps({'files': current, 'retired': []}))
        preview = reset_plan(source, home)
        result = apply_plan(preview, state / '.local-backups', preview['digest'])
        for path in programs:
            self.assertFalse(path.exists(), str(path))
        self.assertEqual(unknown.read_bytes(), b'preserve unknown material')
        self.assertEqual(doctor(home)['installation'], 'PASS')
        self.assertEqual(reset_plan(source, home)['operations'], [])
        rollback(Path(result['receipt']))
        for path, data in programs.items():
            self.assertEqual(path.read_bytes(), data)
        self.assertEqual(unknown.read_bytes(), b'preserve unknown material')

    def test_retired_daily_commands_cannot_write_project_files(self):
        source = Path(__file__).resolve().parents[1]
        project = self.scope / 'PROJECT.md'
        project.write_bytes(b'approved project facts')
        output = self.scope / 'command-output.json'
        cases = [
            ['init', '--repo', str(self.scope), '--out', str(output)],
            ['handoff', '--repo', str(self.scope), '--out', str(output), '--goal', 'synthetic', '--to', 'synthetic'],
            ['catalog'],
        ]
        for arguments in cases:
            case_output = self.scope / (arguments[0] + '-output.json')
            arguments = [str(case_output) if item == str(output) else item for item in arguments]
            with self.subTest(command=arguments[0]):
                result = subprocess.run([sys.executable, '-B', str(source / 'workflow.py'), '--home', str(self.scope), *arguments], capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(case_output.exists())
                self.assertEqual(project.read_bytes(), b'approved project facts')
                self.assertEqual(self.path.read_bytes(), b'original\r\n')
