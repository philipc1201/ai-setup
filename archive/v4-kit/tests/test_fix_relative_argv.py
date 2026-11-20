"""3.2.2 (2026-09-12): second batch from the ignite-marketing phase-1 run on Windows.
(1) A RELATIVE argv[0] with a path separator (e.g. `.venv/Scripts/python.exe`) bound as an acceptance command failed with a bare
    `[WinError 2]`: Windows CreateProcess resolves a relative executable against the PARENT process cwd (not subprocess's cwd=) and
    rejects forward slashes in it. core.run() and workers.process() now resolve such an argv[0] against cwd before the call and name
    argv[0] and cwd when it does not exist; bare names (git, python) still go through PATH.
(2) `approved HEAD has drifted` now says what to do (re-bind base_sha / fork_point_sha to HEAD and re-approve).
(3) The video-render-profile record recommends an absolute interpreter path.
Fixture repositories and the test interpreter only; no model calls."""
from __future__ import annotations
import os,sys,unittest,tempfile
from pathlib import Path
from engine.core import *
from engine import workers,gates
from tests.test_control import make_repo,bundle,availability

def relative_interpreter(cwd):
    # The real test interpreter, as a relative forward-slash path from cwd: what a project binds when it writes `.venv/Scripts/python.exe`.
    rel=os.path.relpath(sys.executable,cwd).replace('\\','/');assert not Path(rel).is_absolute() and '/' in rel;return rel

class RelativeExecutable(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.cwd=Path(self.t.name).resolve()/'repo';self.cwd.mkdir()
    def tearDown(self):self.t.cleanup()
    def test_core_run_resolves_a_relative_argv0_against_cwd_not_the_parent_cwd(self):
        self.assertNotEqual(Path.cwd().resolve(),self.cwd) # the parent process sits elsewhere, as workflow.py does
        p=run([relative_interpreter(self.cwd),'-c','import os;print(os.getcwd())'],cwd=self.cwd)
        self.assertEqual(Path(p.stdout.strip()).resolve(),self.cwd)
    def test_core_run_names_a_missing_relative_executable_and_the_cwd(self):
        with self.assertRaises(GateError) as cm:run(['.venv/Scripts/python.exe','-c','1'],cwd=self.cwd)
        self.assertIn('.venv/Scripts/python.exe',str(cm.exception));self.assertIn(str(self.cwd),str(cm.exception))
    def test_workers_process_resolves_a_relative_argv0_against_cwd(self):
        r=workers.process([relative_interpreter(self.cwd),'-c','import os;print(os.getcwd())'],self.cwd,'',30)
        self.assertEqual((r['status'],Path(r['stdout'].strip()).resolve()),('EXIT_ZERO',self.cwd))
        with self.assertRaises(GateError) as cm:workers.process(['.venv/Scripts/python.exe','-c','1'],self.cwd,'',30)
        self.assertIn('.venv/Scripts/python.exe',str(cm.exception));self.assertIn(str(self.cwd),str(cm.exception))
    def test_bare_names_and_absolute_paths_are_left_alone(self):
        self.assertEqual(run(['git','--version'],cwd=self.cwd).returncode,0) # PATH lookup unchanged
        self.assertEqual(run([sys.executable,'-c','print(2)'],cwd=self.cwd).stdout.strip(),'2')
        self.assertEqual(resolve_argv0(['git','status'],self.cwd),['git','status'])
    def test_acceptance_command_bound_with_a_relative_interpreter_runs(self):
        (self.cwd.parent/'acc').mkdir();repo=make_repo(self.cwd.parent/'acc');b=bundle(repo)
        b['acceptance']=[{'id':'rel','type':'command','argv':[relative_interpreter(repo),'-c','print("relative interpreter ok")']}]
        v=availability(self.cwd.parent,b['agents']);r=gates.approve(b,repo,self.cwd.parent/'approvals','Philip',digest(b)[:12],'fixture')
        report=workers.acceptance(repo,b,r,v,execute=True);self.assertEqual(report['status'],'COMMANDS_PASSED');self.assertIn('relative interpreter ok',report['results'][0]['stdout'])

class DriftHint(unittest.TestCase):
    def test_head_drift_message_says_how_to_recover(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve();repo=make_repo(root);b=bundle(repo);v=availability(root,b['agents'])
            r=gates.approve(b,repo,root/'approvals','Philip',digest(b)[:12],'fixture')
            (repo/'src/b.py').write_text('value = 2\n',encoding='utf-8');git(repo,'add','.');git(repo,'commit','-m','merged worker branch')
            with self.assertRaises(GateError) as cm:gates.authorize(b,r,v,repo)
            msg=str(cm.exception);self.assertIn('approved HEAD has drifted',msg);self.assertIn('re-bind base_sha',msg);self.assertIn('re-approve',msg);self.assertIn(head(repo)[:12],msg);self.assertIn(b['base_sha'][:12],msg)

class ProfileNotes(unittest.TestCase):
    def test_video_render_profile_recommends_an_absolute_interpreter(self):
        notes=registry()['video-render-profile']['notes'];self.assertIn('absolute',notes);self.assertIn('-m reelscut all --plan reels/<slug>/edit-plan.json',notes)
        self.assertIn('parent',notes) # says why: Windows resolves a relative executable against the parent process cwd

if __name__=='__main__':unittest.main()
