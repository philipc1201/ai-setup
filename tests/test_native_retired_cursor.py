"""Cursor retirement must be reversible and must not erase unrelated data."""
import copy
import json
from pathlib import Path

from test_native import Fixture
from native.deploy import reset_plan, role_files, tree_hash, doctor
from native.transaction import Conflict, apply_plan, file_hash, rollback, sha

CURSOR_PATHS = (
    '.cursor/rules/00-philip-global.mdc',
    '.cursor/agents/pw-worker.md',
    '.cursor/agents/pw-reviewer.md',
    '.ai-dev-workflow/CURSOR-USER-RULE.txt',
)


class CursorRetirementTests(Fixture):
    def setup_home(self):
        source = Path(__file__).resolve().parents[1]
        policy = json.loads((source / 'config/native-policy.json').read_text())
        home = self.scope / 'home'
        state = home / '.ai-dev-workflow'
        records = {}
        for ident in policy['global_methods']:
            folder = state / 'catalog' / ident
            folder.mkdir(parents=True)
            (folder / 'SKILL.md').write_bytes(b'Synthetic reviewed fixture.\n')
            evidence = state / (ident + '-review.json')
            evidence.write_bytes(b'{}')
            records[ident] = {'identity':'VERIFIED','scripts_review':'REVIEWED',
                             'repo':'https://example.invalid/test','commit':'a'*40,
                             'license':'RECOGNIZED_UPSTREAM_FILE','tree_hash':tree_hash(folder),
                             'review_evidence':str(evidence),'review_evidence_sha256':file_hash(evidence)}
        (state / 'catalog-state.json').write_text(json.dumps(records))
        return source, policy, home, state

    def add_owned_cursor(self, home, state):
        bodies = {home / name:('Original Cursor file: '+name+'\r\n').encode() for name in CURSOR_PATHS}
        for path, data in bodies.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(data)
        (state / 'native-v4-managed.json').write_text(json.dumps({
            'schema':4,'files':{str(path):{'sha256':sha(data)} for path,data in bodies.items()},'retired':[]}))
        return bodies

    def test_fresh_install_never_creates_cursor_configuration(self):
        source, policy, home, state = self.setup_home()
        roles = role_files(home,policy)
        self.assertEqual(len(roles),6)
        self.assertFalse(any('.cursor' in path.parts for path in roles))
        plan = reset_plan(source,home)
        self.assertFalse(any('.cursor' in Path(op['path']).parts for op in plan['operations']))
        apply_plan(plan,self.backups,plan['digest'])
        self.assertFalse((home / '.cursor').exists())
        self.assertFalse((state / 'CURSOR-USER-RULE.txt').exists())
        self.assertTrue((home / '.claude/agents/pw-worker.md').is_file())
        self.assertTrue((home / '.codex/agents/pw-worker-sol.toml').is_file())
        self.assertTrue((home / '.claude/agents/pw-worker-opus.md').is_file())

    def test_owned_cursor_files_archive_exactly_and_repeat_cannot_recreate(self):
        source, _, home, state = self.setup_home()
        bodies = self.add_owned_cursor(home,state)
        personal = {home / '.cursor/rules/personal.mdc':b'personal rule',
                    home / '.cursor/mcp.json':b'{"synthetic":"preserve"}',
                    home / 'project/.cursor/rules/client.mdc':b'existing project instruction'}
        for path,data in personal.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(data)
        plan = reset_plan(source,home)
        retired = {op['path'] for op in plan['operations'] if op['content_b64'] is None}
        self.assertEqual(retired,{str(path) for path in bodies})
        result = apply_plan(plan,self.backups,plan['digest'])
        receipt = json.loads(Path(result['receipt']).read_text())
        for path,data in bodies.items():
            self.assertFalse(path.exists())
            item = next(op for op in receipt['operations'] if op['path']==str(path))
            self.assertEqual(Path(item['backup']).read_bytes(),data)
        for path,data in personal.items(): self.assertEqual(path.read_bytes(),data)
        deployed = json.loads((state / 'native-v4-managed.json').read_text())
        self.assertTrue({str(path) for path in bodies}.issubset(deployed['retired']))
        self.assertFalse(set(deployed['files']) & {str(path) for path in bodies})
        self.assertEqual(doctor(home)['installation'],'PASS')
        self.assertEqual(reset_plan(source,home)['operations'],[])
        rollback(Path(result['receipt']))
        for path,data in bodies.items(): self.assertEqual(path.read_bytes(),data)
        for path,data in personal.items(): self.assertEqual(path.read_bytes(),data)

    def test_changed_owned_cursor_file_stops_before_any_write(self):
        source, _, home, state = self.setup_home()
        bodies = self.add_owned_cursor(home,state)
        changed = home / '.cursor/agents/pw-worker.md'
        changed.write_bytes(b'new personal customization')
        before = {str(path):file_hash(path) for path in home.rglob('*') if path.is_file()}
        with self.assertRaises(Conflict): reset_plan(source,home)
        after = {str(path):file_hash(path) for path in home.rglob('*') if path.is_file()}
        self.assertEqual(before,after)
        self.assertFalse((home / '.codex/AGENTS.md').exists())

    def test_unowned_file_at_old_cursor_path_is_preserved(self):
        source, _, home, _ = self.setup_home()
        path = home / '.cursor/rules/00-philip-global.mdc'
        path.parent.mkdir(parents=True)
        path.write_bytes(b'unmanaged user rule')
        with self.assertRaises(Conflict): reset_plan(source,home)
        self.assertEqual(path.read_bytes(),b'unmanaged user rule')

    def test_cursor_cannot_be_reintroduced_as_a_role_platform(self):
        _, policy, home, _ = self.setup_home()
        cases = [
            {'cursor':'inherit'},
            {'platforms':['cursor']},
            {'effort_by_platform':{'cursor':'high'}},
        ]
        for change in cases:
            with self.subTest(change=change):
                candidate = copy.deepcopy(policy)
                candidate['roles']['worker'].update(change)
                with self.assertRaises(Conflict): role_files(home,candidate)

    def test_doctor_reports_a_restored_retired_cursor_file(self):
        source, _, home, state = self.setup_home()
        bodies = self.add_owned_cursor(home,state)
        plan = reset_plan(source,home)
        apply_plan(plan,self.backups,plan['digest'])
        path = home / '.cursor/agents/pw-worker.md'
        path.write_bytes(bodies[path])
        report = doctor(home)
        self.assertEqual(report['installation'],'NEEDS_ATTENTION')
        self.assertEqual(report['retired_files_restored'],[str(path)])
