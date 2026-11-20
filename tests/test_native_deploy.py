import json
import tomllib
from pathlib import Path
from test_native import Fixture
from native.deploy import patch_toml, retire_owned, checked_catalog, role_files, reset_plan, tree_hash, doctor, activation_plan, invocation_metadata, explicit_visibility
from native.transaction import Conflict, sha, apply_plan


class DeploymentTests(Fixture):
    def test_toml_edit_preserves_unrelated_settings_and_user_effort(self):
        before = 'model="gpt-6-astra"\nmodel_reasoning_effort="max"\n[features]\nmulti_agent=true\n[mcp_servers.example]\nurl="https://example.invalid"\n'
        after = patch_toml(before, 'memories', {'use_memories': False})
        parsed = tomllib.loads(after)
        self.assertEqual(parsed['memories']['use_memories'], False)
        self.assertEqual(parsed['model_reasoning_effort'], 'max')
        self.assertEqual(parsed['mcp_servers'], tomllib.loads(before)['mcp_servers'])
        self.assertEqual(patch_toml(after, 'memories', {'use_memories': False}), after)

    def test_retire_refuses_unowned_or_changed_file(self):
        changes = {}
        with self.assertRaises(Conflict):
            retire_owned(self.path, {}, changes)
        with self.assertRaises(Conflict):
            retire_owned(self.path, {str(self.path): {'sha256': sha(b'different')}}, changes)
        retire_owned(self.path, {str(self.path): {'sha256': sha(self.path.read_bytes())}}, changes)
        self.assertIsNone(changes[self.path])

    def test_catalog_never_activates_unreviewed_or_prohibited_source(self):
        state = self.scope / 'state'
        state.mkdir()
        (state / 'catalog-state.json').write_text(json.dumps({'bad': {'identity': 'VERIFIED', 'scripts_review': 'NOT_REVIEWED'}}))
        with self.assertRaises(Conflict):
            checked_catalog(state, 'bad', [])
        with self.assertRaises(Conflict):
            checked_catalog(state, 'bad', ['bad'])

    def test_role_permissions_and_effort_parse(self):
        policy = json.loads((Path(__file__).resolve().parents[1] / 'config/native-policy.json').read_text())
        generated = role_files(self.scope, policy)
        codex = {p.name: tomllib.loads(b.decode()) for p, b in generated.items() if p.suffix == '.toml'}
        self.assertEqual(len(codex), 3)
        self.assertEqual(codex['pw-reviewer.toml']['sandbox_mode'], 'read-only')
        self.assertEqual(codex['pw-worker.toml']['sandbox_mode'], 'workspace-write')
        self.assertEqual(codex['pw-reviewer.toml']['model'], 'gpt-6-astra')
        self.assertEqual(codex['pw-worker.toml']['model'], 'gpt-6-luna')
        self.assertEqual(codex['pw-worker.toml']['model_reasoning_effort'], 'high')
        self.assertEqual(codex['pw-reviewer.toml']['model_reasoning_effort'], 'high')
        policy['roles']['worker']['effort'] = 'low'
        with self.assertRaises(Conflict):
            role_files(self.scope, policy)

    def test_medium_worker_is_generated_without_lowering_reviewer(self):
        policy = json.loads((Path(__file__).resolve().parents[1] / 'config/native-policy.json').read_text())
        policy['roles']['worker']['effort'] = 'medium'
        policy['roles']['worker']['effort_by_platform'] = {'codex': 'medium'}
        policy['roles']['reviewer']['effort'] = 'high'
        generated = role_files(self.scope, policy)
        worker = tomllib.loads(generated[self.scope / '.codex/agents/pw-worker.toml'].decode())
        reviewer = tomllib.loads(generated[self.scope / '.codex/agents/pw-reviewer.toml'].decode())
        self.assertEqual(worker['model_reasoning_effort'], 'medium')
        self.assertEqual(worker['sandbox_mode'], 'workspace-write')
        self.assertEqual(reviewer['model_reasoning_effort'], 'high')
        self.assertEqual(reviewer['sandbox_mode'], 'read-only')
        self.assertIn('effort: medium\n', generated[self.scope / '.claude/agents/pw-worker.md'].decode())

    def test_reviewer_cannot_inherit_medium_worker_effort(self):
        policy = json.loads((Path(__file__).resolve().parents[1] / 'config/native-policy.json').read_text())
        policy['roles']['reviewer']['effort'] = 'medium'
        with self.assertRaises(Conflict):
            role_files(self.scope, policy)

    def test_complete_deployment_is_repeatable_and_keeps_unknown_files(self):
        source = Path(__file__).resolve().parents[1]
        policy = json.loads((source / 'config/native-policy.json').read_text())
        home = self.scope / 'home'
        state = home / '.ai-dev-workflow'
        records = {}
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
        unknown = home / 'personal.txt'
        unknown.write_bytes(b'untouched')
        claude_settings = home / '.claude/settings.json'
        claude_settings.parent.mkdir(parents=True)
        claude_settings.write_text(json.dumps({'model': 'claude-opus-5', 'effortLevel': 'max', 'personalPreference': 'keep', 'skillOverrides': {'unrelated': 'name-only'}}))
        codex_settings = home / '.codex/config.toml'
        codex_settings.parent.mkdir(parents=True)
        codex_settings.write_text('model="gpt-6-sol"\nmodel_reasoning_effort="xhigh"\n[agents]\ndefault_subagent_model="gpt-6-astra"\ndefault_subagent_reasoning_effort="medium"\nmax_threads=4\n[mcp_servers.personal]\nurl="https://example.invalid/keep"\n')
        preview = reset_plan(source, home)
        self.assertFalse((home / '.codex/AGENTS.md').exists())
        apply_plan(preview, state / '.local-backups', preview['digest'])
        self.assertEqual(doctor(home)['installation'], 'PASS')
        # Cursor is retired; fresh synchronization must not recreate its files.
        self.assertFalse((home / '.cursor').exists())
        self.assertFalse((state / 'CURSOR-USER-RULE.txt').exists())
        observed_codex = tomllib.loads(codex_settings.read_text())
        self.assertEqual(observed_codex['model'], 'gpt-6-sol')
        self.assertEqual(observed_codex['model_reasoning_effort'], 'xhigh')
        self.assertEqual(observed_codex['agents']['default_subagent_model'], 'gpt-6-luna')
        self.assertEqual(observed_codex['agents']['default_subagent_reasoning_effort'], 'high')
        self.assertEqual(observed_codex['agents']['max_threads'], 4)
        self.assertEqual(observed_codex['mcp_servers']['personal']['url'], 'https://example.invalid/keep')
        observed_claude = json.loads(claude_settings.read_text())
        self.assertEqual(observed_claude['effortLevel'], 'max')
        self.assertEqual(observed_claude['personalPreference'], 'keep')
        self.assertEqual(observed_claude['model'], 'claude-opus-5')
        self.assertEqual(observed_claude['skillOverrides']['unrelated'], 'name-only')
        for ident in policy.get('explicit_only_methods', []):
            self.assertEqual(observed_claude['skillOverrides'][ident], 'user-invocable-only')
            upstream_body = (state / 'catalog' / ident / 'SKILL.md').read_bytes()
            for prefix in ('.agents/skills', '.claude/skills'):
                installed = home / prefix / ident
                self.assertEqual((installed / 'SKILL.md').read_bytes(), upstream_body)
                self.assertEqual((installed / 'agents/openai.yaml').read_bytes(),
                                 (source / 'templates/skill-invocation' / ident / 'openai.yaml').read_bytes())
        repeat = reset_plan(source, home)
        self.assertEqual(repeat['operations'], [])
        self.assertEqual(unknown.read_bytes(), b'untouched')
        # A deliberate stronger user setting survives subsequent maintenance.
        observed_claude['skillOverrides']['grilling'] = 'off'
        claude_settings.write_text(json.dumps(observed_claude))
        next_preview = reset_plan(source, home)
        apply_plan(next_preview, state / '.local-backups', next_preview['digest'])
        self.assertEqual(json.loads(claude_settings.read_text())['skillOverrides']['grilling'], 'off')
        self.assertEqual(reset_plan(source, home)['operations'], [])
        # Return to manual-only for the ordinary project activation case.
        observed_claude['skillOverrides']['grilling'] = 'user-invocable-only'
        claude_settings.write_text(json.dumps(observed_claude))
        project = self.scope / 'project'
        local_settings = project / '.claude/settings.local.json'
        local_settings.parent.mkdir(parents=True)
        local_settings.write_text(json.dumps({'personal': 'keep', 'skillOverrides': {'other': 'name-only'}}))
        install = activation_plan(source, home, project, 'grilling')
        apply_plan(install, state / '.local-backups', install['digest'])
        for prefix in ('.agents/skills', '.claude/skills'):
            self.assertEqual((project / prefix / 'grilling/SKILL.md').read_bytes(),
                             (state / 'catalog/grilling/SKILL.md').read_bytes())
            self.assertEqual((project / prefix / 'grilling/agents/openai.yaml').read_bytes(),
                             (source / 'templates/skill-invocation/grilling/openai.yaml').read_bytes())
        local = json.loads(local_settings.read_text())
        self.assertEqual(local['personal'], 'keep')
        self.assertEqual(local['skillOverrides'], {'other': 'name-only', 'grilling': 'user-invocable-only'})
        self.assertEqual(activation_plan(source, home, project, 'grilling')['operations'], [])
        local['skillOverrides']['grilling'] = 'off'
        local_settings.write_text(json.dumps(local, ensure_ascii=False, indent=2) + '\n')
        self.assertEqual(activation_plan(source, home, project, 'grilling')['operations'], [])
        for layer in ('user', 'project'):
            with self.subTest(disabled_layer=layer):
                disabled_project = self.scope / ('disabled-' + layer)
                project_settings = disabled_project / '.claude/settings.json'
                project_settings.parent.mkdir(parents=True)
                user = json.loads(claude_settings.read_text())
                user['skillOverrides']['grilling'] = 'off' if layer == 'user' else 'user-invocable-only'
                claude_settings.write_text(json.dumps(user))
                project_settings.write_text(json.dumps({'skillOverrides': {'grilling': 'off'}} if layer == 'project' else {}))
                original_user = claude_settings.read_bytes()
                original_project = project_settings.read_bytes()
                disabled_install = activation_plan(source, home, disabled_project, 'grilling')
                apply_plan(disabled_install, state / '.local-backups', disabled_install['digest'])
                projected = json.loads((disabled_project / '.claude/settings.local.json').read_text())
                self.assertNotIn('grilling', projected.get('skillOverrides', {}))
                self.assertEqual(claude_settings.read_bytes(), original_user)
                self.assertEqual(project_settings.read_bytes(), original_project)
                self.assertEqual(activation_plan(source, home, disabled_project, 'grilling')['operations'], [])
        (project / '.agents/skills/grilling/agents/openai.yaml').write_text('personal metadata')
        with self.assertRaises(Conflict):
            activation_plan(source, home, project, 'grilling')

    def test_explicit_policy_rejects_missing_metadata_and_preserves_disabled_skills(self):
        source = self.scope / 'source'
        source.mkdir()
        policy = {'global_methods': ['grilling'], 'explicit_only_methods': ['grilling']}
        with self.assertRaises(Conflict):
            invocation_metadata(source, policy, 'grilling')
        policy['global_methods'] = []
        with self.assertRaises(Conflict):
            invocation_metadata(source, policy, 'grilling')
        self.assertIsNone(invocation_metadata(source, policy, 'unrelated'))
        data = {'model': 'chosen', 'skillOverrides': {'grilling': 'off', 'other': 'name-only'}}
        explicit_visibility(data, 'grilling')
        self.assertEqual(data, {'model': 'chosen', 'skillOverrides': {'grilling': 'off', 'other': 'name-only'}})
        with self.assertRaises(Conflict):
            explicit_visibility({'skillOverrides': []}, 'grilling')
        inherited_off = {'skillOverrides': {'grilling': 'off'}}
        local = {'other': 'keep'}
        explicit_visibility(local, 'grilling', (inherited_off,))
        self.assertEqual(local, {'other': 'keep'})
        # An existing intentional higher-precedence choice remains authoritative.
        local = {'skillOverrides': {'grilling': 'user-invocable-only'}}
        explicit_visibility(local, 'grilling', (inherited_off,))
        self.assertEqual(local['skillOverrides']['grilling'], 'user-invocable-only')

    def test_retired_command_cannot_resurrect_control_kit(self):
        import subprocess
        import sys
        source = Path(__file__).resolve().parents[1]
        result = subprocess.run([sys.executable, str(source / 'workflow.py'), '--home', str(self.scope), 'activate-core'], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.scope / '.agents').exists())
