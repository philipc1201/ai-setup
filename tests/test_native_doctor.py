import json
from pathlib import Path
from unittest.mock import patch

from test_native import Fixture
from native.deploy import doctor, reset_plan, tree_hash
from native.transaction import apply_plan, sha


class DoctorTests(Fixture):
    def manifest_path(self, home):
        path = home / '.ai-dev-workflow/native-v4-managed.json'
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def test_missing_empty_and_malformed_manifests_fail_closed(self):
        for case in ('missing', 'empty', 'malformed'):
            with self.subTest(case=case):
                home = self.scope / case
                path = self.manifest_path(home)
                if case == 'empty':
                    path.write_text(json.dumps({'schema': 4, 'files': {}, 'retired': []}))
                elif case == 'malformed':
                    path.write_text('{not json')
                result = doctor(home)
                self.assertEqual(result['installation'], 'NEEDS_ATTENTION')
                self.assertEqual(result['checked_files'], 0)
                self.assertTrue(result['manifest_errors'])

    def test_json_nonobjects_and_wrong_schema_fail_closed(self):
        for case, body, error in (
            ('list', [], 'manifest_not_object'),
            ('null', None, 'manifest_not_object'),
            ('string', 'not a manifest', 'manifest_not_object'),
            ('wrong-schema', {'schema': 3, 'files': {'x': {'sha256': '0' * 64}}, 'retired': []}, 'schema_not_4'),
        ):
            with self.subTest(case=case):
                home = self.scope / case
                path = self.manifest_path(home)
                path.write_text(json.dumps(body))
                with patch('native.deploy.file_hash', side_effect=AssertionError('must not read invalid manifest targets')):
                    result = doctor(home)
                self.assertEqual(result['installation'], 'NEEDS_ATTENTION')
                self.assertEqual(result['checked_files'], 0)
                self.assertIn(error, result['manifest_errors'])

    def test_invalid_or_outside_records_fail_without_reading_them(self):
        home = self.scope / 'home'
        outside = self.root / 'outside.txt'
        outside.write_bytes(b'private')
        path = self.manifest_path(home)
        path.write_text(json.dumps({
            'schema': 4,
            'files': {str(outside): {'sha256': sha(outside.read_bytes())}},
            'retired': [],
        }))
        with patch('native.deploy.file_hash', side_effect=AssertionError('must not read outside scope')):
            result = doctor(home)
        self.assertEqual(result['installation'], 'NEEDS_ATTENTION')
        self.assertEqual(result['checked_files'], 0)
        self.assertIn('file_path_outside_home', result['manifest_errors'])

    def test_invalid_file_and_retired_records_block_all_target_reads(self):
        for case, retired, error in (
            ('bad-file-record', [], 'file_record_invalid'),
            ('bad-retired-type', 'not-a-list', 'retired_not_list'),
            ('bad-retired-path', [123], 'retired_path_invalid'),
        ):
            with self.subTest(case=case):
                home = self.scope / case
                target = home / 'safe.txt'
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(b'managed')
                path = self.manifest_path(home)
                files = {str(target): {'sha256': 'not-a-hash' if case == 'bad-file-record' else sha(target.read_bytes())}}
                path.write_text(json.dumps({'schema': 4, 'files': files, 'retired': retired}))
                with patch('native.deploy.file_hash', side_effect=AssertionError('must not read any target')):
                    result = doctor(home)
                self.assertEqual(result['installation'], 'NEEDS_ATTENTION')
                self.assertEqual(result['checked_files'], 0)
                self.assertIn(error, result['manifest_errors'])

    def test_valid_generated_deployment_passes_and_reports_drift(self):
        source = Path(__file__).resolve().parents[1]
        home = self.scope / 'home'
        state = home / '.ai-dev-workflow'
        policy = json.loads((source / 'config/native-policy.json').read_text())
        records = {}
        for skill_id in policy['global_methods']:
            folder = state / 'catalog' / skill_id
            folder.mkdir(parents=True)
            (folder / 'SKILL.md').write_text('---\nname: ' + skill_id + '\n---\nSynthetic audited fixture.\n')
            evidence = state / (skill_id + '-review.json')
            evidence.write_text('{}')
            records[skill_id] = {
                'identity': 'VERIFIED', 'scripts_review': 'REVIEWED',
                'repo': 'https://example.invalid/test', 'commit': 'a' * 40,
                'license': 'RECOGNIZED_UPSTREAM_FILE', 'tree_hash': tree_hash(folder),
                'review_evidence': str(evidence), 'review_evidence_sha256': sha(evidence.read_bytes()),
            }
        (state / 'catalog-state.json').write_text(json.dumps(records))
        preview = reset_plan(source, home)
        apply_plan(preview, state / '.local-backups', preview['digest'])
        self.assertEqual(doctor(home)['installation'], 'PASS')
        target = home / '.codex/AGENTS.md'
        target.write_text('changed')
        result = doctor(home)
        self.assertEqual(result['installation'], 'NEEDS_ATTENTION')
        self.assertIn(str(target), result['drift'])
