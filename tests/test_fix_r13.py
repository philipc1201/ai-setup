"""3.1.1: Codex integration review of 3.1.0 (R13-01..R13-04). Counter-examples reproduced from the review probes, then fixed:
R13-01 a binding is not a permission grant: consumers check the capability the agent needs (read; write for writers) against grants recorded
per probe with the real outcome, a failed probe revokes the grant and keeps history, an auto-selector never inherits the coarse legacy flag;
R13-02 promotion switches the active execution grant: prepare/dispatch/acceptance serve only the actively promoted bundle, promotion waits for a
running dispatcher and names unfinished worktrees; R13-03 bootstrap --apply is a transaction: a mid-apply I/O failure restores every touched
path and the managed state; R13-04 the managed project contract follows the recorded primary platform in both cross directions.
Synthetic fixtures only: temp homes and repos, no model calls, no real home."""
from __future__ import annotations
import unittest,tempfile,copy,sys,hashlib,os
from pathlib import Path
from unittest import mock
from engine.core import *
from engine import gates,install,workers
from tests.test_control import make_repo,bundle,worker,availability
from tests.test_fix_install import child,out_json,init_repo

NOOP=[{'id':'noop','type':'command','argv':[sys.executable,'-c','pass']}]
def gr(rec):return {k:v['granted'] for k,v in rec['grants'].items()} # 3.1.2: grants are per-capability proof entries
def tree(root):
    root=Path(root);return {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob('*')) if p.is_file() and not p.is_symlink()}

class R1301CapabilityGrants(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.home=self.root/'home';self.home.mkdir();self.repo=make_repo(self.root)
        install.init_project(self.repo,self.home,'cross-platform-triad','cursor');git(self.repo,'add','.');git(self.repo,'commit','-m','governance')
        self.ev=self.root/'auto-probe.txt';self.ev.write_text('SYNTHETIC Auto selector probe record; not native evidence',encoding='utf-8');self.dest=self.home/'.ai-dev-workflow/availability.json'
        self.writer=bundle(self.repo);self.writer['mode']='cross-platform-triad';self.writer['agents'][0].update(platform='cursor',model='cursor-auto',effort='default');self.writer['acceptance']=NOOP
        self.reader=bundle(self.repo);self.reader['agents']=[{'id':'r','role':'researcher','platform':'cursor','permission':'read-only','model':'cursor-auto','effort':'default'}];self.reader['acceptance']=NOOP
        self.receipt=gates.approve(self.writer,self.repo,self.repo/'.ai/local/approvals','Philip',digest(self.writer)[:12],'consent-fixture')
        self.bp=self.root/'writer.json';self.rp=self.repo/'.ai/local/approvals'/(digest(self.writer)+'.json');write_json(self.bp,self.writer)
    def tearDown(self):self.t.cleanup()
    def bind(self,*extra):return child(['record-binding','--platform','cursor','--model','cursor-auto','--efforts','default','--evidence',self.ev,'--subscription-login-confirmed','--selector','auto',*extra],self.home)
    def test_selector_record_grants_nothing_until_capabilities_are_probed(self):
        self.assertEqual(self.bind('--permissions-tested').returncode,0) # the Codex reproduction: a coarse flag on an Auto record
        v=read_json(self.dest);rec=v['bindings']['cursor:cursor-auto'];self.assertNotIn('grants',rec)
        with self.assertRaisesRegex(GateError,'read capability not verified'):gates.validate(self.reader,True,v)
        with self.assertRaisesRegex(GateError,'read capability not verified'):gates.authorize(self.writer,self.receipt,v,self.repo)
        self.assertEqual(self.bind('--capability','read','--outcome','SUCCESS').returncode,0)
        v=read_json(self.dest);self.assertEqual(gates.validate(self.reader,True,v)['status'],'AUTHORIZED_SCHEMA')
        with self.assertRaisesRegex(GateError,'write capability not granted on cursor:cursor-auto'):gates.authorize(self.writer,self.receipt,v,self.repo)
        p=child(['promote',self.bp,'--receipt',self.rp,'--availability',self.dest],self.home);self.assertEqual(p.returncode,2,p.stdout);self.assertIn(b'write capability not granted',p.stderr)
        a=child(['acceptance',self.bp,'--receipt',self.rp,'--availability',self.dest,'--execute'],self.home);self.assertEqual(a.returncode,2,a.stdout);self.assertIn(b'write capability not granted',a.stderr)
        self.assertEqual(self.bind('--capability','write','--outcome','SUCCESS').returncode,0)
        v=read_json(self.dest);rec=v['bindings']['cursor:cursor-auto'];self.assertEqual((gr(rec),rec['last_probe']['capability'],rec['last_probe']['outcome']),({'read':True,'write':True},'write','SUCCESS'))
        self.assertTrue(gates.authorize(self.writer,self.receipt,v,self.repo))
        p=child(['promote',self.bp,'--receipt',self.rp,'--availability',self.dest],self.home);self.assertEqual(p.returncode,0,p.stderr);self.assertEqual(out_json(p)['status'],'PROMOTED')
    def test_failed_probe_revokes_the_grant_and_keeps_history(self):
        for cap in ['read','write']:self.assertEqual(self.bind('--capability',cap,'--outcome','SUCCESS').returncode,0)
        r=self.bind('--capability','write','--outcome','TOOL_DENIED');self.assertEqual(r.returncode,2,r.stdout);self.assertIn(b'the previous grant is revoked',r.stderr)
        v=read_json(self.dest);rec=v['bindings']['cursor:cursor-auto']
        self.assertEqual((rec['status'],gr(rec),rec['last_probe']['outcome'],gr(rec['history'][0])),('AVAILABLE',{'read':True,'write':False},'TOOL_DENIED',{'read':True,'write':True}))
        with self.assertRaisesRegex(GateError,'write capability not granted.*TOOL_DENIED'):gates.authorize(self.writer,self.receipt,v,self.repo)
        self.assertEqual(gates.validate(self.reader,True,v)['status'],'AUTHORIZED_SCHEMA') # the read grant survives a write failure
        p=child(['promote',self.bp,'--receipt',self.rp,'--availability',self.dest],self.home);self.assertEqual(p.returncode,2,p.stdout)
        for outcome in ['MODEL_DECLINED','NO_WRITE_ATTEMPT','UNCHANGED_FILES','POSTCHECK_REJECTED','INTERRUPTED','UNVERIFIED']: # none of these is a grant
            r=self.bind('--capability','write','--outcome',outcome);self.assertEqual(r.returncode,2,outcome);self.assertFalse(read_json(self.dest)['bindings']['cursor:cursor-auto']['grants']['write']['granted'])
        r=self.bind('--capability','readonly-enforced','--outcome','TOOL_DENIED');self.assertEqual(r.returncode,0,r.stderr) # a readonly subagent whose write was denied by the platform
        self.assertTrue(read_json(self.dest)['bindings']['cursor:cursor-auto']['grants']['readonly-enforced']['granted'])
        r=self.bind('--capability','readonly-enforced','--outcome','SUCCESS');self.assertEqual(r.returncode,2) # a readonly subagent that managed to write is a failed enforcement
        self.assertFalse(read_json(self.dest)['bindings']['cursor:cursor-auto']['grants']['readonly-enforced']['granted'])
        self.assertEqual(self.bind('--capability','write','--outcome','SUCCESS').returncode,0);self.assertTrue(gates.authorize(self.writer,self.receipt,read_json(self.dest),self.repo)) # only a new SUCCESS probe restores the grant
    def test_unpaired_arguments_are_input_errors_that_write_nothing(self):
        self.assertEqual(self.bind('--capability','write','--outcome','SUCCESS').returncode,0);before=self.dest.read_bytes()
        for extra in [['--capability','write'],['--outcome','SUCCESS'],['--capability','write','--outcome','nonsense']]:
            r=self.bind(*extra);self.assertEqual(r.returncode,2,extra);self.assertEqual(self.dest.read_bytes(),before)
    def test_legacy_fixed_records_keep_the_coarse_flag_but_auto_records_do_not(self):
        b=bundle(self.repo);legacy=availability(self.root,b['agents']);rec=legacy['bindings']['claude:claude-sonnet-5'];del rec['grants'];del rec['last_probe'] # Philip's 2026-09-06 Claude record shape
        self.assertEqual(gates.validate(b,True,legacy)['status'],'AUTHORIZED_SCHEMA')
        rec['tool_permissions_tested']=False
        with self.assertRaisesRegex(GateError,'read capability not verified'):gates.validate(b,True,legacy)
        auto=availability(self.root,self.reader['agents']);a=auto['bindings']['cursor:cursor-auto'];del a['grants'];del a['last_probe'];a['tool_permissions_tested']=True
        with self.assertRaisesRegex(GateError,'read capability not verified'):gates.validate(self.reader,True,auto)
    def test_dispatch_preview_needs_a_write_grant(self):
        (self.root/'d').mkdir();repo=make_repo(self.root/'d');install.init_project(repo,self.home,'single-primary-dispatch','claude');git(repo,'add','.');git(repo,'commit','-m','governance')
        b=bundle(repo);b['agents'].append(worker(self.root,repo));b['selections']=[];b['acceptance']=NOOP
        v=availability(self.root,b['agents']);r=gates.approve(b,repo,self.root/'approvals','Philip',digest(b)[:12],'consent-fixture')
        scrub={k:'' for k in workers.BILLING_KEYS}
        with mock.patch.dict(os.environ,scrub):
            self.assertEqual(workers.dispatch(repo,b,r,v,'one')['status'],'PREVIEW_NO_MODEL_CALL')
            v['bindings']['codex:gpt-5.6-terra']['grants']['write']['granted']=False
            with self.assertRaisesRegex(GateError,'write capability not granted'):workers.dispatch(repo,b,r,v,'one')

# 3.1.7: these two Codex control-tower fixtures moved gpt-5.6-terra -> gpt-6-astra. They are not about routing at all
# (they test the promotion lock and the Codex-led triad), but 3.1.6 added codex_route_error, which refuses Terra for a
# high-level role, so the stale model made setUp raise before the case under test could run. Line 80 keeps Terra: that
# one is an ordinary bounded worker, which policy allows.
class R1302ActivePromotion(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.home=self.root/'home';self.home.mkdir();self.repo=make_repo(self.root)
        install.init_project(self.repo,self.home,'single-primary-dispatch','claude');git(self.repo,'add','.');git(self.repo,'commit','-m','governance')
        self.a=bundle(self.repo);self.a['agents'].append(worker(self.root,self.repo));self.a['selections']=[];self.a['acceptance']=NOOP
        self.b=copy.deepcopy(self.a);self.b['id']='codex-led-planning';self.b['phase']='planning';self.b['agents']=[{'id':'new-main','role':'control-tower','platform':'codex','permission':'read-only','model':'gpt-6-astra','effort':'medium'}]
        self.v=availability(self.root,self.a['agents']+self.b['agents']) # one record serves both bundles: the promotion switch reuses it, so the incoming model must be in it
        self.ra=gates.approve(self.a,self.repo,self.root/'approvals','Philip',digest(self.a)[:12],'consent-fixture')
        self.rb=gates.approve(self.b,self.repo,self.root/'approvals','Philip',digest(self.b)[:12],'consent-fixture')
    def tearDown(self):self.t.cleanup()
    def test_switching_the_promotion_waits_for_the_dispatcher_and_retires_the_old_grant(self):
        install.promote(self.home,self.repo,self.a,self.ra,self.v);workers.prepare(self.repo,self.a,self.ra,self.v,'one') # the Codex W02 reproduction
        with lock(self.repo/'.ai/local/DISPATCH.lock'):
            with self.assertRaisesRegex(GateError,'active dispatcher lock'):install.promote(self.home,self.repo,self.b,self.rb,self.v)
        self.assertEqual(read_json(self.repo/'.ai/local/PROMOTED.json')['bundle_digest'],digest(self.a)) # refused before any change
        out=install.promote(self.home,self.repo,self.b,self.rb,self.v);self.assertEqual((out['status'],out['supersedes']['bundle_digest'],out['supersedes']['unfinished_worktrees']),('PROMOTED',digest(self.a),['one']))
        self.assertEqual(read_json(self.repo/'.ai/local/PROMOTED.json')['supersedes']['unfinished_worktrees'],['one'])
        self.assertTrue(gates.authorize(self.a,self.ra,self.v,self.repo)) # still approvable/promotable ...
        for call in [lambda:gates.authorize(self.a,self.ra,self.v,self.repo,require_active=True),lambda:workers.dispatch(self.repo,self.a,self.ra,self.v,'one',False),lambda:workers.acceptance(self.repo,self.a,self.ra,self.v,'one',True)]:
            with self.assertRaisesRegex(GateError,'bundle superseded'):call() # ... but no longer executable
        self.assertEqual(workers.acceptance(self.repo,self.b,self.rb,self.v,None,True)['status'],'COMMANDS_PASSED') # the active bundle executes
        second=install.promote(self.home,self.repo,self.b,self.rb,self.v);self.assertIsNone(second['supersedes']) # re-promoting the active bundle is idempotent
        back=install.promote(self.home,self.repo,self.a,self.ra,self.v);self.assertEqual(back['supersedes']['bundle_digest'],digest(self.b)) # re-promotion restores the old contract explicitly
        self.assertEqual(workers.acceptance(self.repo,self.a,self.ra,self.v,'one',True)['status'],'COMMANDS_PASSED')
    def test_public_cli_consumers_refuse_a_superseded_bundle(self):
        install.promote(self.home,self.repo,self.a,self.ra,self.v);install.promote(self.home,self.repo,self.b,self.rb,self.v)
        ap=self.root/'a.json';rp=self.root/'approvals'/(digest(self.a)+'.json');vp=self.root/'v.json';write_json(ap,self.a);write_json(vp,self.v)
        r=child(['acceptance',ap,'--receipt',rp,'--availability',vp,'--execute'],self.home);self.assertEqual(r.returncode,2,r.stdout);self.assertIn(b'bundle superseded',r.stderr)
        r=child(['dispatch',ap,'--receipt',rp,'--availability',vp,'--worker','one'],self.home);self.assertEqual(r.returncode,2,r.stdout);self.assertIn(b'bundle superseded',r.stderr)
        r=child(['approve',ap,'--by','Philip','--confirm',digest(self.a)[:12],'--consent-evidence','again'],self.home);self.assertEqual(r.returncode,0,r.stderr) # approval is not an executing consumer: a superseded bundle can still be (re)approved into the repo receipts
        r=child(['approve',ap,'--by','Philip','--confirm',digest(self.a)[:12],'--consent-evidence','again'],self.home);self.assertEqual(r.returncode,2);self.assertIn(b'approval already recorded',r.stderr)

class R1303TransactionalApply(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.home=self.root/'home';self.home.mkdir()
    def tearDown(self):self.t.cleanup()
    def fail_after_first(self):
        original=install.write_bytes;written=[]
        def fail_second(p,data):
            if len(written)==1:raise OSError('SYNTHETIC I/O failure on the second changed payload')
            original(p,data);written.append(str(p))
        return fail_second,written
    def test_interrupted_upgrade_restores_the_previous_deployment(self):
        self.assertEqual(install.bootstrap(self.home,True)['status'],'FILES_PREPARED');before=tree(self.home);state=self.home/'.ai-dev-workflow'
        changed=copy.deepcopy(roles());changed['roles']['researcher']['purpose']+=' (upgraded purpose)' # three adapters change: an upgrade with several payloads
        fail_second,written=self.fail_after_first()
        with mock.patch.object(install,'roles',lambda:changed),mock.patch.object(install,'write_bytes',side_effect=fail_second):
            with self.assertRaisesRegex(GateError,'every write of this apply was rolled back'):install.bootstrap(self.home,True)
        self.assertEqual(len(written),1) # the failure happened mid-apply, after a real write
        self.assertEqual(tree(self.home),before) # every byte, including managed.json and the first payload, is back
        self.assertFalse((state/'.txn-failed.json').exists());self.assertEqual(verify_package(state/'kit')['status'],'PACKAGE_BYTES_VERIFIED')
        self.assertEqual(read_json(state/'bootstrap.json')['status'],'FILES_PREPARED')
        with mock.patch.object(install,'roles',lambda:changed):self.assertEqual(install.bootstrap(self.home,True)['status'],'FILES_PREPARED') # the same upgrade succeeds once the fault is gone
        self.assertIn('(upgraded purpose)',read_text(self.home/'.cursor/agents/pw-researcher.md'))
    def test_interrupted_first_install_leaves_no_files_behind(self):
        fail_second,written=self.fail_after_first()
        with mock.patch.object(install,'write_bytes',side_effect=fail_second):
            with self.assertRaisesRegex(GateError,'rolled back'):install.bootstrap(self.home,True)
        self.assertEqual(len(written),1);self.assertEqual(tree(self.home),{}) # only empty folders may remain
        self.assertEqual(install.bootstrap(self.home,True)['status'],'FILES_PREPARED')
    def test_stale_removal_is_journaled_too(self):
        self.assertEqual(install.bootstrap(self.home,True)['status'],'FILES_PREPARED');state=self.home/'.ai-dev-workflow'
        m=install.Managed(state);extra=self.home/'.claude/skills/capability-router/OLD-RESOURCE.md';m.put(extra,b'left by an older version\n') # an owned, unchanged file this version no longer ships
        before=tree(self.home)
        with mock.patch.object(install,'stage_custom',side_effect=OSError('SYNTHETIC failure after the stale removal')): # the removal happens before the fault
            with self.assertRaisesRegex(GateError,'rolled back'):install.bootstrap(self.home,True)
        self.assertEqual(tree(self.home),before);self.assertTrue(extra.is_file()) # the deleted stale file and the managed journal are back
        install.bootstrap(self.home,True);self.assertFalse(extra.exists()) # the clean apply removes the stale owned file

class R1304DirectionAwareInstructions(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.home=self.root/'home';self.home.mkdir()
    def tearDown(self):self.t.cleanup()
    def test_project_contract_follows_the_primary_platform(self):
        for platform,brain,reviewer in [('claude','Claude plans (brain)','Codex independently reviews'),('codex','Codex plans (brain)','Claude independently reviews')]:
            (self.root/platform).mkdir();repo=make_repo(self.root/platform);install.init_project(repo,self.home,'cross-platform-triad',platform);text=read_text(repo/'AGENTS.md')
            self.assertIn(brain,text,platform);self.assertIn(reviewer,text,platform);self.assertNotIn('{{',text)
            self.assertIn('Promotion switches the active execution grant',text)
            d=install.draft_bundle(repo);self.assertEqual(d['agents'][0]['platform'],platform)
        template=read_text(ROOT/'templates/PROJECT-AGENTS.md');self.assertIn('{{BRAIN}}',template);self.assertIn('{{REVIEWER}}',template);self.assertNotIn('Claude plans;',template)
        rule=read_text(ROOT/'templates/CURSOR-USER-RULE.txt');self.assertNotIn('Claude規劃、Cursor實作、Codex獨立審核',rule);self.assertIn('Claude或Codex',rule)
        self.assertIn('Claude或Codex',read_text(ROOT/'03-PROJECT.md'));self.assertIn('Claude或Codex',read_text(ROOT/'docs/ACCEPTANCE.md'))
    def test_codex_led_triad_bundle_validates_and_authorizes(self):
        repo=make_repo(self.root);install.init_project(repo,self.home,'cross-platform-triad','codex');git(repo,'add','.');git(repo,'commit','-m','governance')
        b=bundle(repo);b['mode']='cross-platform-triad';b['agents']=[{'id':'brain','role':'control-tower','platform':'codex','permission':'read-only','model':'gpt-6-astra','effort':'medium'},
            {'id':'writer','role':'integration-owner','platform':'cursor','permission':'primary-writer','model':'cursor-auto','effort':'default'},
            {'id':'rev','role':'independent-reviewer','platform':'claude','permission':'read-only','model':'claude-opus-5','effort':'medium'}]
        self.assertEqual(gates.validate(b)['status'],'VALID_DRAFT');v=availability(self.root,b['agents'])
        r=gates.approve(b,repo,repo/'.ai/local/approvals','Philip',digest(b)[:12],'consent-fixture');self.assertTrue(gates.authorize(b,r,v,repo))

if __name__=='__main__':unittest.main()
