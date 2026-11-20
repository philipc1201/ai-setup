"""Regression coverage for the agreed GPT-6 / Claude native routing."""
import copy
import json
import tomllib
from pathlib import Path

from test_native import Fixture
from native.deploy import role_files, patch_toml
from native.transaction import Conflict


def approved_policy():
    return {'roles': {
        'worker': {'codex': 'gpt-6-luna', 'claude': 'claude-sonnet-5-5',
                   'effort': 'medium',
                   'effort_by_platform': {'codex': 'high'}},
        'worker-sol': {'kind': 'worker', 'platforms': ['codex'],
                       'codex': 'gpt-6.1-sol', 'effort': 'medium'},
        'reviewer': {'codex': 'gpt-6-astra', 'claude': 'inherit',
                     'effort': 'high'},
        'worker-opus': {'kind': 'worker', 'platforms': ['claude'],
                        'claude': 'claude-opus-5-5', 'effort': 'high'},
    }}


class ModelRoutingTests(Fixture):
    def test_agents_patch_accepts_commented_headers_and_quoted_keys(self):
        for header, key in (('[agents] # personal controls', '"default_subagent_model"'),
                            ('[ "agents" ] # keep comment with ]', "'default_subagent_model'")):
            with self.subTest(header=header):
                before = 'model="gpt-6-sol"\n' + header + '\n' + key + '="gpt-6-astra"\nmax_threads=4\n[mcp_servers.personal]\nurl="https://example.invalid/keep"\n'
                values = {'default_subagent_model': 'gpt-6-luna', 'default_subagent_reasoning_effort': 'high'}
                after = patch_toml(before, 'agents', values)
                parsed = tomllib.loads(after)
                self.assertEqual(parsed['agents']['default_subagent_model'], 'gpt-6-luna')
                self.assertEqual(parsed['agents']['max_threads'], 4)
                self.assertEqual(parsed['model'], 'gpt-6-sol')
                self.assertEqual(parsed['mcp_servers'], tomllib.loads(before)['mcp_servers'])
                self.assertIn(header, after)
                self.assertEqual(patch_toml(after, 'agents', values), after)

    def test_native_routes_keep_platform_models_efforts_and_permissions(self):
        files = role_files(self.scope, approved_policy())
        codex = lambda name: tomllib.loads(files[self.scope / '.codex/agents' / name].decode())
        self.assertEqual(codex('pw-worker.toml')['model'], 'gpt-6-luna')
        self.assertEqual(codex('pw-worker.toml')['model_reasoning_effort'], 'high')
        self.assertEqual(codex('pw-worker-sol.toml')['model'], 'gpt-6.1-sol')
        self.assertEqual(codex('pw-worker-sol.toml')['model_reasoning_effort'], 'medium')
        self.assertEqual(codex('pw-worker-sol.toml')['sandbox_mode'], 'workspace-write')
        self.assertEqual(codex('pw-reviewer.toml')['sandbox_mode'], 'read-only')
        self.assertEqual(codex('pw-reviewer.toml')['model'], 'gpt-6-astra')
        claude = files[self.scope / '.claude/agents/pw-worker.md'].decode()
        self.assertIn('model: claude-sonnet-5-5\n', claude)
        self.assertIn('effort: medium\n', claude)
        self.assertIn('model: inherit\n', files[self.scope / '.claude/agents/pw-reviewer.md'].decode())
        self.assertNotIn(self.scope / '.claude/agents/pw-worker-sol.md', files)
        self.assertNotIn(self.scope / '.cursor/agents/pw-worker-sol.md', files)
        self.assertFalse(any('.cursor' in path.parts for path in files))
        opus = files[self.scope / '.claude/agents/pw-worker-opus.md'].decode()
        self.assertIn('name: pw-worker-opus\n', opus)
        self.assertIn('model: claude-opus-5-5\n', opus)
        self.assertIn('effort: high\n', opus)
        self.assertIn('tools: Read, Glob, Grep, Edit, Write, Bash\n', opus)
        self.assertNotIn('Not for architecture or important implementation', opus)
        self.assertNotIn(self.scope / '.codex/agents/pw-worker-opus.toml', files)
        self.assertEqual(len(files), 6)

    def test_claude_worker_models_are_bound_to_their_own_role(self):
        # The ordinary worker must not silently become Opus, and the Opus
        # worker must not silently fall back to Sonnet or run below high.
        cases = [
            lambda p: p['roles']['worker'].update(claude='claude-opus-5-5'),
            lambda p: p['roles']['worker-opus'].update(claude='claude-sonnet-5-5'),
            lambda p: p['roles']['worker-opus'].update(claude='claude-fable-5-1'),
            lambda p: p['roles']['worker-opus'].update(effort='medium'),
            lambda p: p['roles']['worker-opus'].update(platforms=['codex', 'claude'], codex='gpt-6-luna'),
        ]
        for modify in cases:
            policy = copy.deepcopy(approved_policy())
            modify(policy)
            with self.assertRaises(Conflict):
                role_files(self.scope, policy)

    def test_new_dispatch_rejects_old_or_unapproved_model_routes(self):
        for model in ('gpt-5.6-terra', 'gpt-5.6-luna', 'gpt-5.6-sol', 'gpt-5.5',
                      'gpt-6-sol', 'gpt-6-luna-custom', 'claude-mythos-5-1'):
            with self.subTest(model=model):
                policy = approved_policy()
                policy['roles']['worker']['codex'] = model
                with self.assertRaises(Conflict):
                    role_files(self.scope, policy)

    def test_invalid_effort_never_silently_falls_back(self):
        for role, platform, value in (('worker', 'codex', 'low'),
                                     ('worker', 'codex', 'ultra'),
                                     ('worker', 'claude', 'ultra'),
                                     ('reviewer', 'codex', 'medium')):
            with self.subTest(role=role, platform=platform, value=value):
                policy = approved_policy()
                policy['roles'][role].setdefault('effort_by_platform', {})[platform] = value
                with self.assertRaises(Conflict):
                    role_files(self.scope, policy)

    def test_malformed_scope_or_model_cannot_create_unexpected_agents(self):
        modifications = [
            lambda p: p['roles']['worker-sol'].update(platforms=['codxe']),
            lambda p: p['roles']['worker-sol'].update(platforms=[]),
            lambda p: p['roles']['worker-sol'].update(kind='lead'),
            lambda p: p['roles']['worker'].update(effort_by_platform={'claudee': 'high'}),
            lambda p: p['roles']['worker'].update(cursor='gpt-6-luna'),
            lambda p: p['roles'].update({'../outside': p['roles']['worker']}),
        ]
        for modify in modifications:
            policy = copy.deepcopy(approved_policy())
            modify(policy)
            with self.assertRaises(Conflict):
                role_files(self.scope, policy)

    def test_packaged_routes_match_the_actual_projection_source(self):
        source = Path(__file__).resolve().parents[1]
        native = json.loads((source / 'config/native-policy.json').read_text())
        mirror = json.loads((source / 'config/roles.json').read_text())
        self.assertEqual(mirror['profiles'], native['roles'])
        self.assertEqual(native['roles']['worker']['codex'], 'gpt-6-luna')
        self.assertEqual(native['roles']['worker-sol']['codex'], 'gpt-6.1-sol')
        self.assertEqual(native['roles']['worker-opus']['claude'], 'claude-opus-5-5')
        self.assertEqual(native['roles']['worker-opus']['effort'], 'high')

    def test_superseded_claude_worker_cannot_be_silent_fallback(self):
        policy = approved_policy()
        policy['roles']['worker']['claude'] = 'claude-sonnet-5'
        with self.assertRaises(Conflict):
            role_files(self.scope, policy)

    def test_cross_platform_routes_match_native_worker_roles(self):
        source = Path(__file__).resolve().parents[1]
        native = json.loads((source / 'config/native-policy.json').read_text())
        accounts = json.loads((source / 'config/account-plan.json').read_text())
        routes = native['delegation']['starting_platforms']
        self.assertEqual(accounts['dispatch']['starting_platforms'], routes)
        self.assertEqual(routes['claude']['native_worker'], native['roles']['worker']['claude'])
        self.assertEqual(routes['codex']['optional_external_worker'], native['roles']['worker']['claude'])
        self.assertEqual(routes['codex']['complex_native_worker'], native['roles']['worker-sol']['codex'])
        self.assertEqual(routes['codex']['native_worker'], native['roles']['worker']['codex'])
        self.assertEqual(routes['claude']['optional_external_worker'], native['roles']['worker']['codex'])
        self.assertEqual(routes['claude']['main_native_worker'], native['roles']['worker-opus']['claude'])
