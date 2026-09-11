"""3.1.2: Codex A review of 3.1.1 (R14-01..R14-03). Counter-examples reproduced from the review probes, then fixed:
R14-01 every capability grant keeps the proof of its own probe (outcome, time, frozen evidence file + hash) and the consumer checks each grant
against that proof, so editing an earlier proof or letting it age past 7 days refuses the use and a later probe of another capability never
renews it; legacy records migrate onto their real evidence file and date. R14-02 a packaged skill is copied into a journaled staging folder and
moved into place atomically, the rollback removes created folders first and verifies the result before "rolled back" is claimed, and an
incomplete restore is reported as such. R14-03 the CLI check is its own dated proof that later capability probes carry forward unchanged, so the
documented two-step recording keeps the writer dispatchable. Synthetic fixtures only: temp homes and repos, no model calls, no real home."""
from __future__ import annotations
import unittest,tempfile,copy,sys,os,hashlib
from pathlib import Path
from datetime import datetime,timedelta,timezone
from unittest import mock
from engine.core import *
from engine import gates,install,workers
from tests.test_control import make_repo,bundle,worker,availability
from tests.test_fix_install import child,out_json

NOOP=[{'id':'noop','type':'command','argv':[sys.executable,'-c','pass']}]
SCRUB={k:'' for k in workers.BILLING_KEYS}
def old_iso(days=8):return (datetime.now(timezone.utc)-timedelta(days=days)).isoformat()
def tree(root):
    root=Path(root);return {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob('*')) if p.is_file() and not p.is_symlink()}
def proof(path,text):
    path.write_text(text,encoding='utf-8');return path

class R1401PerGrantProof(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.home=self.root/'home';self.home.mkdir();self.repo=make_repo(self.root)
        install.init_project(self.repo,self.home,'cross-platform-triad','cursor');git(self.repo,'add','.');git(self.repo,'commit','-m','governance')
        self.dest=self.home/'.ai-dev-workflow/availability.json';self.key='cursor:cursor-auto'
        self.writer=bundle(self.repo);self.writer['mode']='cross-platform-triad';self.writer['agents'][0].update(platform='cursor',model='cursor-auto',effort='default');self.writer['acceptance']=NOOP
        self.reader=bundle(self.repo);self.reader['agents']=[{'id':'r','role':'researcher','platform':'cursor','permission':'read-only','model':'cursor-auto','effort':'default'}];self.reader['acceptance']=NOOP
        self.receipt=gates.approve(self.writer,self.repo,self.repo/'.ai/local/approvals','Philip',digest(self.writer)[:12],'consent-fixture')
        self.bp=self.root/'writer.json';self.rp=self.repo/'.ai/local/approvals'/(digest(self.writer)+'.json');write_json(self.bp,self.writer)
        self.A=proof(self.root/'read-success.txt','SYNTHETIC Auto read probe SUCCESS; not native evidence\n');self.B=proof(self.root/'write-success.txt','SYNTHETIC Auto write probe SUCCESS; not native evidence\n')
    def tearDown(self):self.t.cleanup()
    def bind(self,evidence,cap,outcome='SUCCESS',*extra):return child(['record-binding','--platform','cursor','--model','cursor-auto','--efforts','default','--evidence',evidence,'--subscription-login-confirmed','--selector','auto','--capability',cap,'--outcome',outcome,*extra],self.home)
    def rec(self):return read_json(self.dest)['bindings'][self.key]
    def test_each_grant_keeps_its_own_frozen_proof(self):
        self.assertEqual(self.bind(self.A,'read').returncode,0);self.assertEqual(self.bind(self.B,'write').returncode,0)
        rec=self.rec();self.assertEqual((rec['grants']['read']['evidence_path'],rec['grants']['write']['evidence_path']),(str(self.A.resolve()),str(self.B.resolve())))
        v=read_json(self.dest);self.assertTrue(gates.authorize(self.writer,self.receipt,v,self.repo));self.assertEqual(gates.validate(self.reader,True,v)['status'],'AUTHORIZED_SCHEMA')
        original=self.A.read_bytes();self.A.write_bytes(original+b'edited after recording\n') # the Codex reproduction: only the EARLIER proof is touched
        with self.assertRaisesRegex(GateError,'read capability grant on cursor:cursor-auto evidence changed'):gates.validate(self.reader,True,v)
        with self.assertRaisesRegex(GateError,'read capability grant on cursor:cursor-auto evidence changed'):gates.authorize(self.writer,self.receipt,v,self.repo)
        p=child(['promote',self.bp,'--receipt',self.rp,'--availability',self.dest],self.home);self.assertEqual(p.returncode,2,p.stdout);self.assertIn(b'evidence changed',p.stderr)
        a=child(['acceptance',self.bp,'--receipt',self.rp,'--availability',self.dest,'--execute'],self.home);self.assertEqual(a.returncode,2,a.stdout);self.assertIn(b'evidence changed',a.stderr)
        self.A.write_bytes(original);self.assertTrue(gates.authorize(self.writer,self.receipt,v,self.repo))
        self.B.write_bytes(self.B.read_bytes()+b'edited\n') # the LATEST proof is also the record's own evidence: editing it refuses every use of the record, writer and reader alike
        with self.assertRaisesRegex(GateError,'hash mismatch'):gates.authorize(self.writer,self.receipt,v,self.repo)
        with self.assertRaisesRegex(GateError,'hash mismatch'):gates.validate(self.reader,True,v)
    def test_a_new_probe_never_renews_an_older_grant(self):
        self.assertEqual(self.bind(self.A,'read').returncode,0);self.assertEqual(self.bind(self.B,'write').returncode,0)
        v=read_json(self.dest);stale=old_iso(8);v['bindings'][self.key]['grants']['read']['at']=stale;write_json(self.dest,v)
        with self.assertRaisesRegex(GateError,'read capability grant on cursor:cursor-auto is older than 7 days'):gates.validate(self.reader,True,v)
        with self.assertRaisesRegex(GateError,'read capability grant on cursor:cursor-auto is older than 7 days'):gates.authorize(self.writer,self.receipt,v,self.repo)
        B2=proof(self.root/'write-success-2.txt','SYNTHETIC second write probe\n');self.assertEqual(self.bind(B2,'write').returncode,0) # a fresh WRITE probe ...
        rec=self.rec();self.assertEqual(rec['grants']['read']['at'],stale);self.assertEqual(rec['grants']['write']['evidence_path'],str(B2.resolve())) # ... leaves the read grant's own time untouched
        with self.assertRaisesRegex(GateError,'read capability grant on cursor:cursor-auto is older than 7 days'):gates.validate(self.reader,True,read_json(self.dest))
        A2=proof(self.root/'read-success-2.txt','SYNTHETIC second read probe\n');self.assertEqual(self.bind(A2,'read').returncode,0)
        v=read_json(self.dest);self.assertEqual(gates.validate(self.reader,True,v)['status'],'AUTHORIZED_SCHEMA');self.assertTrue(gates.authorize(self.writer,self.receipt,v,self.repo))
    def test_boolean_grants_of_3_1_1_are_read_against_their_own_traced_probe(self):
        # 3.1.2 mapped every 3.1.1 boolean onto the record's newest proof; 3.1.3 (Codex R15-01) traces each boolean to the probe that earned it and
        # grants nothing when that probe cannot be identified. The tamper check therefore lands on the READ proof, not on the record's write proof.
        v=availability(self.root,self.reader['agents']);rec=v['bindings'][self.key]
        rec['grants']={'read':True,'write':True};rec['last_probe']={'capability':'write','outcome':'SUCCESS','at':rec['verified_at']};rec['history']=[]
        with self.assertRaisesRegex(GateError,'read capability not verified'):gates.validate(self.reader,True,v)
        earlier=proof(self.root/'earlier-read.txt','SYNTHETIC earlier read probe\n')
        rec['history']=[{'evidence_path':str(earlier.resolve()),'evidence_sha256':sha(earlier),'verified_at':rec['verified_at'],'last_probe':{'capability':'read','outcome':'SUCCESS','at':rec['verified_at']}}]
        self.assertEqual(gates.validate(self.reader,True,v)['status'],'AUTHORIZED_SCHEMA')
        self.assertEqual(gates.grant_record(rec,'read')['evidence_path'],str(earlier.resolve()))
        earlier.write_bytes(b'edited earlier read proof\n')
        with self.assertRaisesRegex(GateError,'read capability grant on cursor:cursor-auto evidence changed'):gates.validate(self.reader,True,v)

class R1401LegacyMigration(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.home=self.root/'home';self.home.mkdir();self.repo=make_repo(self.root)
        install.init_project(self.repo,self.home,'single-primary-dispatch','claude');git(self.repo,'add','.');git(self.repo,'commit','-m','governance')
        self.b=bundle(self.repo);w=worker(self.root,self.repo);w.update(platform='claude',model='claude-sonnet-5',effort='medium');self.b['agents'].append(w);self.b['selections']=[];self.b['acceptance']=NOOP
        self.r=gates.approve(self.b,self.repo,self.root/'approvals','Philip',digest(self.b)[:12],'consent-fixture')
        self.dest=self.home/'.ai-dev-workflow/availability.json';self.key='claude:claude-sonnet-5'
        self.legacy=proof(self.root/'claude-2026-09-06.txt','SYNTHETIC legacy Claude fixture read/write evidence\n')
        self.dest.parent.mkdir(parents=True);write_json(self.dest,{'mythos_enabled':False,'bindings':{self.key:{'status':'AVAILABLE','efforts':['medium'],'auth':'subscription-login','verified_at':old_iso(8),'evidence_path':str(self.legacy),'evidence_sha256':sha(self.legacy),'cli_help_verified':True,'tool_permissions_tested':True,'observed_model':'claude-sonnet-5'}}}) # Philip's real record shape, aged
    def tearDown(self):self.t.cleanup()
    def bind(self,evidence,cap,*extra):return child(['record-binding','--platform','claude','--model','claude-sonnet-5','--efforts','medium','--evidence',evidence,'--subscription-login-confirmed','--capability',cap,'--outcome','SUCCESS',*extra],self.home)
    def dispatch(self):
        with mock.patch.dict(os.environ,SCRUB):return workers.dispatch(self.repo,self.b,self.r,read_json(self.dest),'one',False)
    def test_a_fresh_read_probe_does_not_renew_the_legacy_write_grant(self):
        with self.assertRaisesRegex(GateError,'older than 7 days'):self.dispatch() # stale before anything new (the Codex reproduction)
        P=proof(self.root/'fresh-read.txt','SYNTHETIC fresh read probe\n');self.assertEqual(self.bind(P,'read','--cli-tested').returncode,0)
        rec=read_json(self.dest)['bindings'][self.key]
        self.assertEqual(rec['grants']['read']['evidence_path'],str(P.resolve()));self.assertTrue(rec['grants']['write']['granted'])
        self.assertEqual((rec['grants']['write']['evidence_path'],rec['grants']['write']['at']),(str(self.legacy),rec['history'][0]['verified_at'])) # migrated onto its REAL file and date
        self.assertIn('legacy',rec['grants']['write']['source'])
        with self.assertRaisesRegex(GateError,'write capability grant on claude:claude-sonnet-5 is older than 7 days'):self.dispatch() # the old write grant stays stale
        reader=bundle(self.repo);reader['agents']=[{'id':'r','role':'researcher','platform':'claude','permission':'read-only','model':'claude-sonnet-5','effort':'medium'}]
        self.assertEqual(gates.validate(reader,True,read_json(self.dest))['status'],'AUTHORIZED_SCHEMA') # the fresh read grant serves readers
        W=proof(self.root/'fresh-write.txt','SYNTHETIC fresh write probe\n');self.assertEqual(self.bind(W,'write').returncode,0)
        self.assertEqual(self.dispatch()['status'],'PREVIEW_NO_MODEL_CALL')

class R1402StagedCatalogCopy(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.home=self.root/'home';self.home.mkdir()
    def tearDown(self):self.t.cleanup()
    def partial_copytree(self):
        real=install.shutil.copytree;attempts=[]
        def partial_file(src,dst,**kw):
            data=Path(src).read_bytes();Path(dst).write_bytes(data[:max(1,len(data)//2)]);attempts.append(str(dst))
            raise OSError('SYNTHETIC disk I/O failure after a partial catalog file was written')
        return (lambda src,dst,*a,**kw:real(src,dst,*a,copy_function=partial_file,**kw)),attempts
    def test_partial_catalog_copy_is_rolled_back_and_the_retry_is_clean(self):
        failing,attempts=self.partial_copytree()
        with mock.patch.object(install.shutil,'copytree',side_effect=failing):
            with self.assertRaisesRegex(GateError,'rolled back and verified') as cm:install.bootstrap(self.home,True)
        self.assertEqual(len(attempts),1,'the apply failed before the patched copy recorded an attempt; installer said: '+str(cm.exception)) # 3.1.12: diagnosable next time
        self.assertEqual(tree(self.home),{}) # the half-written file went with its staged folder
        self.assertFalse(list(self.home.rglob('*.txn-staging')));self.assertFalse((self.home/'.ai-dev-workflow/.txn-failed.json').exists())
        self.assertEqual(install.bootstrap(self.home,False)['conflicts'],[]) # no custom-catalog-drift: the retry is ordinary
        self.assertEqual(install.bootstrap(self.home,True)['status'],'FILES_PREPARED')
    def test_partial_copy_during_an_upgrade_keeps_the_old_deployment(self):
        self.assertEqual(install.bootstrap(self.home,True)['status'],'FILES_PREPARED');state=self.home/'.ai-dev-workflow'
        install.rmtree_force(state/'catalog/capability-router');before=tree(self.home) # a catalog entry that the next apply must copy again (copied files keep read-only bits on Windows)
        failing,attempts=self.partial_copytree()
        with mock.patch.object(install.shutil,'copytree',side_effect=failing):
            with self.assertRaisesRegex(GateError,'rolled back and verified') as cm:install.bootstrap(self.home,True)
        self.assertEqual(tree(self.home),before,'the upgrade did not roll back to the old deployment; installer said: '+str(cm.exception)) # 3.1.13: diagnosable like the case above
        self.assertEqual(verify_package(state/'kit')['status'],'PACKAGE_BYTES_VERIFIED')
        self.assertEqual(install.bootstrap(self.home,True)['status'],'FILES_PREPARED');self.assertTrue((state/'catalog/capability-router/SKILL.md').is_file())
    def test_an_incomplete_restore_is_reported_not_claimed(self):
        failing,attempts=self.partial_copytree();real_rmtree=install.shutil.rmtree
        def stubborn(path,*a,**kw):
            if '.txn-staging' in str(path):raise OSError('SYNTHETIC: staging folder cannot be removed') # 3.1.3 (R15-02): the staging name now carries this apply's token
            return real_rmtree(path,*a,**kw)
        with mock.patch.object(install.shutil,'copytree',side_effect=failing),mock.patch.object(install,'rmtree_force',side_effect=stubborn):
            with self.assertRaisesRegex(GateError,'rollback INCOMPLETE'):install.bootstrap(self.home,True)
        journal=self.home/'.ai-dev-workflow/.txn-failed.json';self.assertTrue(journal.is_file())
        problems=read_json(journal)['restore_problems'];self.assertTrue(any('.txn-staging' in p['path'] for p in problems))

class R1403CliProofCarriedForward(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.home=self.root/'home';self.home.mkdir();self.repo=make_repo(self.root)
        install.init_project(self.repo,self.home,'single-primary-dispatch','claude');git(self.repo,'add','.');git(self.repo,'commit','-m','governance')
        self.b=bundle(self.repo);self.b['agents'].append(worker(self.root,self.repo));self.b['selections']=[];self.b['acceptance']=NOOP # Codex gpt-5.6-terra isolated writer
        self.r=gates.approve(self.b,self.repo,self.root/'approvals','Philip',digest(self.b)[:12],'consent-fixture');self.dest=self.home/'.ai-dev-workflow/availability.json';self.key='codex:gpt-5.6-terra'
        self.dest.parent.mkdir(parents=True);write_json(self.dest,availability(self.root,[self.b['agents'][0]])) # the Claude main agent's synthetic record; the Codex worker binding comes from the CLI below
        self.P1=proof(self.root/'read-with-cli.txt','SYNTHETIC read probe + CLI help check\n');self.P2=proof(self.root/'write-only.txt','SYNTHETIC write probe\n')
    def tearDown(self):self.t.cleanup()
    def bind(self,evidence,cap,*extra):return child(['record-binding','--platform','codex','--model','gpt-5.6-terra','--efforts','medium','--evidence',evidence,'--subscription-login-confirmed','--capability',cap,'--outcome','SUCCESS',*extra],self.home)
    def dispatch(self):
        with mock.patch.dict(os.environ,SCRUB):return workers.dispatch(self.repo,self.b,self.r,read_json(self.dest),'one',False)
    def test_documented_two_step_recording_keeps_the_cli_check(self):
        self.assertEqual(self.bind(self.P1,'read','--cli-tested').returncode,0);self.assertEqual(self.bind(self.P2,'write').returncode,0) # exactly the 02-NATIVE-VERIFY sequence
        rec=read_json(self.dest)['bindings'][self.key];self.assertTrue(rec['cli_help_verified']);self.assertEqual(rec['cli_check']['evidence_path'],str(self.P1.resolve()))
        self.assertEqual(self.dispatch()['status'],'PREVIEW_NO_MODEL_CALL') # the Codex reproduction: no longer refused
        P1b=proof(self.root/'read-again.txt','SYNTHETIC later read probe without the CLI flag\n');self.assertEqual(self.bind(P1b,'read').returncode,0) # the read grant moves to P1b; the CLI check still cites P1
        self.assertEqual(read_json(self.dest)['bindings'][self.key]['cli_check']['evidence_path'],str(self.P1.resolve()))
        original=self.P1.read_bytes();self.P1.write_bytes(original+b'edited\n')
        with self.assertRaisesRegex(GateError,'CLI check on codex:gpt-5.6-terra evidence changed'):self.dispatch() # only the CLI proof is broken now
        self.P1.write_bytes(original);self.assertEqual(self.dispatch()['status'],'PREVIEW_NO_MODEL_CALL')
        v=read_json(self.dest);v['bindings'][self.key]['cli_check']['at']=old_iso(8);write_json(self.dest,v)
        with self.assertRaisesRegex(GateError,'CLI check on codex:gpt-5.6-terra is older than 7 days'):self.dispatch()
        P3=proof(self.root/'write-with-cli.txt','SYNTHETIC write probe + CLI re-check\n');self.assertEqual(self.bind(P3,'write','--cli-tested').returncode,0)
        self.assertEqual(read_json(self.dest)['bindings'][self.key]['cli_check']['evidence_path'],str(P3.resolve()));self.assertEqual(self.dispatch()['status'],'PREVIEW_NO_MODEL_CALL')
    def test_a_never_checked_cli_is_still_refused(self):
        self.assertEqual(self.bind(self.P1,'read').returncode,0);self.assertEqual(self.bind(self.P2,'write').returncode,0)
        self.assertFalse(read_json(self.dest)['bindings'][self.key]['cli_help_verified'])
        with self.assertRaisesRegex(GateError,'native CLI flags not verified'):self.dispatch()

if __name__=='__main__':unittest.main()
