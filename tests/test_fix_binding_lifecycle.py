"""3.0.9 (Codex R8-01, R8-02), re-based on a fixed Codex route in 3.1.0: the observed-model rule is applied where availability is consumed
(validate execute -> authorize -> promote/dispatch/acceptance), not only where a binding is written; a binding whose observation contradicts
the requested model is refused; and a confirmed platform substitution revokes the existing AVAILABLE record (status SUBSTITUTED, previous
record kept in history) until a matching live check is recorded again. Fixed Cursor routes stopped being kit routes in 3.1.0 (Cursor runs
Auto only), so the fixture uses a Codex researcher on gpt-5.6-terra; the Cursor-specific predates-observed-model rule is exercised through
gates.validate directly. Synthetic fixtures only: no model calls, no real home."""
from __future__ import annotations
import unittest,tempfile
from pathlib import Path
from engine.core import *
from engine import gates
from tests.test_control import make_repo,bundle,availability
from tests.test_fix_install import child,out_json

MODEL='gpt-5.6-terra';KEY='codex:'+MODEL
def fixed_bundle(repo):
    b=bundle(repo);b['agents']=[{'id':'research','role':'researcher','platform':'codex','permission':'read-only','model':MODEL,'effort':'medium'}];return b

class R801ObservedModelAtTheConsumer(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.repo=make_repo(self.root);self.b=fixed_bundle(self.repo)
        self.receipt=gates.approve(self.b,self.repo,self.repo/'.ai/local/approvals','Philip',digest(self.b)[:12],'consent-fixture')
    def tearDown(self):self.t.cleanup()
    def test_fixture_binding_carries_the_observed_model_and_authorizes(self):
        v=availability(self.root,self.b['agents']);self.assertEqual(v['bindings'][KEY]['observed_model'],MODEL)
        self.assertEqual(gates.validate(self.b,True,v)['status'],'AUTHORIZED_SCHEMA');self.assertTrue(gates.authorize(self.b,self.receipt,v,self.repo))
    def test_legacy_binding_without_observed_model_stays_valid_on_claude_and_codex(self):
        v=availability(self.root,self.b['agents']);del v['bindings'][KEY]['observed_model'] # a record written before 3.0.8
        self.assertEqual(gates.validate(self.b,True,v)['status'],'AUTHORIZED_SCHEMA')
    def test_a_fixed_cursor_record_without_observed_model_is_refused_by_the_consumer(self):
        # The 3.0.8 rule survives for any fixed Cursor record even though the Auto-only policy no longer offers such routes (the route gate refuses them first);
        # the consumer branch is exercised with the route gate stubbed out, so a future fixed Cursor route would still need an observed model.
        from unittest import mock
        b=bundle(self.repo);b['agents']=[{'id':'r','role':'researcher','platform':'cursor','permission':'read-only','model':'grok-4.6','effort':'medium'}]
        with mock.patch.object(gates,'cursor_route_error',lambda *a,**k:None):
            v=availability(self.root,b['agents']);self.assertEqual(gates.validate(b,True,v)['status'],'AUTHORIZED_SCHEMA')
            v=availability(self.root,b['agents']);del v['bindings']['cursor:grok-4.6']['observed_model']
            with self.assertRaisesRegex(GateError,'predates observed-model recording'):gates.validate(b,True,v)
            v=availability(self.root,b['agents']);v['bindings']['cursor:grok-4.6']['observed_model']='claude-opus-5'
            with self.assertRaisesRegex(GateError,'contradicts itself'):gates.validate(b,True,v)
        with self.assertRaisesRegex(GateError,'Cursor route refused'):gates.validate(b) # and under the shipped policy the fixed route never gets that far
    def test_contradicting_observed_model_is_refused(self):
        v=availability(self.root,self.b['agents']);v['bindings'][KEY]['observed_model']='gpt-5.6-sol'
        with self.assertRaisesRegex(GateError,'contradicts itself'):gates.validate(self.b,True,v)
        with self.assertRaisesRegex(GateError,'contradicts itself'):gates.authorize(self.b,self.receipt,v,self.repo)
    def test_revoked_binding_is_refused_with_the_reason(self):
        v=availability(self.root,self.b['agents']);v['bindings'][KEY].update({'status':'SUBSTITUTED','observed_model':'gpt-5.6-sol'})
        with self.assertRaisesRegex(GateError,'model availability revoked.*gpt-5.6-sol instead of '+MODEL):gates.authorize(self.b,self.receipt,v,self.repo)
    def test_claude_bindings_keep_compatibility_but_not_contradictions(self):
        b=bundle(self.repo);r=gates.approve(b,self.repo,self.repo/'.ai/local/approvals','Philip',digest(b)[:12],'consent-fixture') # the Claude Sonnet primary writer of the fixture
        legacy=availability(self.root,b['agents']);del legacy['bindings']['claude:claude-sonnet-5']['observed_model']
        self.assertTrue(gates.authorize(b,r,legacy,self.repo)) # a 3.0.6-era Claude binding (Philip's real one) stays valid
        wrong=availability(self.root,b['agents']);wrong['bindings']['claude:claude-sonnet-5']['observed_model']='claude-opus-5'
        with self.assertRaisesRegex(GateError,'contradicts itself'):gates.authorize(b,r,wrong,self.repo)
        missing={'mythos_enabled':False,'bindings':{}}
        with self.assertRaisesRegex(GateError,'model availability unverified'):gates.authorize(b,r,missing,self.repo)

class R802SubstitutionRevokesTheBinding(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.home=self.root/'home';self.home.mkdir()
        self.repo=make_repo(self.root);self.b=fixed_bundle(self.repo)
        self.receipt=gates.approve(self.b,self.repo,self.repo/'.ai/local/approvals','Philip',digest(self.b)[:12],'consent-fixture')
        self.rp=self.repo/'.ai/local/approvals'/(digest(self.b)+'.json');self.bp=self.root/'bundle.json';write_json(self.bp,self.b)
        self.good=self.root/'live-good.txt';self.good.write_text('SYNTHETIC: requested '+MODEL+', observed '+MODEL+'; no model was called',encoding='utf-8')
        self.bad=self.root/'live-substituted.txt';self.bad.write_text('SYNTHETIC: requested '+MODEL+', observed gpt-5.6-sol; no model was called',encoding='utf-8')
        self.dest=self.home/'.ai-dev-workflow/availability.json'
    def tearDown(self):self.t.cleanup()
    def bind(self,observed,evidence):return child(['record-binding','--platform','codex','--model',MODEL,'--efforts','medium','--evidence',evidence,'--subscription-login-confirmed','--observed-model',observed,'--capability','read','--outcome','SUCCESS'],self.home) # 3.1.1: the read-only researcher needs a read grant
    def promote(self):return child(['promote',self.bp,'--receipt',self.rp,'--availability',self.dest],self.home)
    def test_full_sequence_success_substitution_refusal_recovery(self):
        self.assertTrue(self.rp.is_file())
        # 1. a matching live check makes the binding AVAILABLE; an unrelated Claude binding sits beside it
        self.assertEqual(self.bind(MODEL,self.good).returncode,0)
        self.assertEqual(child(['record-binding','--platform','claude','--model','claude-sonnet-5','--efforts','medium','--evidence',self.good,'--subscription-login-confirmed','--capability','read','--outcome','SUCCESS'],self.home).returncode,0)
        v1=read_json(self.dest);self.assertEqual((v1['bindings'][KEY]['status'],v1['bindings'][KEY]['kind'],v1['bindings'][KEY]['history']),('AVAILABLE','fixed',[]))
        self.assertTrue(gates.authorize(self.b,self.receipt,v1,self.repo))
        # 2. a later live check observes a substitution: the CLI refuses AND revokes the record, keeps the old record and its evidence in history, leaves the other binding alone
        r=self.bind('gpt-5.6-sol',self.bad);self.assertEqual(r.returncode,2,r.stdout);self.assertIn(b'SUBSTITUTED',r.stderr)
        v2=read_json(self.dest);rec=v2['bindings'][KEY]
        self.assertEqual((rec['status'],rec['requested_model'],rec['observed_model'],rec['evidence_path']),('SUBSTITUTED',MODEL,'gpt-5.6-sol',str(self.bad.resolve())))
        self.assertEqual((rec['history'][0]['status'],rec['history'][0]['evidence_path']),('AVAILABLE',str(self.good.resolve())));self.assertTrue(self.good.is_file())
        self.assertEqual(v2['bindings']['claude:claude-sonnet-5'],v1['bindings']['claude:claude-sonnet-5']);self.assertEqual(v2['mythos_enabled'],False)
        # 3. every consumer refuses the revoked binding: the schema check, authorize, and the public promote entry (the Codex R8-02 reproduction)
        with self.assertRaisesRegex(GateError,'model availability revoked'):gates.validate(self.b,True,v2)
        with self.assertRaisesRegex(GateError,'model availability revoked'):gates.authorize(self.b,self.receipt,v2,self.repo)
        p=self.promote();self.assertEqual(p.returncode,2,p.stdout);self.assertIn(b'revoked',p.stderr);self.assertFalse((self.repo/'.ai/local/PROMOTED.json').exists())
        # 4. an invalid argument is a command error, not a substitution: nothing is written or revoked (E04)
        before=self.dest.read_bytes()
        r=child(['record-binding','--platform','codex','--model',MODEL,'--efforts','medium','--evidence',self.good,'--subscription-login-confirmed','--selector','auto'],self.home)
        self.assertEqual(r.returncode,2,r.stdout);self.assertIn(b'auto-selector models only',r.stderr);self.assertEqual(self.dest.read_bytes(),before)
        # 5. only a matching live check restores AVAILABLE; the revocation stays in history and promote works again
        self.assertEqual(self.bind(MODEL,self.good).returncode,0)
        v3=read_json(self.dest);rec=v3['bindings'][KEY];self.assertEqual((rec['status'],rec['observed_model']),('AVAILABLE',MODEL))
        self.assertEqual([h['status'] for h in rec['history']],['SUBSTITUTED','AVAILABLE']);self.assertEqual(rec['history'][0]['evidence_path'],str(self.bad.resolve()))
        self.assertTrue(gates.authorize(self.b,self.receipt,v3,self.repo))
        p=self.promote();self.assertEqual(p.returncode,0,p.stderr);self.assertEqual(out_json(p)['status'],'PROMOTED');self.assertTrue((self.repo/'.ai/local/PROMOTED.json').is_file())
    def test_history_is_capped(self):
        for _ in range(12):self.assertEqual(self.bind(MODEL,self.good).returncode,0)
        rec=read_json(self.dest)['bindings'][KEY];self.assertEqual((rec['status'],len(rec['history'])),('AVAILABLE',10))
    def test_evidence_frozen_at_record_time_and_addendum_does_not_break_it(self):
        # E01/E02 (R11-01): the consumer re-hashes the cited file; an addendum file beside it changes nothing, editing the cited file revokes every dependent grant
        self.assertEqual(self.bind(MODEL,self.good).returncode,0);v=read_json(self.dest)
        (self.root/'live-good-addendum-1.txt').write_text('later observation, separate file',encoding='utf-8')
        self.assertEqual(gates.validate(self.b,True,v)['status'],'AUTHORIZED_SCHEMA')
        self.good.write_text(self.good.read_text(encoding='utf-8')+'\nappended after recording\n',encoding='utf-8')
        with self.assertRaisesRegex(GateError,'hash mismatch'):gates.validate(self.b,True,v) # 3.1.2: the per-grant proof check reports the edited file first ('read capability grant ... evidence changed ... (hash mismatch)'); the record-level check keeps the same wording behind it

if __name__=='__main__':unittest.main()
