"""3.1.9 (Codex re-review of 3.1.8, B2): the runner prompt names every active GLOBAL skill by a path the worker can open.
Only project tiers are projected into the worktree (workers.project_skills), so before this a bundle whose active selection
was a global method/control skill dispatched a prompt carrying the skill id and operation but no path at all, which the shared
contract's dispatch rule (templates/GLOBAL-AGENTS.md, Behaviour) forbids. Scratch homes; no model calls."""
import os, unittest
from pathlib import Path
from unittest import mock
from engine.core import *
from engine.core import GateError
import shutil
from engine import workers
from tests.test_fix_workers import Fixture, SCRUB, RID


class MethodInputs(Fixture):
    def test_preview_names_each_active_global_skill_by_openable_path(self):
        self.scaffold(); b, r, v = self.global_bundle()  # capability-router: tier global-control, operation method, codex worker
        with mock.patch.dict(os.environ, SCRUB): p = workers.dispatch(self.repo, b, r, v, 'one', home=self.home)
        self.assertEqual(p['status'], 'PREVIEW_NO_MODEL_CALL'); self.assertEqual(p['projected_inputs'], [])  # global skills are still never projected
        self.assertEqual(p['method_inputs'], [{'id': 'capability-router', 'operation': 'method',
                                               'path': str(self.home / '.agents/skills/capability-router/SKILL.md'), 'installed': False}])
        self.assert_no_worker(b)

    def test_path_follows_the_worker_platform_discovery_root(self):
        self.scaffold(); b, r, v = self.global_bundle(platform='claude'); a = b['agents'][1]
        self.assertEqual([m['path'] for m in workers.method_inputs(b, a, self.home)], [str(self.home / '.claude/skills/capability-router/SKILL.md')])
        d = self.home / '.claude/skills/capability-router'; d.mkdir(parents=True); (d / 'SKILL.md').write_bytes(b'# x\n')
        self.assertTrue(workers.method_inputs(b, a, self.home)[0]['installed'])  # reported, never required: no new refusal, the parent sees the gap

    def test_project_selections_are_not_listed_as_method_inputs(self):
        self.scaffold(); b, r, v = self.project_bundle(); a = b['agents'][1]
        ids = [m['id'] for m in workers.method_inputs(b, a, self.home)]
        self.assertNotIn(RID, ids)  # the project skill travels as a projected input, with its worktree-relative path
        self.assertEqual(ids, [d for d in registry()[RID]['dependencies'] if registry()[d]['tier'] in workers.GLOBAL_TIERS])

    def test_prompt_carries_the_path_and_keeps_projected_paths_relative(self):
        self.scaffold(); b, r, v = self.global_bundle(); a = b['agents'][1]
        projected = [{'id': RID, 'tree_hash': '0' * 64, 'paths': [d + '/' + RID for d in workers.PROJECTION_DIRS]}]
        prompt = workers.worker_prompt(b, a, projected, workers.method_inputs(b, a, self.home))
        self.assertTrue(prompt.startswith('Follow the approved contract only.'))
        self.assertIn(str(self.home / '.agents/skills/capability-router/SKILL.md').replace('\\', '\\\\'), prompt)  # json-escaped Windows path
        self.assertIn('"method_inputs"', prompt); self.assertIn('.claude/skills/' + RID, prompt)
        self.assertNotIn(str(Path(a['worktree']) / '.claude/skills'), prompt)  # audit paths unchanged: still worktree-relative


    def test_execute_refuses_a_missing_active_global_skill_before_any_worktree(self):
        """3.1.11 (Codex review of 3.1.9, CONCERN 2): 'open each at its path' cannot be honoured if the file is absent, so --execute refuses
        before prepare() touches anything; preview keeps reporting instead of refusing."""
        self.scaffold(); b, r, v = self.global_bundle()  # scratch home: capability-router is NOT installed there
        with mock.patch.dict(os.environ, SCRUB), mock.patch.object(workers.shutil, 'which', lambda n: 'fake-' + n), \
             mock.patch.object(workers, 'process', lambda *a, **k: self.fail('process must not run')), \
             mock.patch.object(workers, 'prepare', lambda *a, **k: self.fail('prepare must not run')):
            with self.assertRaisesRegex(GateError, 'not installed') as cm:
                workers.dispatch(self.repo, b, r, v, 'one', execute=True, timeout=5, home=self.home)
        self.assertIn(str(self.home / '.agents/skills/capability-router/SKILL.md'), str(cm.exception))  # 3.1.12: the message names the full path
        self.assertIn('codex worker', str(cm.exception))
        self.assert_no_worker(b)  # no worktree, no branch, no projection record ...
        self.assertFalse((self.repo / '.ai/local/worker-runs').exists()); self.assertFalse((self.repo / '.ai/local/DISPATCH.lock').exists())  # ... and no run log dir or lock either
        d = self.home / '.agents/skills/capability-router'; d.mkdir(parents=True); (d / 'SKILL.md').write_bytes(b'# x\n')
        with mock.patch.dict(os.environ, SCRUB): p = workers.dispatch(self.repo, b, r, v, 'one', home=self.home)
        self.assertTrue(p['method_inputs'][0]['installed'])  # and a relative home is resolved, so the path is absolute either way
        self.assertTrue(Path(workers.method_inputs(b, b['agents'][1], Path(os.path.relpath(self.home)))[0]['path']).is_absolute())


if __name__ == '__main__':
    unittest.main()
