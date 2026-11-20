"""3.2.3 (2026-09-12): third batch from the ignite-marketing run (Windows + OneDrive) and the first large upstream fetch.
(1) core.write_bytes retries os.replace on a transient PermissionError (OneDrive grabs a just-written file; WinError 5/32) and gives up
    with a named GateError, never a raw traceback.
(2) install.Managed.put undoes its own file write when the journal (managed.json) cannot be written, so disk and journal never disagree:
    a promote interrupted by a sync lock leaves nothing "unmanaged" and the retry succeeds without manual cleanup. Per-file journaling
    itself stays (3.1.1 R13-03 crash consistency).
(3) catalogue.fetch gives the network fetch and the checkout a long timeout (a 447 MB upstream timed out at the 60 s default and left a
    stale index.lock), and core.run turns subprocess.TimeoutExpired into a named GateError.
(4) The three hyperframes registry records carry the 2026-09-12 curator caveats.
Scratch homes and fixture repositories only; no network; no model calls."""
from __future__ import annotations
import os,sys,unittest,tempfile,hashlib,copy
from pathlib import Path
from unittest import mock
from engine import core,install,catalogue,gates
from engine.core import *
from tests.test_control import bundle,availability
from tests.test_fix_install import init_repo

RID='social-visual-production'
def denied():return PermissionError(13,'Access is denied')

class ReplaceRetry(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.dir=Path(self.t.name).resolve();self.target=self.dir/'managed.json'
    def tearDown(self):self.t.cleanup()
    def test_write_bytes_retries_a_transient_permission_error(self):
        real=os.replace;calls=[]
        def flaky(src,dst):
            calls.append(dst)
            if len(calls)<=3:raise denied()
            return real(src,dst)
        with mock.patch.object(core.os,'replace',flaky),mock.patch.object(core.time,'sleep',lambda s:None):write_bytes(self.target,b'{"a":1}')
        self.assertEqual(self.target.read_bytes(),b'{"a":1}');self.assertEqual(len(calls),4)
        self.assertEqual([p.name for p in self.dir.iterdir()],['managed.json']) # no temp file left behind
    def test_write_bytes_gives_up_with_a_named_error_and_leaves_no_temp_file(self):
        with mock.patch.object(core.os,'replace',lambda s,d:(_ for _ in ()).throw(denied())),mock.patch.object(core.time,'sleep',lambda s:None):
            with self.assertRaises(GateError) as cm:write_bytes(self.target,b'x')
        self.assertIn(str(self.target),str(cm.exception));self.assertIn('Access is denied',str(cm.exception));self.assertIn('sync',str(cm.exception).lower())
        self.assertFalse(self.target.exists());self.assertEqual(list(self.dir.iterdir()),[])

class JournalUndo(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.state=self.root/'state';self.state.mkdir()
        self.m=install.Managed(self.state);self.p=self.root/'skills/x/SKILL.md'
    def tearDown(self):self.t.cleanup()
    def test_new_file_is_removed_when_the_journal_cannot_be_written(self):
        with mock.patch.object(install,'write_json',side_effect=GateError('journal locked by a sync client')):
            with self.assertRaises(GateError) as cm:self.m.put(self.p,b'new')
        self.assertIn('undone',str(cm.exception));self.assertFalse(self.p.exists());self.assertNotIn(str(self.p.absolute()),self.m.data);self.assertFalse((self.state/'managed.json').exists())
    def test_updated_file_is_restored_when_the_journal_cannot_be_written(self):
        self.m.put(self.p,b'old');before=copy.deepcopy(self.m.data);self.assertEqual(self.p.read_bytes(),b'old')
        with mock.patch.object(install,'write_json',side_effect=denied()):
            with self.assertRaises(GateError):self.m.put(self.p,b'new')
        self.assertEqual(self.p.read_bytes(),b'old');self.assertEqual(self.m.data,before)
        self.assertEqual(read_json(self.state/'managed.json'),before) # the on-disk journal was never touched by the failed put

class PromoteUnderSyncLock(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();install.bootstrap(self.root,True)
        self.repo=init_repo(self.root,'single-primary-dispatch','claude')
        self.b=bundle(self.repo);self.b['selections']=[{'id':RID,'phase':'implementation','surface':'ig','operation':'build'}]+[{'id':d,'phase':'implementation','surface':'ig','operation':'method'} for d in registry()[RID]['dependencies']]
        self.v=availability(self.root,self.b['agents']);self.r=gates.approve(self.b,self.repo,self.repo/'.ai/local/approvals','Philip',digest(self.b)[:12],'consent-fixture')
    def tearDown(self):self.t.cleanup()
    def test_a_journal_failure_mid_promote_leaves_disk_and_journal_consistent_and_the_retry_needs_no_cleanup(self):
        real=install.write_json;n={'managed':0}
        def flaky(path,obj):
            if Path(path).name=='managed.json':
                n['managed']+=1
                if n['managed']==2:raise denied() # the sync client grabs the journal on the second projected file
            return real(path,obj)
        with mock.patch.object(install,'write_json',flaky):
            with self.assertRaises(GateError) as cm:install.promote(self.root,self.repo,self.b,self.r,self.v)
        self.assertIn('undone',str(cm.exception))
        m=install.Managed(self.repo/'.ai/local');projected=[p for d in ['.claude/skills','.agents/skills'] for p in (self.repo/d).rglob('*') if p.is_file()]
        for p in projected:self.assertIn(str(p.absolute()),m.data,'file on disk but not journaled: '+str(p)) # nothing unmanaged left behind
        self.assertFalse((self.repo/'.ai/local/PROMOTED.json').exists())
        out=install.promote(self.root,self.repo,self.b,self.r,self.v) # no manual rmtree, no move-aside
        self.assertEqual((out['status'],[x['id'] for x in out['records']]),('PROMOTED',[RID]));self.assertTrue((self.repo/'.claude/skills'/RID/'SKILL.md').is_file())

class FetchTimeouts(unittest.TestCase):
    def test_fetch_and_checkout_get_a_long_timeout(self):
        calls=[]
        class R:
            def __init__(self,rc,out=''):self.returncode=rc;self.stdout=out
        def fake_git(repo,*args,check=True,timeout=60):
            calls.append((args[0],timeout));return R(1) if args[0]=='cat-file' else R(0,'')
        rec=registry()['hyperframes-core']
        with tempfile.TemporaryDirectory() as d:
            with mock.patch.object(catalogue,'git',fake_git),mock.patch.object(catalogue,'stage_from_checkout',lambda state,r,cache:{'id':r['id']}):
                self.assertEqual(catalogue.fetch(Path(d),['hyperframes-core'],True),[{'id':'hyperframes-core'}])
        by={op:t for op,t in calls};self.assertGreaterEqual(by['fetch'],600);self.assertGreaterEqual(by['checkout'],600);self.assertEqual(by['cat-file'],60)
        self.assertEqual(catalogue.FETCH_TIMEOUT,by['fetch']);self.assertEqual(rec['commit'],'ea7e1dbd0bd2afb77370b946461c4ea16afdb387')
    def test_run_timeout_is_a_named_gate_error(self):
        with self.assertRaises(GateError) as cm:run([sys.executable,'-c','import time;time.sleep(5)'],timeout=0.5)
        self.assertIn('timed out',str(cm.exception));self.assertIn(sys.executable,str(cm.exception));self.assertIn('0.5',str(cm.exception))

class HyperframesNotes(unittest.TestCase):
    def test_registry_notes_carry_the_curator_caveats(self):
        r=registry()
        for token in ['Standard License','NOTICE.md','-latin','small.en','play']:self.assertIn(token,r['talking-head-recut']['notes'],token)
        for token in ['HYPERFRAMES_SKIP_SKILLS=1','HYPERFRAMES_NO_TELEMETRY=1','publish','feedback','agent_runtime']:self.assertIn(token,r['hyperframes-cli']['notes'],token)
        for token in ['hyperframes add','publish','cdn.jsdelivr.net']:self.assertIn(token,r['hyperframes-core']['notes'],token)
        for rid in ['hyperframes-core','hyperframes-cli','talking-head-recut']:self.assertIn('curated 2026-09-12',r[rid]['identity_evidence'])

if __name__=='__main__':unittest.main()
