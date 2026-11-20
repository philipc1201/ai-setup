"""3.2.1 (2026-09-12): three findings from the first real 3.2.0 dispatch (ignite-marketing, Windows + OneDrive).
(1) promote's demotion of old projections used bare shutil.rmtree, so a read-only file stopped it half-way on Windows and the
    next preflight failed on the half-deleted tree; it now uses rmtree_force and verifies that every demoted path is gone.
(2) the dispatch billing gate names the offending variables (never their values) and points at the harness case
    (Claude Code desktop injects ANTHROPIC_BASE_URL into its own shell; `env -u` is the documented way out).
(3) the 3600 s timeout cap was checked in process(), after prepare() had created the worktree and branch; dispatch and
    acceptance now check it at their entry, before any lock, worktree or log directory exists.
(4) doctor and init warn when the home or repository lives under OneDrive (cloud sync locked and silently removed projection files).
Scratch homes and fixture repositories only; no model calls."""
from __future__ import annotations
import os,stat,unittest,tempfile,copy
from pathlib import Path
from unittest import mock
from engine.core import *
from engine import install,workers,gates
from tests.test_control import make_repo,bundle,availability
from tests.test_fix_install import init_repo
from tests.test_fix_workers import Fixture,SCRUB,RID

def read_only(p):
    os.chmod(p,stat.S_IREAD);return p

class Demotion(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();install.bootstrap(self.root,True)
        self.repo=init_repo(self.root,'single-primary-dispatch','claude')
        self.b=bundle(self.repo);self.b['selections']=[{'id':RID,'phase':'implementation','surface':'ig','operation':'build'}]+[{'id':d,'phase':'implementation','surface':'ig','operation':'method'} for d in registry()[RID]['dependencies']]
        r,v=self.approve(self.b);install.promote(self.root,self.repo,self.b,r,v)
        self.skill=self.repo/'.claude/skills'/RID;self.mirror=self.repo/'.agents/skills'/RID;self.assertTrue(self.skill.is_dir())
    def tearDown(self):
        for p in [self.skill,self.mirror]:
            if p.exists():install.rmtree_force(p)
        self.t.cleanup()
    def approve(self,b):
        v=availability(self.root,b['agents']);r=gates.approve(b,self.repo,self.repo/'.ai/local/approvals','Philip',digest(b)[:12],'consent-fixture');return r,v
    def next_phase(self):
        b2=copy.deepcopy(self.b);b2['id']='next-phase';b2['selections']=[];r,v=self.approve(b2);return b2,r,v
    def test_read_only_files_do_not_stop_the_demotion(self):
        read_only(self.skill/'SKILL.md')
        if self.mirror.is_dir() and not self.mirror.is_symlink():read_only(self.mirror/'SKILL.md')
        b2,r,v=self.next_phase();out=install.promote(self.root,self.repo,b2,r,v)
        self.assertEqual((out['status'],out['records']),('PROMOTED',[]))
        self.assertFalse(self.skill.exists());self.assertFalse(self.mirror.exists() or self.mirror.is_symlink())
        self.assertEqual(read_json(self.repo/'.ai/local/PROMOTED.json')['active_ids'],[]);self.assertTrue(clean(self.repo))
    def test_demotion_verifies_removal_and_names_what_is_left(self):
        b2,r,v=self.next_phase()
        with mock.patch.object(install,'rmtree_force',lambda p:None): # a deletion that silently does nothing (sync lock, R attribute) must not pass as a demotion
            with self.assertRaises(GateError) as cm:install.promote(self.root,self.repo,b2,r,v)
        self.assertIn('still present',str(cm.exception));self.assertIn(str(self.skill),str(cm.exception))
        self.assertTrue(self.skill.is_dir());self.assertEqual(read_json(self.repo/'.ai/local/PROMOTED.json')['active_ids'],sorted([RID,*registry()[RID]['dependencies']])) # the old promotion record stands

class DispatchGates(Fixture):
    def test_billing_gate_names_the_variable_never_its_value(self):
        self.scaffold();b,r,v=self.global_bundle()
        with mock.patch.dict(os.environ,{**SCRUB,'ANTHROPIC_BASE_URL':'http://harness.invalid/secret-token'}):
            with self.assertRaises(GateError) as cm:workers.dispatch(self.repo,b,r,v,'one',home=self.home)
        msg=str(cm.exception);self.assertIn('ANTHROPIC_BASE_URL',msg);self.assertNotIn('secret-token',msg);self.assertIn('env -u',msg);self.assertIn('desktop',msg)
        with mock.patch.dict(os.environ,{**SCRUB,'OPENAI_API_KEY':'sk-fixture'}):
            with self.assertRaises(GateError) as cm:workers.dispatch(self.repo,b,r,v,'one',home=self.home)
        self.assertIn('OPENAI_API_KEY',str(cm.exception));self.assertNotIn('sk-fixture',str(cm.exception))
    def test_timeout_cap_is_checked_before_any_worktree_lock_or_log(self):
        self.scaffold();b,r,v=self.global_bundle();self.seed_global_skills(b,'codex')
        for t in [7200,0,-5,'900']:
            with mock.patch.dict(os.environ,SCRUB),mock.patch.object(workers.shutil,'which',lambda n:'fake-'+n), \
                 mock.patch.object(workers,'process',lambda *a,**k:self.fail('process must not run')), \
                 mock.patch.object(workers,'prepare',lambda *a,**k:self.fail('prepare must not run')):
                with self.assertRaisesRegex(GateError,'timeout'):workers.dispatch(self.repo,b,r,v,'one',execute=True,timeout=t,home=self.home)
            self.assert_no_worker(b);self.assertFalse((self.repo/'.ai/local/worker-runs').exists());self.assertFalse((self.repo/'.ai/local/DISPATCH.lock').exists())
        with mock.patch.dict(os.environ,SCRUB):self.assertEqual(workers.dispatch(self.repo,b,r,v,'one',timeout=3600,home=self.home)['status'],'PREVIEW_NO_MODEL_CALL') # the cap itself is allowed
    def test_acceptance_timeout_cap_is_checked_before_any_command(self):
        self.scaffold();b,r,v=self.global_bundle();self.promote(b,r,v)
        with mock.patch.object(workers,'process',lambda *a,**k:self.fail('no command may run')):
            with self.assertRaisesRegex(GateError,'timeout'):workers.acceptance(self.repo,b,r,v,None,execute=True,timeout=7200)
        self.assertFalse((self.repo/'.ai/local/acceptance').exists())

class OneDriveWarning(unittest.TestCase):
    def test_doctor_and_init_warn_under_onedrive(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve();home=root/'OneDrive'/'home';home.mkdir(parents=True)
            self.assertIn('OneDrive',install.doctor(home)['onedrive_warning'])
            self.assertNotIn('onedrive_warning',install.doctor(root/'plain'))
            repo=make_repo(root/'OneDrive');out=install.init_project(repo,root/'plain',"single-primary-dispatch",'claude')
            self.assertEqual(out['status'],'PROJECT_SCAFFOLD_CREATED');self.assertIn('OneDrive',out['onedrive_warning'])
            (root/'elsewhere').mkdir();repo2=make_repo(root/'elsewhere');self.assertNotIn('onedrive_warning',install.init_project(repo2,root/'plain',"single-primary-dispatch",'claude'))

if __name__=='__main__':unittest.main()
