from __future__ import annotations
import tempfile,unittest,json,sys,os
from pathlib import Path
from engine.core import *
from engine import catalogue,install,profiles,workers
from tests.test_control import make_repo,bundle,availability
from engine import gates

class Additional(unittest.TestCase):
    def test_registry_names_and_no_mythos(self):
        r=registry();self.assertEqual(len(r),107) # 3.2.0: +13 video records (see tests/test_fix_video_registry.py)
        self.assertEqual(r['vercel-react-best-practices']['upstream_name'],'vercel-react-best-practices')
        self.assertEqual(r['vercel-composition-patterns']['upstream_name'],'vercel-composition-patterns')
        self.assertNotIn('react-best-practices',r);self.assertFalse(plan()['mythos']['enabled'])
        self.assertTrue(all('mythos' not in m for m in plan()['models']))
    def test_json_duplicate_keys_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.json';p.write_text('{"approved":false,"approved":true}',encoding='utf-8')
            with self.assertRaises(GateError):read_json(p)
    def test_symlink_escape_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'root';root.mkdir();other=Path(d)/'out';other.write_text('secret',encoding='utf-8')
            try:(root/'x').symlink_to(other)
            except OSError:self.skipTest('symlinks unavailable')
            with self.assertRaises(GateError):contained(root,'x')
    def test_astro_does_not_get_react(self):
        with tempfile.TemporaryDirectory() as d:
            repo=make_repo(d);write_json(repo/'package.json',{'dependencies':{'astro':'x'},'scripts':{'build':'astro build'}})
            p=profiles.build_profile(repo,'website');self.assertNotIn('vercel-react-best-practices',p['recommended_skills'])
            self.assertEqual(p['discovered_commands'][0]['status'],'DISCOVERED_NOT_RUN')
    def test_react_gets_correct_skill(self):
        with tempfile.TemporaryDirectory() as d:
            repo=make_repo(d);write_json(repo/'package.json',{'dependencies':{'react':'x'}})
            p=profiles.build_profile(repo,'website');self.assertIn('vercel-react-best-practices',p['recommended_skills'])
    def test_actual_acceptance_command(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);repo=make_repo(root);b=bundle(repo);b['acceptance']=[{'id':'real','type':'command','argv':[sys.executable,'-c','assert 2+2==4;print("verified fixture")']}]
            v=availability(root,b['agents']);r=gates.approve(b,repo,root/'approvals','Philip',digest(b)[:12],'fixture')
            report=workers.acceptance(repo,b,r,v,execute=True);self.assertEqual(report['status'],'COMMANDS_PASSED')
            self.assertIn('verified fixture',report['results'][0]['stdout'])
    def test_acceptance_failure_not_pass(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);repo=make_repo(root);b=bundle(repo);b['acceptance']=[{'id':'real','type':'command','argv':[sys.executable,'-c','raise SystemExit(1)']}]
            v=availability(root,b['agents']);r=gates.approve(b,repo,root/'approvals','Philip',digest(b)[:12],'fixture')
            self.assertEqual(workers.acceptance(repo,b,r,v,execute=True)['status'],'BLOCKED')
    def test_cancel_process(self):
        with tempfile.TemporaryDirectory() as d:
            flag=Path(d)/'cancel';flag.touch();r=workers.process([sys.executable,'-c','import time;time.sleep(3)'],d,'',5,cancel_path=flag)
            self.assertEqual(r['status'],'CANCELLED')
    def test_staged_source_requires_real_review(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);repo=make_repo(root);folder=repo/'skills/test';folder.mkdir(parents=True)
            (folder/'SKILL.md').write_text('---\nname: mock-test\ndescription: fixture\n---\nFixture only',encoding='utf-8')
            (repo/'LICENSE').write_text('MIT License\nfixture',encoding='utf-8');(folder/'run.py').write_text('print("fixture")',encoding='utf-8')
            git(repo,'add','.');git(repo,'commit','-m','source')
            rec={'id':'mock-test','upstream_name':'mock-test','selected':True,'tier':'project-catalog','commit':head(repo),'path_hint':'skills/test','repo':'fixture'}
            row=catalogue.stage_from_checkout(root/'state',rec,repo)
            self.assertEqual(row['scripts_review'],'PENDING')
            with self.assertRaises(GateError):catalogue.review_scripts(root/'state','mock-test','Curator','not-a-real-file')
            proof=root/'review.json';write_json(proof,{'id':'mock-test','tree_hash':row['tree_hash'],'decision':'approve','reviewer':'Curator','dependencies_reviewed':True,'read_files':['SKILL.md','run.py']})
            catalogue.review_scripts(root/'state','mock-test','Curator',str(proof))
            self.assertEqual(read_json(root/'state/catalog-state.json')['mock-test']['scripts_review'],'REVIEWED')
    def test_global_writer_roles_not_implicitly_writable(self):
        import yaml,tomllib
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);install.bootstrap(root,True)
            text=(root/'.claude/agents/pw-isolated-code-worker.md').read_text(encoding='utf-8');cc=yaml.safe_load(text.split('---')[1]);self.assertNotIn('Write',cc['tools'])
            cu=yaml.safe_load((root/'.cursor/agents/pw-isolated-code-worker.md').read_text(encoding='utf-8').split('---')[1]);self.assertTrue(cu['readonly'])
            co=tomllib.loads((root/'.codex/agents/pw-isolated-code-worker.toml').read_text(encoding='utf-8'));self.assertEqual(co['sandbox_mode'],'read-only')

if __name__=='__main__':unittest.main()
