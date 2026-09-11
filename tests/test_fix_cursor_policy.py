"""3.1.0: the Cursor policy gate (account-plan `cursor_policy`, Auto only) and the two binding kinds. Fixed routes (Claude/Codex, and any
fixed Cursor backend that is no longer a kit route) keep the observed-model rule of 3.0.8/3.0.9; the Cursor Auto selector is verified as a
selector: `record-binding --selector auto`, no fixed backend claimed, no requested/observed equality, and a fixed-model record can never be
renamed into Auto evidence (acceptance matrix A02, A03, A05, A08). Synthetic fixtures only: no model calls, no real home."""
from __future__ import annotations
import unittest,tempfile,copy
from pathlib import Path
from unittest import mock
from engine.core import *
from engine import install,gates
from tests.test_control import make_repo,bundle,availability
from tests.test_fix_install import child,out_json

def cursor_agent(role,mid,eff,permission='read-only',ident='probe'):
    return {'id':ident,'role':role,'platform':'cursor','permission':permission,'model':mid,'effort':eff}

class CursorPolicyGate(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.repo=make_repo(self.root)
    def tearDown(self):self.t.cleanup()
    def probe(self,role,mid,eff):
        b=bundle(self.repo);b['agents']=[cursor_agent(role,mid,eff)];return b
    def test_only_the_selector_is_a_cursor_route(self):
        refused=[('researcher','claude-sonnet-5','medium','Auto only'),('marketing-content-specialist','claude-opus-5','high','Auto only'),('independent-reviewer','gpt-5.6-sol','high','Auto only'),
                 ('release-verifier','grok-4.6','high','Auto only'),('skill-curator','composer-2.5','default','Auto only'),('independent-reviewer','gpt-6-astra','high','Auto only'),
                 ('architecture-advisor','claude-fable-5-1','high','blocked on Cursor')]
        for role,mid,eff,why in refused:
            with self.subTest(role=role,model=mid):
                b=self.probe(role,mid,eff)
                with self.assertRaisesRegex(GateError,'Cursor route refused: .*'+why):gates.validate(b)
                with self.assertRaisesRegex(GateError,'Cursor route refused'):gates.validate(b,True,availability(self.root,b['agents']))
        for role in list(roles()['roles'])+list(roles()['main_session_roles']):
            with self.subTest(role=role):
                b=self.probe(role,'cursor-auto','default')
                if role in {'integration-owner'}:b['agents'][0]['permission']='primary-writer';b['mode']='cross-platform-triad'
                if role=='control-tower':b['agents'][0]['permission']='read-only'
                self.assertEqual(gates.validate(b)['status'],'VALID_DRAFT')
                self.assertEqual(gates.validate(b,True,availability(self.root,b['agents']))['status'],'AUTHORIZED_SCHEMA')
    def test_claude_and_codex_routes_are_untouched(self):
        b=bundle(self.repo);self.assertEqual(gates.validate(b)['status'],'VALID_DRAFT') # Claude Sonnet primary writer, as before
        b['agents']=[{'id':'rev','role':'independent-reviewer','platform':'codex','permission':'read-only','model':'gpt-6-astra','effort':'high'}]
        self.assertEqual(gates.validate(b)['status'],'VALID_DRAFT')
        b['agents'][0].update({'platform':'claude','model':'claude-fable-5-1'}) # Fable stays a Claude-side escalation route
        self.assertEqual(gates.validate(b)['status'],'VALID_DRAFT')
        with self.assertRaisesRegex(GateError,'Claude route cannot use'):gates.validate(dict(b,agents=[{'id':'x','role':'researcher','platform':'claude','permission':'read-only','model':'cursor-auto','effort':'default'}]))
        with self.assertRaisesRegex(GateError,'Codex route cannot use'):gates.validate(dict(b,agents=[{'id':'x','role':'researcher','platform':'codex','permission':'read-only','model':'cursor-auto','effort':'default'}]))
    def test_adapter_preflight_applies_the_same_policy(self):
        home=self.root/'home';home.mkdir()
        for mid,why in [('claude-sonnet-5','Auto only'),('claude-opus-5','Auto only'),('grok-4.6','Auto only'),('gpt-6-astra','Auto only'),('claude-fable-5-1','blocked on Cursor')]:
            changed=copy.deepcopy(roles());changed['roles']['researcher']['cursor']=mid
            with mock.patch.object(install,'roles',lambda:changed):
                with self.assertRaisesRegex(GateError,'Cursor route refused for pw-researcher: .*'+why):install.role_efforts()
                with self.assertRaisesRegex(GateError,'Cursor route refused'):install.bootstrap(home,True)
        self.assertEqual(list(home.iterdir()),[]) # refused before any write
        self.assertEqual(install.role_efforts()['architecture-advisor']['cursor'],'default') # the shipped table passes
    def test_policy_block_must_exist_and_be_the_selector(self):
        broken=copy.deepcopy(plan());del broken['cursor_policy']
        with mock.patch.object(gates,'plan',lambda:broken):
            with self.assertRaisesRegex(GateError,'cursor_policy'):gates.cursor_route_error('researcher','cursor-auto')
        wrong=copy.deepcopy(plan());wrong['cursor_policy']['selector_model']='grok-4.6' # a fixed backend cannot be declared the selector
        self.assertIn('auto-selector entry',gates.cursor_route_error('researcher','grok-4.6',wrong['models'],wrong['cursor_policy']))
        self.assertIn('Auto only',gates.cursor_route_error('researcher','cursor-auto',wrong['models'],wrong['cursor_policy']))
    def test_fallback_proposals_follow_the_platform_policy(self):
        self.assertEqual(gates.fallback('rate_limit',['gpt-6-astra'])['status'],'FALLBACK_PROPOSAL') # the legacy call shape is unchanged
        for mid in ['claude-sonnet-5','grok-4.6','composer-2.5','gpt-5.6-sol']:
            with self.assertRaisesRegex(GateError,'Auto only'):gates.fallback('rate_limit',[mid],'cursor','researcher')
        with self.assertRaisesRegex(GateError,'blocked on Cursor'):gates.fallback('rate_limit',['claude-fable-5-1'],'cursor','architecture-advisor')
        with self.assertRaisesRegex(GateError,'crosses the platform provider'):gates.fallback('rate_limit',['gpt-5.6-sol'],'claude')
        with self.assertRaisesRegex(GateError,'not in the account plan'):gates.fallback('rate_limit',['grok-4.7'],'cursor','researcher')
        with self.assertRaisesRegex(GateError,'STOP_POLICY'):gates.fallback('safety_refusal',['cursor-auto'],'cursor','researcher') # a refusal is a STOP, never a re-route (A07)
        out=gates.fallback('rate_limit',['cursor-auto'],'cursor');self.assertEqual((out['status'],out['platform'],out['candidates'],out['requires_availability_check']),('FALLBACK_PROPOSAL','cursor',['cursor-auto'],True))

class AutoSelectorBinding(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.home=self.root/'home';self.home.mkdir();self.repo=make_repo(self.root)
        self.ev=self.root/'cursor-auto-probe.txt';self.ev.write_text('synthetic Auto selector probe fixture; not a real Cursor record',encoding='utf-8')
        self.dest=self.home/'.ai-dev-workflow/availability.json'
    def tearDown(self):self.t.cleanup()
    def bind(self,*extra,model='cursor-auto',efforts=('default',)):return child(['record-binding','--platform','cursor','--model',model,'--efforts',*efforts,'--evidence',self.ev,'--subscription-login-confirmed',*extra],self.home)
    def test_auto_binding_needs_a_selector_probe_and_no_fixed_backend(self):
        r=self.bind();self.assertEqual(r.returncode,2,r.stdout);self.assertIn(b'--selector auto',r.stderr);self.assertFalse(self.dest.exists()) # command error: nothing written (E04)
        r=self.bind('--selector','auto','--observed-model','grok-4.6');self.assertEqual(r.returncode,2,r.stdout);self.assertIn(b'no fixed backend',r.stderr);self.assertFalse(self.dest.exists())
        r=self.bind('--selector','auto');self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(out_json(r)['status'],'ATTESTATION_RECORDED')
        rec=read_json(self.dest)['bindings']['cursor:cursor-auto']
        self.assertEqual((rec['status'],rec['kind'],rec['selector'],rec['observed_model'],rec['efforts'],rec['history']),('AVAILABLE','auto-selector','auto','auto',['default'],[]))
        r=self.bind('--selector','auto','--observed-model','unknown');self.assertEqual(r.returncode,0,r.stderr) # an undisclosed backend is recorded as unknown, never invented (A02)
        self.assertEqual(read_json(self.dest)['bindings']['cursor:cursor-auto']['observed_model'],'unknown')
    def test_selector_flag_is_refused_on_fixed_routes(self):
        r=child(['record-binding','--platform','codex','--model','gpt-5.6-terra','--efforts','medium','--evidence',self.ev,'--subscription-login-confirmed','--selector','auto'],self.home)
        self.assertEqual(r.returncode,2,r.stdout);self.assertIn(b'auto-selector models only',r.stderr);self.assertFalse(self.dest.exists())
        r=child(['record-binding','--platform','codex','--model','gpt-5.6-terra','--efforts','medium','--evidence',self.ev,'--subscription-login-confirmed'],self.home)
        self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(read_json(self.dest)['bindings']['codex:gpt-5.6-terra']['kind'],'fixed')
    def test_consumer_accepts_a_selector_probe_and_refuses_a_renamed_fixed_record(self):
        b=bundle(self.repo);b['agents']=[cursor_agent('researcher','cursor-auto','default')]
        v=availability(self.root,b['agents']);self.assertEqual(gates.validate(b,True,v)['status'],'AUTHORIZED_SCHEMA') # A02: backend 'auto', no equality demanded
        v['bindings']['cursor:cursor-auto']['observed_model']=None;self.assertEqual(gates.validate(b,True,v)['status'],'AUTHORIZED_SCHEMA')
        renamed=availability(self.root,[cursor_agent('researcher','grok-4.6','high')]) # A03: an old fixed Grok record renamed to the selector
        renamed['bindings']['cursor:cursor-auto']=renamed['bindings'].pop('cursor:grok-4.6')
        with self.assertRaisesRegex(GateError,'lacks selector probe fields'):gates.validate(b,True,renamed)
        claimed=availability(self.root,b['agents']);claimed['bindings']['cursor:cursor-auto']['observed_model']='grok-4.6' # a selector record must not claim a backend
        with self.assertRaisesRegex(GateError,'must not claim a fixed backend'):gates.validate(b,True,claimed)
        with self.assertRaisesRegex(GateError,'model availability unverified'):gates.validate(b,True,{'mythos_enabled':False,'bindings':{}}) # A05: no probe, no grant
        stale=availability(self.root,b['agents']);stale['bindings']['cursor:cursor-auto']['status']='SUBSTITUTED'
        with self.assertRaisesRegex(GateError,'revoked'):gates.validate(b,True,stale)
    def test_fixed_routes_keep_the_observed_model_rule(self):
        b=bundle(self.repo);b['agents']=[{'id':'rev','role':'independent-reviewer','platform':'codex','permission':'read-only','model':'gpt-6-astra','effort':'high'}]
        v=availability(self.root,b['agents']);self.assertEqual(gates.validate(b,True,v)['status'],'AUTHORIZED_SCHEMA')
        v['bindings']['codex:gpt-6-astra']['observed_model']='gpt-5.6-terra' # A08: a fixed route with a known served/requested mismatch is refused
        with self.assertRaisesRegex(GateError,'contradicts itself'):gates.validate(b,True,v)
        v=availability(self.root,b['agents']);v['bindings']['codex:gpt-6-astra'].update({'kind':'auto-selector','selector':'auto'}) # the Auto exemption cannot be applied to a fixed route
        with self.assertRaisesRegex(GateError,'carries an auto-selector record'):gates.validate(b,True,v)

class PolicyDocuments(unittest.TestCase):
    def test_documents_state_the_selector_policy_and_the_binding_kinds(self):
        native=read_text(ROOT/'02-NATIVE-VERIFY.md');cov=read_text(ROOT/'docs/SOURCE-COVERAGE.md');routing=read_text(ROOT/'docs/ACCOUNT-ROUTING.md');setup=read_text(ROOT/'01-SETUP.md');rule=read_text(ROOT/'templates/CURSOR-USER-RULE.txt')
        self.assertIn('--observed-model',native);self.assertIn('--selector auto',native);self.assertIn('blocked_models',native);self.assertIn('Automatic fallback to Opus',cov)
        self.assertIn('Pro Plus $60',cov);self.assertNotIn('Pro+ $20/月',cov);self.assertIn('Teams／Enterprise',cov)
        self.assertIn('cursor_policy',setup);self.assertIn('cursor_policy',routing);self.assertNotIn('Claude Fable 5.1）',rule);self.assertNotIn('cursor_routing',setup);self.assertNotIn('cursor_routing',routing)
        for text,name in [(setup,'01-SETUP.md'),(routing,'docs/ACCOUNT-ROUTING.md'),(native,'02-NATIVE-VERIFY.md')]:
            self.assertNotIn('architecture-advisor=`claude-fable-5-1`',text,name);self.assertNotIn('architecture-advisor `claude-opus-5[effort=high]`',text,name)

if __name__=='__main__':unittest.main()
