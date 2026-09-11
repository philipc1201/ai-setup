"""Philip 2026-09-11: every fixed-model route runs at effort high or above, dispatched or self, on any platform; medium and below are
refused and must be raised; harder work may go to xhigh/max where the model offers it. Cursor Auto has no effort control and is exempt.
Scratch repos only; no model calls."""
import copy, unittest
from pathlib import Path
from unittest import mock
from engine import gates, install
from engine.core import GateError, plan, roles, read_text
from engine.install import ROOT
from tests.test_control import bundle


def agent(platform, model, effort, role='researcher', permission='read-only'):
    return {'id': 'a-' + effort, 'role': role, 'platform': platform, 'permission': permission, 'model': model, 'effort': effort}


class EffortFloor(unittest.TestCase):
    def draft(self, *agents):
        with mock.patch('tests.test_control.head', return_value='a' * 40): b = bundle(Path.cwd())
        b['agents'] = list(agents); return b

    def test_floor_function_orders_efforts_and_exempts_the_auto_selector(self):
        self.assertIsNone(gates.effort_floor_error('gpt-6-astra', 'high'))
        self.assertIsNone(gates.effort_floor_error('gpt-6-astra', 'xhigh'))
        self.assertIsNone(gates.effort_floor_error('gpt-6-astra', 'max'))
        self.assertIsNone(gates.effort_floor_error('cursor-auto', 'default'))  # Auto: no effort control, never judged
        for eff in ['medium', 'low', 'minimal']:
            self.assertIn('below the effort floor', str(gates.effort_floor_error('claude-sonnet-5', eff)))

    def test_bundle_gate_refuses_medium_on_claude_and_codex_but_not_cursor_auto(self):
        for platform, model in [('claude', 'claude-sonnet-5'), ('claude', 'claude-opus-5'), ('codex', 'gpt-5.6-terra'), ('codex', 'gpt-6-astra')]:
            with self.assertRaisesRegex(GateError, 'below the effort floor'):
                gates.validate(self.draft(agent(platform, model, 'medium')))
            self.assertEqual(gates.validate(self.draft(agent(platform, model, 'high')))['status'], 'VALID_DRAFT')
        self.assertEqual(gates.validate(self.draft(agent('cursor', 'cursor-auto', 'default', role='integration-owner', permission='primary-writer')))['status'], 'VALID_DRAFT')

    def test_fallback_alternatives_must_also_clear_the_floor(self):
        capped = copy.deepcopy(plan()); capped['models']['gpt-5.6-luna']['efforts'] = ['low', 'medium']  # a model that cannot clear the floor (Luna lists high since 3.1.16, so cap it here)
        with mock.patch('engine.gates.plan', return_value=capped), self.assertRaisesRegex(GateError, 'below the effort floor'):
            gates.fallback('rate_limit', ['gpt-5.6-luna'], 'codex', 'researcher')
        self.assertFalse(gates.model_can_clear_floor('gpt-5.6-luna', capped['models'])); self.assertTrue(gates.model_can_clear_floor('gpt-5.6-luna'))
        self.assertEqual(gates.fallback('rate_limit', ['cursor-auto'], 'cursor', 'researcher')['status'], 'FALLBACK_PROPOSAL')  # Cursor: Auto-only policy, no floor

    def test_static_config_has_no_fixed_route_below_high(self):
        models = plan()['models']; order = gates.EFFORT_ORDER
        for name, r in roles()['roles'].items():
            for platform in ['claude', 'codex']:
                self.assertGreaterEqual(order.index(r['effort'][platform]), order.index('high'), f'pw-{name}/{platform} is below the floor')
            self.assertEqual(r['effort']['cursor'], 'default', name)
        for key, route in plan()['route_strategy'].items():
            mid, eff = route.split('/')
            if models[mid].get('kind') == 'auto-selector': self.assertEqual(eff, 'default', key)
            else: self.assertGreaterEqual(order.index(eff), order.index('high'), key)
        self.assertEqual(install.role_efforts()['researcher']['claude'], 'high')  # adapter preflight reads the same config
        self.assertIn('picking a lower effort in a platform picker', read_text(ROOT / 'templates/GLOBAL-AGENTS.md'))  # 3.1.16: the only override is Philip's own picker choice

    def test_role_efforts_preflight_refuses_a_medium_role(self):
        bad = copy.deepcopy(roles()); bad['roles']['researcher']['effort']['claude'] = 'medium'
        with mock.patch('engine.install.roles', return_value=bad), self.assertRaisesRegex(GateError, 'below the effort floor'):
            install.role_efforts()


if __name__ == '__main__':
    unittest.main()
