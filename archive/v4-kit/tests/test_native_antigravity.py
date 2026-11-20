"""A native Antigravity installation must preserve the audited upstream package."""
import json
from pathlib import Path

from test_native import Fixture
from native.deploy import doctor, reset_plan, tree_hash
from native.transaction import Conflict, apply_plan, sha


class AntigravityProjectionTests(Fixture):
    def test_native_package_is_exact_repeatable_and_preserves_later_edit(self):
        source = Path(__file__).resolve().parents[1]
        home = self.scope / 'home'
        state = home / '.ai-dev-workflow'
        records = {}
        policy = json.loads((source / 'config/native-policy.json').read_text())
        originals = {}
        for skill_id in policy['global_methods']:
            folder = state / 'catalog' / skill_id
            folder.mkdir(parents=True)
            (folder / 'agents').mkdir()
            (folder / 'SKILL.md').write_bytes(b'---\nname: grilling\n---\nSynthetic fixture.\n')
            (folder / 'agents/openai.yaml').write_bytes(b'interface:\n  display_name: Original\n')
            (folder / 'LICENSE').write_bytes(b'Synthetic license fixture\n')
            originals[skill_id] = {p.relative_to(folder): p.read_bytes() for p in folder.rglob('*') if p.is_file()}
            evidence = state / (skill_id + '-review.json')
            evidence.write_bytes(b'{}')
            records[skill_id] = {
                'identity': 'VERIFIED', 'scripts_review': 'REVIEWED',
                'repo': 'https://example.invalid/test', 'commit': 'a' * 40,
                'license': 'RECOGNIZED_UPSTREAM_FILE', 'tree_hash': tree_hash(folder),
                'review_evidence': str(evidence), 'review_evidence_sha256': sha(evidence.read_bytes()),
            }
        (state / 'catalog-state.json').write_text(json.dumps(records))
        preview = reset_plan(source, home)
        apply_plan(preview, state / '.local-backups', preview['digest'])
        for skill_id, files in originals.items():
            installed = home / '.gemini/config/skills' / skill_id
            self.assertTrue((installed / 'SKILL.md').is_file())
            self.assertEqual({p.relative_to(installed): p.read_bytes() for p in installed.rglob('*') if p.is_file()}, files)
        self.assertEqual(doctor(home)['installation'], 'PASS')
        self.assertEqual(reset_plan(source, home)['operations'], [])
        target = home / '.gemini/config/skills' / policy['global_methods'][0] / 'SKILL.md'
        target.write_bytes(b'user edit')
        with self.assertRaises(Conflict):
            reset_plan(source, home)
        self.assertEqual(target.read_bytes(), b'user edit')
