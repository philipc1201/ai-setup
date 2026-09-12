"""3.1.3: Codex A review of 3.1.2 (R15-01..R15-03). Counter-examples reproduced from the review probes, then fixed:
R15-01 a 3.1.1 boolean grant is migrated only when the probe behind it is identifiable in the record or its history, so the read grant keeps the
read probe's own evidence file instead of inheriting the newest (write) proof, and an untraceable boolean grants nothing; a pre-3.1.1 coarse
record stays the separate joint read+write fixture with its own evidence and date. R15-02 the catalog staging folder carries this apply's own
token, a pre-existing staging path is reported by preflight and never deleted, and unowned bytes survive both the failed and the successful path.
R15-03 every check of the rollback verification pass is guarded, so an I/O error there is reported as UNKNOWN and still reaches the INCOMPLETE
branch and the recovery journal. Synthetic fixtures only: temp homes and repos, no model calls, no real home."""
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
KEY='cursor:cursor-auto'
def iso(minutes_ago=0):return (datetime.now(timezone.utc)-timedelta(minutes=minutes_ago)).isoformat()
def proof(path,text):
    path.write_text(text,encoding='utf-8');return path
def tree(root):
    root=Path(root);return {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob('*')) if p.is_file() and not p.is_symlink()}

def record_311(evidence,capability,outcome,grants,previous=None,minutes_ago=0):
    """A record exactly as the 3.1.1 producer wrote it: boolean grants, one `last_probe`, and the record it replaced kept in `history`."""
    at=iso(minutes_ago)
    rec={'status':'AVAILABLE','kind':'auto-selector','selector':'auto','efforts':['default'],'auth':'subscription-login','verified_at':at,
         'evidence_path':str(Path(evidence).resolve()),'evidence_sha256':sha(Path(evidence)),'cli_help_verified':False,'tool_permissions_tested':False,
         'observed_model':'auto','grants':dict(grants),'last_probe':{'capability':capability,'outcome':outcome,'at':at}}
    rec['history']=([{k:v for k,v in previous.items() if k!='history'}]+list(previous.get('history') or []))[:10] if previous else []
    return rec

class R1501BooleanGrantProvenance(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.home=self.root/'home';self.home.mkdir();self.repo=make_repo(self.root)
        install.init_project(self.repo,self.home,'cross-platform-triad','cursor');git(self.repo,'add','.');git(self.repo,'commit','-m','governance')
        self.dest=self.home/'.ai-dev-workflow/availability.json';self.dest.parent.mkdir(parents=True)
        self.A=proof(self.root/'read.txt','SYNTHETIC Auto read probe, not native evidence\n')
        self.D=proof(self.root/'write.txt','SYNTHETIC Auto write probe, not native evidence\n')
        self.C=proof(self.root/'readonly.txt','SYNTHETIC Auto readonly-enforced probe, not native evidence\n')
        self.writer=bundle(self.repo);self.writer['mode']='cross-platform-triad';self.writer['agents'][0].update(platform='cursor',model='cursor-auto',effort='default');self.writer['acceptance']=NOOP
        self.reader=bundle(self.repo);self.reader['agents']=[{'id':'r','role':'researcher','platform':'cursor','permission':'read-only','model':'cursor-auto','effort':'default'}];self.reader['acceptance']=NOOP
        self.receipt=gates.approve(self.writer,self.repo,self.repo/'.ai/local/approvals','Philip',digest(self.writer)[:12],'consent-fixture')
        self.bp=self.root/'writer.json';self.rp=self.repo/'.ai/local/approvals'/(digest(self.writer)+'.json');write_json(self.bp,self.writer)
        first=record_311(self.A,'read','SUCCESS',{'read':True},minutes_ago=30) # the two-probe 3.1.1 sequence: read.txt then write.txt
        self.rec=record_311(self.D,'write','SUCCESS',{'read':True,'write':True},previous=first,minutes_ago=10)
        write_json(self.dest,{'mythos_enabled':False,'bindings':{KEY:self.rec}})
    def tearDown(self):self.t.cleanup()
    def v(self):return read_json(self.dest)
    def test_each_boolean_keeps_the_evidence_of_its_own_probe(self):
        r=gates.grant_record(self.rec,'read');w=gates.grant_record(self.rec,'write')
        self.assertEqual(r['evidence_path'],str(self.A.resolve()));self.assertEqual(w['evidence_path'],str(self.D.resolve())) # not both on write.txt
        self.assertEqual((r['at'],w['at']),(self.rec['history'][0]['last_probe']['at'],self.rec['last_probe']['at']))
        self.assertIn('history',r['source']);self.assertTrue(gates.authorize(self.writer,self.receipt,self.v(),self.repo))
        original=self.A.read_bytes();self.A.write_bytes(original+b'SYNTHETIC changed after the frozen read probe\n') # the Codex reproduction
        with self.assertRaisesRegex(GateError,'read capability grant on cursor:cursor-auto evidence changed'):gates.authorize(self.writer,self.receipt,self.v(),self.repo)
        with self.assertRaisesRegex(GateError,'read capability grant on cursor:cursor-auto evidence changed'):gates.validate(self.reader,True,self.v())
        self.A.write_bytes(original);self.assertTrue(gates.authorize(self.writer,self.receipt,self.v(),self.repo))
        self.D.write_bytes(self.D.read_bytes()+b'edited\n')
        with self.assertRaisesRegex(GateError,'write capability grant on cursor:cursor-auto evidence changed'):gates.authorize(self.writer,self.receipt,self.v(),self.repo)
    def test_migrating_through_the_cli_keeps_the_read_probe_evidence(self):
        self.A.write_bytes(self.A.read_bytes()+b'SYNTHETIC changed after the frozen read probe\n') # damaged BEFORE the migration, exactly as Codex ran it
        r=child(['record-binding','--platform','cursor','--model','cursor-auto','--efforts','default','--evidence',self.C,'--subscription-login-confirmed','--selector','auto','--capability','readonly-enforced','--outcome','TOOL_DENIED'],self.home)
        self.assertEqual(r.returncode,0,r.stderr)
        rec=self.v()['bindings'][KEY]
        self.assertEqual(rec['grants']['read']['evidence_path'],str(self.A.resolve())) # 3.1.2 migrated this onto write.txt
        self.assertEqual(rec['grants']['write']['evidence_path'],str(self.D.resolve()))
        self.assertEqual(rec['grants']['readonly-enforced']['evidence_path'],str(self.C.resolve()))
        with self.assertRaisesRegex(GateError,'read capability grant on cursor:cursor-auto evidence changed'):gates.authorize(self.writer,self.receipt,self.v(),self.repo)
        p=child(['promote',self.bp,'--receipt',self.rp,'--availability',self.dest],self.home);self.assertEqual(p.returncode,2,p.stdout);self.assertIn(b'evidence changed',p.stderr)
        a=child(['acceptance',self.bp,'--receipt',self.rp,'--availability',self.dest,'--execute'],self.home);self.assertEqual(a.returncode,2,a.stdout);self.assertIn(b'evidence changed',a.stderr)
    def test_an_untraceable_boolean_grants_nothing(self):
        lost=copy.deepcopy(self.rec);lost['history']=[] # the read probe is no longer in history (capped, pruned or never carried)
        self.assertIsNone(gates.grant_record(lost,'read'));self.assertIsNotNone(gates.grant_record(lost,'write'))
        write_json(self.dest,{'mythos_enabled':False,'bindings':{KEY:lost}})
        with self.assertRaisesRegex(GateError,'read capability not verified'):gates.authorize(self.writer,self.receipt,self.v(),self.repo)
        r=child(['record-binding','--platform','cursor','--model','cursor-auto','--efforts','default','--evidence',self.C,'--subscription-login-confirmed','--selector','auto','--capability','readonly-enforced','--outcome','TOOL_DENIED'],self.home)
        self.assertEqual(r.returncode,0,r.stderr);self.assertNotIn('read',self.v()['bindings'][KEY]['grants']) # not migrated, not invented
        denied=record_311(self.D,'write','TOOL_DENIED',{'read':True,'write':True},previous=record_311(self.A,'read','SUCCESS',{'read':True},minutes_ago=30),minutes_ago=10)
        self.assertIsNone(gates.grant_record(denied,'write')) # a boolean contradicted by the probe it names is not a grant
    def test_a_grant_without_any_evidence_is_refused(self):
        hand=copy.deepcopy(self.rec);hand['grants']={'read':{'granted':True,'outcome':'SUCCESS','at':iso(1),'source':'hand written'},'write':True}
        write_json(self.dest,{'mythos_enabled':False,'bindings':{KEY:hand}})
        with self.assertRaisesRegex(GateError,'read capability grant on cursor:cursor-auto has no identifiable probe evidence'):gates.validate(self.reader,True,self.v())
    def test_the_pre_311_coarse_record_keeps_its_own_evidence_and_date(self):
        b=bundle(self.repo);legacy=availability(self.root,b['agents']);rec=legacy['bindings']['claude:claude-sonnet-5']
        del rec['grants'];del rec['last_probe'] # Philip's real 2026-09-06 shape: one fixture covered read and write
        for cap in ('read','write'):
            e=gates.grant_record(rec,cap);self.assertEqual((e['evidence_path'],e['at']),(rec['evidence_path'],rec['verified_at']),cap);self.assertIn('one fixture covered read and write',e['source'])
        self.assertEqual(gates.validate(b,True,legacy)['status'],'AUTHORIZED_SCHEMA')

class R1502OwnedStagingPath(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.home=self.root/'home';self.home.mkdir()
    def tearDown(self):self.t.cleanup()
    def failing_copytree(self):
        real=install.shutil.copytree;seen=[]
        def fail(src,dst,*a,**kw):
            seen.append(str(dst));raise OSError('SYNTHETIC failure just after staging was created')
        return fail,seen
    def recording_copytree(self):
        real=install.shutil.copytree;seen=[]
        def rec(src,dst,*a,**kw):
            # Only the installer's own calls are staging folders: shutil recurses through the same (patched) name for sub-folders such as release-gate/references (3.2.0).
            if Path(dst).parent==self.home/'.ai-dev-workflow/catalog':seen.append(Path(dst).name)
            return real(src,dst,*a,**kw)
        return rec,seen
    def test_a_pre_existing_staging_path_is_reported_and_never_deleted(self):
        stale=self.home/'.ai-dev-workflow/catalog/capability-router.txn-staging';stale.mkdir(parents=True)
        sentinel=proof(stale/'user-owned-note.txt','SYNTHETIC pre-existing unowned content; must survive\n');before=tree(self.home) # the Codex fixture
        conflicts=install.bootstrap(self.home,False)['conflicts']
        self.assertTrue(any(c['status']=='stale-staging' and c['path']==str(stale) for c in conflicts),conflicts) # 3.1.2 previewed zero conflicts
        with self.assertRaisesRegex(GateError,'stale-staging'):install.bootstrap(self.home,True)
        self.assertEqual(tree(self.home),before);self.assertTrue(sentinel.is_file()) # nothing written, nothing deleted
        install.rmtree_force(stale);self.assertEqual(install.bootstrap(self.home,True)['status'],'FILES_PREPARED') # the operator moves it aside, then the apply is ordinary
    def test_staging_folders_belong_to_this_apply(self):
        rec,seen=self.recording_copytree()
        with mock.patch.object(install.shutil,'copytree',side_effect=rec):self.assertEqual(install.bootstrap(self.home,True)['status'],'FILES_PREPARED')
        self.assertTrue(seen)
        for name in seen:
            self.assertRegex(name,r'\.txn-staging-[0-9a-f]{12}$');self.assertFalse(name.endswith('.txn-staging'))
        self.assertEqual(len({n.rsplit('-',1)[1] for n in seen}),1) # one token per apply
        self.assertFalse([p for p in (self.home/'.ai-dev-workflow/catalog').rglob('*') if '.txn-staging' in p.name])
    def test_unowned_catalog_bytes_survive_both_paths(self):
        self.assertEqual(install.bootstrap(self.home,True)['status'],'FILES_PREPARED')
        note=proof(self.home/'.ai-dev-workflow/catalog/user-owned-note.txt','SYNTHETIC operator note in the catalog folder\n')
        install.rmtree_force(self.home/'.ai-dev-workflow/catalog/capability-router');before=tree(self.home)
        fail,seen=self.failing_copytree()
        with mock.patch.object(install.shutil,'copytree',side_effect=fail):
            with self.assertRaisesRegex(GateError,'rolled back and verified'):install.bootstrap(self.home,True)
        self.assertEqual(tree(self.home),before);self.assertTrue(note.is_file())
        self.assertFalse([p for p in (self.home/'.ai-dev-workflow/catalog').rglob('*') if '.txn-staging' in p.name])
        self.assertEqual(install.bootstrap(self.home,True)['status'],'FILES_PREPARED');self.assertTrue(note.is_file())

class R1503VerificationSafeRollback(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.home=self.root/'home';self.home.mkdir()
    def tearDown(self):self.t.cleanup()
    def upgrade(self):
        changed=copy.deepcopy(roles());changed['roles']['researcher']['purpose']+=' (upgraded purpose)';return changed
    def faults(self):
        real_write=install.write_bytes;real_read=Path.read_bytes;written=[];failed=[False]
        def fail_write(p,data):
            if written:failed[0]=True;raise PermissionError('SYNTHETIC write access lost after the first payload')
            real_write(p,data);written.append(Path(p))
        def deny_read(p):
            if failed[0] and written and p==written[0]:raise PermissionError('SYNTHETIC target denies the verification read')
            return real_read(p)
        return fail_write,deny_read,written,failed
    def journal(self):return read_json(self.home/'.ai-dev-workflow/.txn-failed.json')
    def test_an_unreadable_path_is_reported_unknown_with_a_journal(self):
        self.assertEqual(install.bootstrap(self.home,True)['status'],'FILES_PREPARED')
        fail_write,deny_read,written,failed=self.faults();before=tree(self.home)
        with mock.patch.object(install,'roles',lambda:self.upgrade()),mock.patch.object(install,'write_bytes',side_effect=fail_write),mock.patch.object(Path,'read_bytes',deny_read):
            with self.assertRaisesRegex(GateError,'rollback INCOMPLETE'):install.bootstrap(self.home,True) # 3.1.2 raised PermissionError out of rollback(): no journal at all
        problems=self.journal()['restore_problems']
        self.assertTrue(any(p['path']==str(written[0]) and p['error'].startswith('UNKNOWN') for p in problems),problems)
        after={k:v for k,v in tree(self.home).items() if not k.endswith('.txn-failed.json')} # the journal is the one new file the failed apply is meant to leave
        self.assertEqual(after,before) # the bytes were restored; only the verification could not read them back
    def test_a_denied_restore_and_a_denied_read_both_reach_the_journal(self):
        self.assertEqual(install.bootstrap(self.home,True)['status'],'FILES_PREPARED')
        fail_write,deny_read,written,failed=self.faults();real_replace=os.replace;denied=[]
        def deny_replace(src,dst):
            if failed[0] and written and Path(dst)==written[0]:denied.append(str(dst));raise PermissionError('SYNTHETIC target also denies the restore replacement')
            return real_replace(src,dst)
        with mock.patch.object(install,'roles',lambda:self.upgrade()),mock.patch.object(install,'write_bytes',side_effect=fail_write),mock.patch.object(install.os,'replace',side_effect=deny_replace),mock.patch.object(Path,'read_bytes',deny_read):
            with self.assertRaisesRegex(GateError,'rollback INCOMPLETE'):install.bootstrap(self.home,True) # the Codex probe_unverifiable_rollback case
        problems=self.journal()['restore_problems'];self.assertTrue(denied)
        self.assertTrue(any('denies the restore replacement' in p['error'] for p in problems),problems) # the restore error is kept ...
        self.assertTrue(any(p['error'].startswith('UNKNOWN') for p in problems),problems) # ... and the verification failure is added, not swallowed
        self.assertEqual(read_json(self.home/'.ai-dev-workflow/bootstrap.json')['status'],'FILES_PREPARED')
    def test_a_rollback_that_raises_still_writes_the_journal(self):
        self.assertEqual(install.bootstrap(self.home,True)['status'],'FILES_PREPARED')
        fail_write,deny_read,written,failed=self.faults()
        def explode(self_):raise RuntimeError('SYNTHETIC rollback machinery failure')
        with mock.patch.object(install,'roles',lambda:self.upgrade()),mock.patch.object(install,'write_bytes',side_effect=fail_write),mock.patch.object(install.Txn,'rollback',explode):
            with self.assertRaisesRegex(GateError,'rollback INCOMPLETE'):install.bootstrap(self.home,True)
        self.assertIn('rollback itself raised RuntimeError',self.journal()['restore_problems'][0]['error'])

if __name__=='__main__':unittest.main()
