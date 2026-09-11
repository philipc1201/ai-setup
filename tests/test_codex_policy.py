"""Philip 2026-09-10: enforce the requested Codex routes, without changing Cursor Auto."""
import copy, unittest
from pathlib import Path
from unittest import mock
from engine import gates, install
from engine.core import GateError, plan, roles
from tests.test_control import bundle

def reader(role, model, work_class=None):
    with mock.patch('tests.test_control.head', return_value='a'*40): b=bundle(Path.cwd())
    b['agents']=[{'id':'reader','role':role,'platform':'codex','permission':'read-only','model':model,'effort':'medium'}]
    if work_class is not None:b['agents'][0]['work_class']=work_class
    return b

class CodexPolicy(unittest.TestCase):
    def test_sol_is_refused_by_bundle_and_fallback(self):
        with self.assertRaisesRegex(GateError,'Codex route refused'):
            gates.validate(reader('researcher','gpt-5.6-sol'))
        with self.assertRaisesRegex(GateError,'Codex route refused'):
            gates.fallback('service_unavailable',['gpt-5.6-sol'],'codex','researcher')
        with self.assertRaisesRegex(GateError,'Codex route refused'):
            gates.fallback('service_unavailable',['gpt-5.6-sol'])
    def test_judgement_role_cannot_downgrade(self):
        with self.assertRaisesRegex(GateError,'Astra'):
            gates.validate(reader('independent-reviewer','gpt-5.6-terra'))
        with self.assertRaisesRegex(GateError,'Astra'):
            gates.fallback('rate_limit',['gpt-5.6-terra'],'codex','independent-reviewer')
        self.assertEqual(gates.validate(reader('independent-reviewer','gpt-6-astra'))['status'],'VALID_DRAFT')
    def test_explicit_high_level_work_is_not_relabelled_ordinary(self):
        with self.assertRaisesRegex(GateError,'Astra'):
            gates.validate(reader('researcher','gpt-5.6-terra','high'))
        self.assertEqual(gates.validate(reader('researcher','gpt-5.6-terra','ordinary'))['status'],'VALID_DRAFT')
        self.assertEqual(gates.validate(reader('researcher','gpt-6-astra','high'))['status'],'VALID_DRAFT')
    def test_adapter_preflight_rejects_stale_model_override(self):
        r=copy.deepcopy(roles());r['roles']['independent-reviewer']['codex']='gpt-5.6-sol'
        with mock.patch.object(install,'roles',return_value=r):
            with self.assertRaisesRegex(GateError,'Codex route refused'):install.role_efforts()
    def test_primary_and_profile_load_the_same_high_level_model(self):
        self.assertEqual(plan()['route_strategy']['codex_primary'].split('/')[0],'gpt-6-astra')
        files=dict(install.agent_files(Path.cwd()/'fake-home',Path.cwd()/'fake-home/state'))
        snippet=files[Path.cwd()/'fake-home/state/CODEX-CONFIG-SNIPPET.toml'].decode()
        self.assertIn('model = "gpt-6-astra"',snippet)
    def test_permission_denial_never_changes_provider(self):
        with self.assertRaisesRegex(GateError,'STOP_POLICY'):
            gates.fallback('permission',['gpt-6-astra'],'codex','independent-reviewer')
    def test_unknown_fallback_role_cannot_hide_high_level_work(self):
        with self.assertRaisesRegex(GateError,'unknown role'):
            gates.fallback('rate_limit',['gpt-5.6-terra'],'codex','senior-reviewer')
        self.assertEqual(gates.fallback('rate_limit',['gpt-5.6-terra'],'codex','researcher','ordinary')['status'],'FALLBACK_PROPOSAL')
    def test_cross_directions_use_separate_phase_bundles(self):
        # A sequential handoff does not run two frontier leads in the same phase.
        for brain, reviewer in [('claude','codex'),('codex','claude')]:
            for platform,phase,role in [(brain,'planning','control-tower'),(reviewer,'review','independent-reviewer')]:
                b=reader(role,'gpt-6-astra');b.update(mode='cross-platform-triad',phase=phase)
                if platform=='claude':b['agents'][0].update(platform='claude',model='claude-fable-5-1')
                self.assertEqual(gates.validate(b)['status'],'VALID_DRAFT')
            b=reader('integration-owner','gpt-6-astra');b['mode']='cross-platform-triad'
            b['agents'][0].update(platform='cursor',model='cursor-auto',effort='default',permission='primary-writer')
            self.assertEqual(gates.validate(b)['status'],'VALID_DRAFT')
        b=reader('control-tower','gpt-6-astra');b['agents'].append({'id':'second','role':'independent-reviewer','platform':'claude','permission':'read-only','model':'claude-fable-5-1','effort':'medium'})
        with self.assertRaisesRegex(GateError,'more than one frontier'):gates.validate(b)
    def test_native_child_override_uses_the_policy_model(self):
        import tomllib
        from engine.core import ROOT
        cfg=tomllib.loads((ROOT/'templates/CODEX-NATIVE-OVERRIDES.toml').read_text(encoding='utf-8'))
        self.assertEqual(cfg['agents']['default_subagent_model'],plan()['codex_policy']['high_level_model'])
