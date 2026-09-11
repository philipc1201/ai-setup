"""3.1.0: Cursor runs on its Auto selector only (Philip's decision of 2026-09-08, superseding the 3.0.7-3.0.12 two-line policy). Every role's
Cursor column points at the account-plan auto-selector entry `cursor-auto`; the eight Cursor adapters carry native `model: inherit` with no
backend, effort or speed suffix and stay readonly; a Cursor project draft starts on the selector; fixed Cursor routes (grok-4.6, gpt-5.6-sol,
claude-opus-5, ...) are refused by the preflight, the bundle gate and fallback proposals. Scratch only: nothing here touches the real home."""
from __future__ import annotations
import unittest,tempfile,copy
from pathlib import Path
from unittest import mock
from engine.core import *
from engine import install,gates
from tests.test_control import make_repo,bundle
from tests.test_fix_install import init_repo

FIXED=['grok-4.6','composer-2.5','gpt-5.6-sol','claude-opus-5','claude-sonnet-5'] # Cursor-offered fixed backends: not kit routes since 3.1.0

def frontmatter(path):
    import yaml
    return yaml.safe_load(read_text(path).split('---\n')[1])

class CursorAuto(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve()
    def tearDown(self):self.t.cleanup()
    def test_every_role_points_at_the_auto_selector(self):
        models=plan()['models'];sel=models['cursor-auto']
        self.assertEqual((sel['provider'],sel['kind'],sel['efforts']),('cursor','auto-selector',['default']))
        for name,r in roles()['roles'].items():
            self.assertEqual((r['cursor'],r['effort']['cursor']),('cursor-auto','default'),name) # no per-role Cursor model or effort (A01)
            self.assertIsNone(gates.cursor_route_error(name,'cursor-auto'),name)
        self.assertEqual(plan()['cursor_policy']['selection'],'auto');self.assertEqual(plan()['cursor_policy']['selector_model'],'cursor-auto')
        self.assertIn('claude-fable-5-1',plan()['cursor_policy']['blocked_models']);self.assertNotIn('cursor_routing',plan())
    def test_route_strategy_names_the_selector_and_drops_the_lines(self):
        rs=plan()['route_strategy'];models=plan()['models']
        self.assertEqual(rs['cursor_auto'],'cursor-auto/default');self.assertFalse(any(k.startswith('cursor_line') or k=='cursor_bounded_economy' for k in rs))
        for key,value in rs.items():
            mid,eff=value.split('/');self.assertIn(eff,models[mid]['efforts'],key)
        self.assertEqual(rs['claude_primary'],'claude-opus-5/medium');self.assertEqual(rs['review'],'gpt-6-astra/high') # 3.1.4: Philip moved the dispatched Codex reviewer to Astra high
    def test_cursor_adapters_inherit_and_stay_readonly(self):
        install.bootstrap(self.root,True)
        for name in roles()['roles']:
            path=self.root/'.cursor/agents'/('pw-'+name+'.md');cu=frontmatter(path);text=read_text(path)
            self.assertEqual((cu['model'],cu['readonly']),('inherit',True),name) # A01 + A04
            self.assertNotIn('[effort=',text,name);self.assertNotIn('grok',text,name);self.assertNotIn('sonnet',text,name);self.assertNotIn('source-write',text.split('---\n')[1],name)
        self.assertEqual(frontmatter(self.root/'.claude/agents/pw-isolated-code-worker.md')['model'],'claude-sonnet-5') # the Claude column is untouched
        self.assertIn('inherit',read_text(self.root/'.ai-dev-workflow/CURSOR-USER-RULE.txt'));self.assertNotIn('Cursor日常用Grok',read_text(self.root/'.ai-dev-workflow/CURSOR-USER-RULE.txt'))
    def test_preflight_refuses_fixed_cursor_routes_before_any_write(self):
        home=self.root/'home';home.mkdir()
        for mid in FIXED+['claude-fable-5-1','gpt-6-astra','grok-4.7']:
            changed=copy.deepcopy(roles());changed['roles']['researcher']['cursor']=mid
            with mock.patch.object(install,'roles',lambda:changed):
                with self.assertRaisesRegex(GateError,'cursor model|Cursor route refused'):install.bootstrap(home,True)
        wrong=copy.deepcopy(roles());wrong['roles']['researcher']['effort']['cursor']='high' # the selector has no effort levels
        with mock.patch.object(install,'roles',lambda:wrong):
            with self.assertRaisesRegex(GateError,'account plan'):install.bootstrap(home,True)
        self.assertEqual(list(home.iterdir()),[])
    def test_bundle_gate_accepts_the_selector_and_refuses_fixed_backends(self):
        repo=make_repo(self.root);b=bundle(repo);b['mode']='cross-platform-triad'
        b['agents'][0].update({'platform':'cursor','model':'cursor-auto','effort':'default'}) # integration-owner writes production in Cursor
        b['agents'].append({'id':'rev','role':'independent-reviewer','platform':'cursor','permission':'read-only','model':'cursor-auto','effort':'default'})
        self.assertEqual(gates.validate(b)['status'],'VALID_DRAFT')
        for mid,eff in [('grok-4.6','high'),('gpt-5.6-sol','high'),('claude-opus-5','high'),('claude-sonnet-5','medium'),('composer-2.5','default')]:
            b['agents'][1].update({'model':mid,'effort':eff})
            with self.assertRaisesRegex(GateError,'Cursor route refused: Cursor runs Auto only'):gates.validate(b)
        b['agents'][1].update({'model':'claude-fable-5-1','effort':'high'})
        with self.assertRaisesRegex(GateError,'blocked on Cursor'):gates.validate(b)
        b['agents'][1].update({'model':'cursor-auto','effort':'high'}) # no effort levels on the selector
        with self.assertRaisesRegex(GateError,'effort'):gates.validate(b)
        b['agents'][1].update({'platform':'claude','effort':'default'}) # the selector is not a Claude/Codex route
        with self.assertRaisesRegex(GateError,'Claude route cannot use'):gates.validate(b)
    def test_draft_for_a_cursor_project_starts_on_the_selector(self):
        repo=init_repo(self.root,'cross-platform-triad','cursor')
        d=install.draft_bundle(repo);self.assertEqual((d['agents'][0]['platform'],d['agents'][0]['model'],d['agents'][0]['effort']),('cursor','cursor-auto','default')) # C03: the generated draft follows the route strategy
        self.assertEqual(gates.validate(d)['status'],'VALID_DRAFT')
        self.assertEqual((install.draft_bundle(repo,platform='claude')['agents'][0]['model'],install.draft_bundle(repo,platform='claude')['agents'][0]['effort']),('claude-opus-5','medium'))
        self.assertEqual(install.draft_bundle(repo,platform='codex')['agents'][0]['model'],'gpt-6-astra')
    def test_documents_state_auto_only_and_keep_the_evidence_rules(self):
        setup=read_text(ROOT/'01-SETUP.md');native=read_text(ROOT/'02-NATIVE-VERIFY.md');routing=read_text(ROOT/'docs/ACCOUNT-ROUTING.md');rule=read_text(ROOT/'templates/CURSOR-USER-RULE.txt');start=read_text(ROOT/'00-開始.md')
        for text,name in [(setup,'01-SETUP.md'),(native,'02-NATIVE-VERIFY.md'),(routing,'docs/ACCOUNT-ROUTING.md'),(rule,'templates/CURSOR-USER-RULE.txt'),(start,'00-開始.md')]:
            self.assertIn('Auto',text,name);self.assertIn('inherit',text,name)
            self.assertNotIn('Cursor日常用Grok',text,name);self.assertNotIn('line 2只限',text,name);self.assertNotIn('唔用Auto mode',text,name)
        self.assertIn('cursor_policy',setup);self.assertIn('cursor_policy',native);self.assertIn('--selector auto',native)
        for token in ['MODEL_DECLINED','TOOL_DENIED','NO_WRITE_ATTEMPT','UNCHANGED_FILES','hash mismatch','操作者']:self.assertIn(token,native,token) # evidence categories (R11-02) and the freeze rule (E-08) survive the policy change
        self.assertIn('Automatic fallback to Opus',read_text(ROOT/'docs/SOURCE-COVERAGE.md'));self.assertIn('inherit',read_text(ROOT/'docs/SOURCE-COVERAGE.md'))
        # E-02: claude 2.1.260 accepts --max-turns while hiding it from --help; E-01: the runner prompt authorises the worker (kept from 3.0.7)
        self.assertIn('--max-turns',native);project=read_text(ROOT/'templates/PROJECT-AGENTS.md');self.assertIn('worker worktree',project);self.assertIn('runner prompt',project);self.assertIn('Auto',project)

if __name__=='__main__':unittest.main()
