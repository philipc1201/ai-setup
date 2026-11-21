"""Checks for sync.py against a throwaway home folder. Run: python -X utf8 -m unittest discover -s tests"""
import re
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import sync  # noqa: E402


class SyncTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.state = self.home / '.ai-dev-workflow'
        # An upstream catalog skill that sync does not own and must leave alone.
        up = self.state / 'catalog' / 'upstream-thing'
        up.mkdir(parents=True)
        (up / 'SKILL.md').write_text('---\nname: upstream-thing\ndescription: >\n  Folded upstream\n  description.\n---\nbody\n', encoding='utf-8')

    def tearDown(self):
        self.tmp.cleanup()

    def test_dry_run_writes_nothing(self):
        changes = sync.run(self.home, apply=False)
        self.assertTrue(changes)
        self.assertFalse((self.home / '.claude').exists())
        self.assertFalse((self.state / 'CATALOG-INDEX.md').exists())

    def test_apply_installs_every_target_and_is_idempotent(self):
        sync.run(self.home, apply=True)
        agreement = (self.state / 'global/AGENTS.md').read_text(encoding='utf-8')
        self.assertEqual(agreement, (self.home / '.codex/AGENTS.md').read_text(encoding='utf-8'))
        self.assertNotIn('{{STATE}}', agreement)
        self.assertIn(self.state.as_posix() + '/CATALOG-INDEX.md', agreement)
        for skill in ('zh-hk-copy', 'release-audit'):
            entry = self.state / 'catalog' / skill / 'SKILL.md'
            self.assertIn(entry.as_posix(), agreement)
            self.assertEqual(entry.read_bytes(), sync.read(ROOT / 'catalog-local' / skill / 'SKILL.md'))
        self.assertEqual((self.home / '.claude/CLAUDE.md').read_text(encoding='utf-8'),
                         '@' + (self.state / 'global/AGENTS.md').as_posix() + '\n')
        for name in ('pw-worker', 'pw-worker-opus', 'pw-reviewer'):
            self.assertTrue((self.home / '.claude/agents' / (name + '.md')).is_file())
        for name in ('pw-worker', 'pw-worker-sol', 'pw-reviewer'):
            self.assertTrue((self.home / '.codex/agents' / (name + '.toml')).is_file())
        for root in ('.claude/skills', '.agents/skills'):
            self.assertTrue((self.home / root / 'grilling/SKILL.md').is_file())
        self.assertFalse((self.state / 'catalog/grilling').exists())
        self.assertTrue((self.state / 'catalog/website-production-flow/SKILL.md').is_file())
        self.assertEqual(sync.run(self.home, apply=True), [])

    def test_grilling_routes_to_the_installed_copy_on_each_platform(self):
        upstream = self.state / 'catalog/grilling/SKILL.md'
        upstream.parent.mkdir()
        upstream.write_text('Upstream reference copy\n', encoding='utf-8')
        sync.run(self.home, apply=True)
        agreement = (self.state / 'global/AGENTS.md').read_text(encoding='utf-8')
        custom = sync.read(ROOT / 'skills/grilling/SKILL.md')
        for directory in ('.agents/skills', '.claude/skills'):
            relative = f'{directory}/grilling/SKILL.md'
            self.assertIn(f'~/{relative}', agreement)
            self.assertEqual((self.home / relative).read_bytes(), custom)
        self.assertEqual(upstream.read_text(encoding='utf-8'), 'Upstream reference copy\n')

    def test_pw_profile_is_read_only_and_preserves_the_global_config(self):
        global_config = self.home / '.codex/config.toml'
        global_config.parent.mkdir()
        original = b'sandbox_mode = "workspace-write"\n'
        global_config.write_bytes(original)
        profile = global_config.with_name('pw.config.toml')
        self.assertIn(('create', profile), sync.run(self.home, apply=False))
        self.assertFalse(profile.exists())
        sync.run(self.home, apply=True)
        self.assertEqual(profile.read_bytes(), sync.read(ROOT / 'profiles/pw.config.toml'))
        self.assertEqual(tomllib.loads(profile.read_text(encoding='utf-8')), {
            'model': 'gpt-6.2-astra', 'model_reasoning_effort': 'high',
            'approval_policy': 'on-request', 'sandbox_mode': 'read-only',
        })
        self.assertEqual(global_config.read_bytes(), original)

    def test_changed_file_is_backed_up_before_replacement(self):
        target = self.home / '.codex/AGENTS.md'
        target.parent.mkdir(parents=True)
        target.write_text('my old agreement', encoding='utf-8')
        sync.run(self.home, apply=True)
        backups = list((self.state / 'backups').glob('sync-*/.codex/AGENTS.md'))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_text(encoding='utf-8'), 'my old agreement')
        self.assertNotEqual(target.read_text(encoding='utf-8'), 'my old agreement')

    def test_index_lists_local_and_upstream_skills_without_restrictions(self):
        sync.run(self.home, apply=True)
        index = (self.state / 'CATALOG-INDEX.md').read_text(encoding='utf-8')
        self.assertIn('[upstream-thing]', index)
        self.assertIn('Folded upstream description.', index)
        self.assertIn('[website-production-flow]', index)
        for word in ('prohibited', 'Placement', 'legacy-reference', 'NOT_REVIEWED'):
            self.assertNotIn(word, index)
        # sync never touches catalog skills it does not own
        self.assertEqual((self.state / 'catalog/upstream-thing/SKILL.md').read_text(encoding='utf-8').count('body'), 1)

    def test_extra_sources_add_named_skills_and_skip_archives(self):
        workshop = self.home / 'workshop/skills'
        for name in ('wanted-skill', 'unlisted-skill'):
            (workshop / name / 'references').mkdir(parents=True)
            (workshop / name / 'SKILL.md').write_text(f'---\nname: {name}\ndescription: From the workshop.\n---\n', encoding='utf-8')
            (workshop / name / 'references/notes.md').write_text('notes', encoding='utf-8')
        (workshop / 'wanted-skill.zip').write_bytes(b'PK')
        (workshop / 'wanted-skill/old.zip').write_bytes(b'PK')
        sources = [{'path': str(workshop), 'skills': ['wanted-skill', 'missing-skill']},
                   {'path': str(self.home / 'not-on-this-machine'), 'skills': ['ghost']}]
        sync.run(self.home, apply=True, sources=sources)
        catalog = self.state / 'catalog'
        self.assertTrue((catalog / 'wanted-skill/SKILL.md').is_file())
        self.assertTrue((catalog / 'wanted-skill/references/notes.md').is_file())
        self.assertFalse((catalog / 'wanted-skill/old.zip').exists())
        self.assertFalse((catalog / 'unlisted-skill').exists())
        self.assertFalse((catalog / 'ghost').exists())
        index = (self.state / 'CATALOG-INDEX.md').read_text(encoding='utf-8')
        self.assertIn('[wanted-skill]', index)
        self.assertIn('From the workshop.', index)
        self.assertEqual(sync.run(self.home, apply=True, sources=sources), [])
        self.assertEqual(sorted(sync.missing_sources(sources)),
                         sorted([str(workshop / 'missing-skill'), str(self.home / 'not-on-this-machine' / 'ghost')]))

    def test_packaged_sources_file_is_well_formed(self):
        for entry in sync.load_sources():
            self.assertTrue(Path(entry['path']).is_absolute())
            self.assertTrue(entry['skills'])

    def test_roles_match_the_three_tier_division(self):
        def claude(name):
            text = (ROOT / 'agents/claude' / (name + '.md')).read_text(encoding='utf-8')
            return dict(line.split(': ', 1) for line in text.split('---')[1].strip().splitlines())
        self.assertEqual(claude('pw-worker')['model'], 'sonnet')
        self.assertEqual(claude('pw-worker-opus')['model'], 'opus')
        self.assertEqual(claude('pw-reviewer')['model'], 'inherit')
        self.assertEqual(claude('pw-reviewer')['tools'], 'Read, Glob, Grep')
        def codex(name):
            return tomllib.loads((ROOT / 'agents/codex' / (name + '.toml')).read_text(encoding='utf-8'))
        self.assertEqual(codex('pw-worker')['model'], 'gpt-6-luna')
        self.assertEqual(codex('pw-worker-sol')['model'], 'gpt-6.2-sol')
        self.assertEqual(codex('pw-reviewer')['model'], 'gpt-6.2-astra')
        # Codex sub-agents inherit the lead's sandbox, and an effort in the role file would override the
        # effort the lead passes, so the role files must carry neither.
        for name in ('pw-worker', 'pw-worker-sol', 'pw-reviewer'):
            self.assertNotIn('sandbox_mode', codex(name))
            self.assertNotIn('model_reasoning_effort', codex(name))
        self.assertIn('read-only by instruction', codex('pw-reviewer')['developer_instructions'])

    def test_agreement_and_grilling_follow_the_no_dash_rule(self):
        for path in (ROOT / 'agreement/AGENTS.md', ROOT / 'skills/grilling/SKILL.md'):
            text = path.read_text(encoding='utf-8')
            body = text.split('---', 2)[2] if text.startswith('---') else text
            body = re.sub(r'^\|[-|]+\|$', '', body, flags=re.M)  # markdown table rule
            self.assertIsNone(re.search(r'[—–]|──| -- ', body), path.name)


if __name__ == '__main__':
    unittest.main()
