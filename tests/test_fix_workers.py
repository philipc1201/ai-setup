"""3.0.1 worker-runner regressions: O3 (headless writer argv), F03 (honest dispatch preview), F05 (promoted skills projected
into worktrees, hash-verified), F06 (git-ignored paths under protected patterns). Scratch homes only; no model calls."""
from __future__ import annotations
import unittest,tempfile,json,os,sys,copy,subprocess
from pathlib import Path
from unittest import mock
from engine.core import *
from engine import gates,install,workers
from tests.test_control import make_repo,bundle,worker,availability

RID='social-visual-production' # packaged project-custom skill: promotable offline, no fetch
SCRUB={k:'' for k in workers.BILLING_KEYS+['CODEX_HOME']}
def approve(root,repo,b,tag='approvals'):return gates.approve(b,repo,Path(root)/tag,'Philip',digest(b)[:12],'consent-fixture')
def covered(path,entries):return any(path==e.rstrip('/') or (e.endswith('/') and path.startswith(e)) for e in entries)

class Fixture(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name);self.home=self.root/'home';self.home.mkdir()
    def tearDown(self):self.t.cleanup()
    def scaffold(self,ignore='gitignore',extra=b''):
        # init_project writes the kit's exact ignore lines; 'exclude' moves the skills lines to .git/info/exclude, 'none' drops them.
        self.repo=make_repo(self.root);install.init_project(self.repo,self.home,'single-primary-dispatch','codex');p=self.repo/'.gitignore'
        if ignore!='gitignore':
            p.write_bytes(b'\n'.join(l for l in p.read_bytes().split(b'\n') if b'skills/' not in l))
            if ignore=='exclude':(self.repo/'.git/info').mkdir(exist_ok=True);(self.repo/'.git/info/exclude').write_bytes(b'.agents/skills/\n.claude/skills/\n')
        if extra:p.write_bytes(p.read_bytes()+extra)
        git(self.repo,'add','.');git(self.repo,'commit','-m','governance');return self.repo
    def contract(self,selections,ids=('one',),acceptance=None,platform='codex'):
        b=bundle(self.repo);b['selections']=selections
        if acceptance:b['acceptance']=acceptance
        for n in ids:
            w=worker(self.root,self.repo,n,'src/**' if n=='one' else 'tests/**')
            if platform=='claude':w.update(platform='claude',model='claude-sonnet-5')
            b['agents'].append(w)
        v=availability(self.root,b['agents']);r=approve(self.root,self.repo,b);return b,r,v
    def project_bundle(self,ids=('one',),extra=(),**kw):
        sel=[{'id':RID,'phase':'implementation','surface':'ig','operation':'build'}]+[{'id':d,'phase':'implementation','surface':'ig','operation':'method'} for d in registry()[RID]['dependencies']]
        return self.contract(sel+list(extra),ids,**kw)
    def global_bundle(self,ids=('one',),**kw):return self.contract([{'id':'capability-router','phase':'implementation','surface':'project','operation':'method'}],ids,**kw)
    def promote(self,b,r,v):
        if not (self.home/'.ai-dev-workflow/catalog-state.json').exists():install.bootstrap(self.home,True)
        install.promote(self.home,self.repo,b,r,v);return read_json(self.repo/'.ai/local/PROMOTED.json') # the return shape is not relied on
    def seed_global_skills(self,b,platform):
        # 3.1.12: a placeholder SKILL.md for every active global-tier selection under the discovery root the worker platform reads, so the
        # execute gate is satisfied by the scratch home and the suite no longer depends on what the developer's own home has installed.
        for m in workers.method_inputs(b,{'platform':platform},self.home):
            p=Path(m['path']);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b'# placeholder for the execute gate\n')
    def assert_no_worker(self,b,n='one'):
        a=next(x for x in b['agents'] if x['id']==n);self.assertFalse(Path(a['worktree']).exists())
        self.assertNotEqual(git(self.repo,'show-ref','--verify','refs/heads/'+a['branch'],check=False).returncode,0)
        self.assertEqual(sum(1 for l in git(self.repo,'worktree','list','--porcelain').stdout.splitlines() if l.startswith('worktree ')),1)
        self.assertFalse((self.repo/'.ai/local/worker-runs'/(n+'.projection.json')).exists())
    def inspect(self,w,projected=()):return workers.inspect(w['worktree'],w['fork_point_sha'],w['allowed_paths'],w['protected_paths'],projected)

class NativeArgv(unittest.TestCase): # O3
    def agent(self,platform,model,perm):return {'platform':platform,'model':model,'effort':'medium','worktree':str(Path.cwd()/'scratch'),'permission':perm}
    def test_claude_writer_accept_edits_headless(self):
        argv=workers.native_argv(self.agent('claude','claude-sonnet-5','isolated-writer'),'claude')
        self.assertEqual(argv[argv.index('--permission-mode')+1],'acceptEdits') # -p cannot answer prompts; ask-each-time silently denies Edit/Write
        self.assertEqual(set(argv[argv.index('--tools')+1].split(',')),{'Read','Glob','Grep','Edit','Write'})
        for bad in ['bypassPermissions','--dangerously-skip-permissions','--allow-dangerously-skip-permissions','--allowedTools','default','manual']:self.assertNotIn(bad,argv)
        self.assertNotIn('Bash',','.join(argv));self.assertEqual(argv[:2],['claude','-p']);self.assertIn('json',argv)
    def test_claude_reader_plan_without_write_tools(self):
        argv=workers.native_argv(self.agent('claude','claude-sonnet-5','read-only'),'claude')
        self.assertEqual(argv[argv.index('--permission-mode')+1],'plan');self.assertEqual(set(argv[argv.index('--tools')+1].split(',')),{'Read','Glob','Grep'})
        self.assertNotIn('--allowedTools',argv);self.assertNotIn('acceptEdits',argv)
    def test_codex_branch_unchanged(self):
        w=self.agent('codex','gpt-5.6-terra','isolated-writer');r=dict(w,permission='read-only')
        self.assertEqual(workers.native_argv(w,'codex'),['codex','-a','never','exec','--sandbox','workspace-write','-C',w['worktree'],'-m','gpt-5.6-terra','-c','model_reasoning_effort="medium"','-c','sandbox_workspace_write.network_access=false','--json','-'])
        self.assertEqual(workers.native_argv(r,'codex')[5],'read-only')
    def test_cursor_has_no_adapter(self):
        with self.assertRaises(GateError):workers.native_argv(self.agent('cursor','claude-sonnet-5','isolated-writer'),'agent')

class PermissionDenials(unittest.TestCase): # O3 follow-up: best-effort parse of the native JSON result
    def test_shapes(self):
        deny=[{'tool_name':'Write','tool_input':{'file_path':'x'}}]
        self.assertEqual(workers.permission_denials(json.dumps({'type':'result','permission_denials':[]})),[])
        self.assertEqual(workers.permission_denials(json.dumps({'type':'result','permission_denials':deny})),deny)
        self.assertEqual(workers.permission_denials('{"type":"system"}\n'+json.dumps({'type':'result','permission_denials':deny})+'\n'),deny) # one object per line
        self.assertEqual(workers.permission_denials(json.dumps([{'type':'assistant'},{'type':'result','permission_denials':[]}])),[])
        for raw in ['','not json','{"type":"result"}','{"permission_denials":"x"}']:self.assertEqual(workers.permission_denials(raw),'NOT_PARSED')

class DispatchPreview(Fixture): # F03 honesty + F05 preview refusal
    def test_dirty_primary_refused_in_preview(self):
        self.scaffold();b,r,v=self.global_bundle();(self.repo/'untracked.txt').write_bytes(b'x')
        with mock.patch.dict(os.environ,SCRUB),self.assertRaisesRegex(GateError,'primary checkout must be clean before dispatch'):workers.dispatch(self.repo,b,r,v,'one')
        self.assert_no_worker(b)
    def test_modified_tracked_file_same_message_for_preview_and_prepare(self):
        self.scaffold();b,r,v=self.global_bundle();write_json(self.repo/'.ai/CURRENT-STATE.json',{'next':'edited mid-flight','facts':[],'decisions':[],'completed':[]})
        for call in [lambda:workers.dispatch(self.repo,b,r,v,'one'),lambda:workers.prepare(self.repo,b,r,v,'one')]:
            with mock.patch.dict(os.environ,SCRUB),self.assertRaisesRegex(GateError,'primary checkout must be clean before dispatch'):call()
        self.assert_no_worker(b)
    def test_clean_primary_global_only_preview(self):
        self.scaffold();b,r,v=self.global_bundle();a=b['agents'][1]
        with mock.patch.dict(os.environ,SCRUB):p=workers.dispatch(self.repo,b,r,v,'one')
        self.assertEqual((p['status'],p['requires_run_flag'],p['projected_inputs'],p['argv']),('PREVIEW_NO_MODEL_CALL',True,[],workers.native_argv(a,'codex')))
        self.assert_no_worker(b);self.assertFalse((self.repo/'.ai/local/worker-runs').exists());self.assertTrue(clean(self.repo))
    def test_project_selection_without_promotion_refused_in_preview(self):
        self.scaffold();b,r,v=self.project_bundle()
        with mock.patch.dict(os.environ,SCRUB),self.assertRaisesRegex(GateError,'promote the approved bundle before dispatch'):workers.dispatch(self.repo,b,r,v,'one')
        self.assert_no_worker(b);self.assertFalse((self.repo/'.ai/local/PROMOTED.json').exists())
    def test_preview_after_promotion_lists_verified_inputs_without_writing(self):
        self.scaffold();b,r,v=self.project_bundle();promoted=self.promote(b,r,v)
        with mock.patch.dict(os.environ,SCRUB):p=workers.dispatch(self.repo,b,r,v,'one')
        self.assertEqual(p['status'],'PREVIEW_NO_MODEL_CALL');self.assertEqual(p['projected_inputs'],[{'id':RID,'tree_hash':promoted['records'][0]['installed_hash']}])
        self.assert_no_worker(b);self.assertEqual(digest(b),r['bundle_digest'])

class Projection(Fixture): # F05
    def test_sibling_workers_receive_promoted_skills(self):
        self.scaffold();b,r,v=self.project_bundle(('one','two'));expected={x['id']:x['installed_hash'] for x in self.promote(b,r,v)['records']}[RID]
        for wid in ['one','two']:
            w=workers.prepare(self.repo,b,r,v,wid);wt=Path(w['worktree']);self.assertEqual(head(wt),b['base_sha'])
            for d in workers.PROJECTION_DIRS:self.assertFalse((wt/d/RID).is_symlink());self.assertEqual(tree_hash(wt/d/RID),expected)
            self.assertEqual(w['projected_inputs'],[{'id':RID,'tree_hash':expected,'paths':[d+'/'+RID for d in workers.PROJECTION_DIRS]}])
            self.assertTrue(clean(wt));self.assertEqual(self.inspect(w,w['projected_inputs'][0]['paths'])['status'],'DIFF_SCOPE_PASS')
            rec=read_json(self.repo/'.ai/local/worker-runs'/(wid+'.projection.json'))
            self.assertEqual((rec['schema'],rec['worker_id'],rec['bundle_digest'],rec['worktree'],rec['records']),(1,wid,digest(b),str(wt),w['projected_inputs']));self.assertIn('created_at',rec)
            self.assertEqual(workers.projection_check(self.repo,wid,wt),{'status':'PROJECTION_INTACT','violations':[]})
        self.assertEqual(digest(b),r['bundle_digest']);self.assertTrue(clean(self.repo));self.assertTrue(all('projected_inputs' not in a for a in b['agents']))
    def test_parent_copy_tampered_after_promote_refused_before_worktree(self):
        self.scaffold();b,r,v=self.project_bundle();self.promote(b,r,v);p=self.repo/'.claude/skills'/RID/'SKILL.md';original=p.read_bytes()
        p.write_bytes(b'parent drift after promote');self.assertTrue(clean(self.repo)) # git-ignored drift: only the hash check can see it
        with self.assertRaisesRegex(GateError,RID):workers.prepare(self.repo,b,r,v,'one')
        self.assert_no_worker(b)
        p.write_bytes(original);self.assertEqual([x['id'] for x in workers.prepare(self.repo,b,r,v,'one')['projected_inputs']],[RID])
    def test_new_bundle_without_repromote_refused(self):
        self.scaffold();b,r,v=self.project_bundle();self.promote(b,r,v)
        b2=copy.deepcopy(b);b2['id']='next-bundle';r2=approve(self.root,self.repo,b2,'approvals2')
        with self.assertRaisesRegex(GateError,'promote the approved bundle before dispatch'):workers.prepare(self.repo,b2,r2,v,'one')
        self.assert_no_worker(b2)
        install.promote(self.home,self.repo,b2,r2,v);self.assertEqual([x['id'] for x in workers.prepare(self.repo,b2,r2,v,'one')['projected_inputs']],[RID])
    def test_promoted_record_shape_tolerance_and_mismatch(self):
        self.scaffold();b,r,v=self.project_bundle();promoted=self.promote(b,r,v);p=self.repo/'.ai/local/PROMOTED.json'
        write_json(p,{'bundle_digest':promoted['bundle_digest'],'records':promoted['records'],'reload_required':True}) # legacy 3.0.0 shape
        self.assertEqual([x['id'] for x in workers.projection_preflight(self.repo,b)],[RID])
        write_json(p,dict(promoted,records=[]))
        with self.assertRaisesRegex(GateError,'promote the approved bundle before dispatch'):workers.prepare(self.repo,b,r,v,'one')
        self.assert_no_worker(b)
    def test_global_only_selections_need_no_promotion(self):
        self.scaffold();b,r,v=self.global_bundle();w=workers.prepare(self.repo,b,r,v,'one');wt=Path(w['worktree'])
        self.assertEqual(w['projected_inputs'],[]);self.assertTrue(clean(wt));self.assertFalse((self.repo/'.ai/local/PROMOTED.json').exists())
        self.assertFalse((self.repo/'.ai/local/worker-runs/one.projection.json').exists());self.assertEqual(workers.projection_check(self.repo,'one',wt)['status'],'NO_PROJECTION')
        for d in workers.PROJECTION_DIRS:self.assertFalse((wt/d).exists())
        self.assertEqual(self.inspect(w)['status'],'DIFF_SCOPE_PASS')
    def test_info_exclude_only_ignore_rules(self):
        self.scaffold('exclude');b,r,v=self.project_bundle();expected=self.promote(b,r,v)['records'][0]['installed_hash'];self.assertTrue(clean(self.repo))
        w=workers.prepare(self.repo,b,r,v,'one');wt=Path(w['worktree']);self.assertTrue(clean(wt))
        for d in workers.PROJECTION_DIRS:self.assertEqual(tree_hash(wt/d/RID),expected)
        self.assertEqual(workers.projection_check(self.repo,'one',wt)['status'],'PROJECTION_INTACT')
    def test_ignore_rules_absent_refused_before_worktree(self):
        self.scaffold('none');b,r,v=self.project_bundle();self.promote(b,r,v);self.assertFalse(clean(self.repo))
        with self.assertRaisesRegex(GateError,'primary checkout must be clean before dispatch'):workers.prepare(self.repo,b,r,v,'one')
        self.assert_no_worker(b)
    def test_projection_check_detects_tamper_variants(self):
        self.scaffold();b,r,v=self.project_bundle();self.promote(b,r,v);w=workers.prepare(self.repo,b,r,v,'one');wt=Path(w['worktree'])
        (wt/'.claude/skills'/RID/'SKILL.md').write_bytes(b'worker tamper')
        c=workers.projection_check(self.repo,'one',wt);self.assertEqual((c['status'],[x['path'] for x in c['violations']]),('PROJECTION_TAMPERED',['.claude/skills/'+RID]))
        (wt/'.agents/skills'/RID/'extra.md').write_bytes(b'added');import shutil;shutil.rmtree(wt/'.claude/skills'/RID)
        self.assertEqual(sorted(x['path'] for x in workers.projection_check(self.repo,'one',wt)['violations']),sorted(d+'/'+RID for d in workers.PROJECTION_DIRS))
    def test_projected_inputs_exempt_from_ignored_protected_only_when_declared(self): # F05 x F06
        self.scaffold();b,r,v=self.project_bundle();self.promote(b,r,v);w=workers.prepare(self.repo,b,r,v,'one');wt=Path(w['worktree']);paths=w['projected_inputs'][0]['paths']
        rep=self.inspect(w,paths);self.assertEqual((rep['status'],rep['ignored_protected'],rep['violations']),('DIFF_SCOPE_PASS',[],[]))
        rep=self.inspect(w);self.assertEqual(rep['status'],'SCOPE_VIOLATION');self.assertTrue(all(covered(p,rep['ignored_protected']) for p in paths)) # undeclared: fail closed
        (wt/'.claude/skills/other/SKILL.md').parent.mkdir();(wt/'.claude/skills/other/SKILL.md').write_bytes(b'unapproved')
        rep=self.inspect(w,paths);self.assertEqual((rep['status'],rep['ignored_protected']),('SCOPE_VIOLATION',['.claude/skills/other/']))
        (wt/'.claude/skills'/RID/'SKILL.md').write_bytes(b'modified projected file')
        self.assertEqual(self.inspect(w,paths)['ignored_protected'],['.claude/skills/other/']) # diff audit cannot see it; the hash check can
        self.assertEqual(workers.projection_check(self.repo,'one',wt)['status'],'PROJECTION_TAMPERED')

class AcceptanceProjection(Fixture): # F05 acceptance --worker
    OK=[{'id':'ok','type':'command','argv':[sys.executable,'-c','print("fixture ok")']}]
    def test_intact_tampered_then_unrecorded(self):
        self.scaffold();b,r,v=self.project_bundle(acceptance=self.OK);self.promote(b,r,v);w=workers.prepare(self.repo,b,r,v,'one');wt=Path(w['worktree'])
        (wt/'src/a.py').write_bytes(b'value = 2\n');rep=workers.acceptance(self.repo,b,r,v,'one',execute=True,timeout=60)
        self.assertEqual((rep['status'],rep['projection']['status'],rep['scope']['status'],rep['scope']['ignored_protected']),('COMMANDS_PASSED','PROJECTION_INTACT','DIFF_SCOPE_PASS',[]))
        (wt/'.agents/skills'/RID/'SKILL.md').write_bytes(b'worker tamper');rep=workers.acceptance(self.repo,b,r,v,'one',execute=True,timeout=60)
        self.assertEqual((rep['status'],rep['projection']['status'],rep['scope']['status']),('BLOCKED','PROJECTION_TAMPERED','DIFF_SCOPE_PASS'))
        # Without the parent's record the projected directories are unapproved ignored content under .claude/.agents: scope, not projection, blocks.
        (self.repo/'.ai/local/worker-runs/one.projection.json').unlink();rep=workers.acceptance(self.repo,b,r,v,'one',execute=True,timeout=60)
        self.assertEqual((rep['status'],rep['projection']['status'],rep['scope']['status']),('BLOCKED','NO_PROJECTION','SCOPE_VIOLATION'))
    def test_no_projection_is_not_blocked(self):
        self.scaffold();b,r,v=self.global_bundle(acceptance=self.OK);workers.prepare(self.repo,b,r,v,'one')
        rep=workers.acceptance(self.repo,b,r,v,'one',execute=True,timeout=60);self.assertEqual((rep['status'],rep['projection']['status']),('COMMANDS_PASSED','NO_PROJECTION'))
        self.assertIsNone(workers.acceptance(self.repo,b,r,v,execute=True,timeout=60)['projection']) # primary acceptance has no worker projection
        self.assertEqual(workers.acceptance(self.repo,b,r,v,'one')['status'],'PREVIEW')

class DispatchExecute(Fixture): # F05 prompt/report, O3 denials, F06 in the run report; the native CLI is replaced by a fake process
    def run_dispatch(self,b,r,v,wid='one',stdout='',touch=None):
        seen={}
        def fake(argv,cwd,prompt,timeout,env=None,cancel_path=None):
            seen.update(argv=argv,cwd=str(cwd),prompt=prompt,cancel=str(cancel_path))
            if touch:touch(Path(cwd))
            return {'status':'EXIT_ZERO','exit_code':0,'stdout':stdout,'stderr':'','duration_seconds':0.0}
        with mock.patch.dict(os.environ,SCRUB),mock.patch.object(workers,'process',fake),mock.patch.object(workers.shutil,'which',lambda n:'fake-'+n):
            a=next(x for x in b['agents'] if x['id']==wid);self.seed_global_skills(b,a['platform'])
            return workers.dispatch(self.repo,b,r,v,wid,execute=True,timeout=5,home=self.home),seen
    def test_prompt_and_report(self):
        self.scaffold();review={'id':'capability-router','phase':'review','surface':'project','operation':'method'}
        b,r,v=self.project_bundle(extra=[review],platform='claude');a=b['agents'][1];self.promote(b,r,v)
        rep,seen=self.run_dispatch(b,r,v,stdout=json.dumps({'type':'result','permission_denials':[]}),touch=lambda wt:(wt/'src/a.py').write_bytes(b'value = 3\n'))
        head_line,body=seen['prompt'].split('\n',1);body=json.loads(body);self.assertIn('approved read-only method inputs',head_line)
        self.assertEqual((body['phase'],body['bundle_digest'],body['goal'],body['acceptance']),('implementation',r['bundle_digest'],b['goal'],b['acceptance']))
        self.assertEqual(body['active_selections'],[s for s in b['selections'] if s['phase']=='implementation']);self.assertNotIn(review,body['active_selections'])
        self.assertEqual(body['worker'],a);self.assertEqual([(x['id'],x['paths']) for x in body['projected_inputs']],[(RID,[d+'/'+RID for d in workers.PROJECTION_DIRS])])
        self.assertEqual(seen['argv'],workers.native_argv(a,'fake-claude'));self.assertIn('acceptEdits',seen['argv']);self.assertEqual(seen['cwd'],a['worktree'])
        self.assertEqual((rep['status'],rep['projection']['status'],rep['scope']['status'],rep['scope']['files'],rep['permission_denials'],rep['primary_unchanged']),('AWAITING_PARENT_REVIEW','PROJECTION_INTACT','DIFF_SCOPE_PASS',['src/a.py'],[],True))
        self.assertEqual(read_json(self.repo/'.ai/local/worker-runs/one.json')['status'],'AWAITING_PARENT_REVIEW');self.assertTrue(clean(self.repo));self.assertEqual(digest(b),r['bundle_digest'])
    def test_permission_denials_block_and_not_parsed_does_not(self):
        self.scaffold();b,r,v=self.global_bundle(('one','two'));deny=[{'tool_name':'Write','tool_input':{'file_path':'outside'}}]
        rep,_=self.run_dispatch(b,r,v,'one',stdout=json.dumps({'type':'result','permission_denials':deny}))
        self.assertEqual((rep['status'],rep['permission_denials'],rep['run_status']),('BLOCKED',deny,'EXIT_ZERO'))
        rep,_=self.run_dispatch(b,r,v,'two',stdout='{"event":"codex jsonl without denial field"}\n');self.assertEqual((rep['status'],rep['permission_denials']),('AWAITING_PARENT_REVIEW','NOT_PARSED'))
    def test_projected_input_tamper_blocks(self):
        self.scaffold();b,r,v=self.project_bundle();self.promote(b,r,v)
        rep,_=self.run_dispatch(b,r,v,touch=lambda wt:(wt/'.agents/skills'/RID/'SKILL.md').write_bytes(b'worker tamper'))
        self.assertEqual((rep['status'],rep['projection']['status'],rep['scope']['status'],rep['scope']['ignored_protected']),('BLOCKED','PROJECTION_TAMPERED','DIFF_SCOPE_PASS',[]))
    def test_ignored_protected_write_blocks(self):
        self.scaffold();b,r,v=self.project_bundle();self.promote(b,r,v)
        def touch(wt):(wt/'.claude/skills/evil').mkdir();(wt/'.claude/skills/evil/SKILL.md').write_bytes(b'x');(wt/'.ai/local').mkdir(parents=True);(wt/'.ai/local/note').write_bytes(b'x')
        rep,_=self.run_dispatch(b,r,v,touch=touch);self.assertEqual((rep['status'],rep['scope']['status'],rep['projection']['status']),('BLOCKED','SCOPE_VIOLATION','PROJECTION_INTACT'))
        self.assertTrue(covered('.claude/skills/evil/SKILL.md',rep['scope']['ignored_protected']) and covered('.ai/local/note',rep['scope']['ignored_protected']))
        self.assertFalse(any(RID in e for e in rep['scope']['ignored_protected']))

class IgnoredProtected(Fixture): # F06
    OK=[{'id':'ok','type':'command','argv':[sys.executable,'-c','print("fixture ok")']}]
    def prepared(self,extra=b''):
        self.scaffold(extra=extra);self.b,self.r,self.v=self.contract([],acceptance=self.OK);self.w=workers.prepare(self.repo,self.b,self.r,self.v,'one');self.wt=Path(self.w['worktree']);return self.w
    def write(self,rel,data=b'x'):p=self.wt/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
    def test_kit_default_ignored_paths_are_violations(self):
        w=self.prepared();paths=['.ai/local/x','.claude/skills/x/SKILL.md','.agents/skills/x/SKILL.md','.codex/config.toml']
        for f in paths:self.write(f)
        self.assertEqual(git(self.wt,'status','--porcelain').stdout,'') # invisible to the diff audit and to git status
        rep=self.inspect(w);self.assertEqual((rep['status'],rep['files']),('SCOPE_VIOLATION',[]))
        for f in paths:self.assertTrue(covered(f,rep['ignored_protected']),f);self.assertTrue(covered(f,[x['path'] for x in rep['violations'] if x['reason']=='git-ignored path under protected pattern']),f)
        self.assertEqual(len(rep['ignored_protected']),len(set(rep['ignored_protected'])))
        rep=workers.acceptance(self.repo,self.b,self.r,self.v,'one',execute=True,timeout=60);self.assertEqual((rep['status'],rep['scope']['status']),('BLOCKED','SCOPE_VIOLATION'))
    def test_ignored_build_output_and_nested_repo_pass_without_exception(self):
        w=self.prepared(b'.next/\nvendor/\nnode_modules/\n');self.write('src/a.py',b'value = 2\n');self.write('.next/server/app/[slug]/page.js')
        n=self.wt/'vendor/lib';n.mkdir(parents=True);git(n,'init');(n/'x.txt').write_bytes(b'x')
        for i in range(300):self.write('node_modules/pkg/'+str(i)+'.js')
        rep=self.inspect(w);self.assertEqual((rep['status'],rep['files'],rep['ignored_protected'],rep['violations']),('DIFF_SCOPE_PASS',['src/a.py'],[],[]))
        text=json.dumps(rep);self.assertNotIn('node_modules',text);self.assertLess(len(text),1200)
    def test_nested_repo_inside_protected_ignored_dir(self):
        w=self.prepared();n=self.wt/'.claude/skills/evil';n.mkdir(parents=True);git(n,'init');(n/'SKILL.md').write_bytes(b'evil')
        rep=self.inspect(w);self.assertEqual(rep['status'],'SCOPE_VIOLATION');self.assertTrue(covered('.claude/skills/evil/SKILL.md',rep['ignored_protected']))
    def test_ignored_dir_swallowing_narrow_protected_glob(self):
        w=self.prepared();(self.root/'excludes').write_bytes(b'src/legacy/\n');git(self.wt,'config','core.excludesFile',str(self.root/'excludes'));self.write('src/legacy/x.py')
        self.assertEqual(workers.ignored_protected(self.wt,['src/legacy/*.py']),['src/legacy/']) # fail closed: the glob cannot be evaluated through a collapsed directory
        self.assertEqual(workers.inspect(self.wt,w['fork_point_sha'],['src/**'],['src/legacy/*.py'])['status'],'SCOPE_VIOLATION')
        self.assertEqual(workers.inspect(self.wt,w['fork_point_sha'],['src/**'],['docs/ai/**'])['status'],'DIFF_SCOPE_PASS')
    def test_junction_flagged_without_traversal(self):
        if os.name!='nt':self.skipTest('directory junctions are Windows-only')
        w=self.prepared();outside=self.root/'outside';outside.mkdir()
        for i in range(100):(outside/('marker'+str(i)+'.txt')).write_bytes(b'm')
        jn=self.wt/'.ai/local/jn';jn.parent.mkdir(parents=True);subprocess.run(['cmd','/c','mklink','/J',str(jn),str(outside)],check=True,capture_output=True)
        rep=self.inspect(w);text=json.dumps(rep);self.assertEqual((rep['status'],rep['ignored_protected']),('SCOPE_VIOLATION',['.ai/local/']));self.assertNotIn('marker',text);self.assertLess(len(text),1000)
        subprocess.run(['cmd','/c','rmdir',str(jn)],check=True,capture_output=True);jn.parent.rmdir()
        subprocess.run(['cmd','/c','mklink','/J',str(self.wt/'.ai/local'),str(outside)],check=True,capture_output=True) # the protected path itself is the junction
        rep=self.inspect(w);self.assertIn({'path':'.ai/local/','reason':'junction created'},rep['violations']);self.assertNotIn('marker',json.dumps(rep))
        subprocess.run(['cmd','/c','rmdir',str(self.wt/'.ai/local')],check=True,capture_output=True);self.assertEqual(len(list(outside.iterdir())),100)
    def test_default_signature_and_report_keys(self):
        w=self.prepared();rep=workers.inspect(self.wt,w['fork_point_sha'],w['allowed_paths'],w['protected_paths'])
        self.assertEqual(rep['ignored_protected'],[]);self.assertEqual(set(rep),{'status','files','violations','ignored_protected','head','baseline'})
        (self.wt/'AGENTS.md').write_bytes(b'tamper');self.assertEqual(self.inspect(w)['violations'],[{'path':'AGENTS.md','reason':'outside assigned scope or protected'}])

if __name__=='__main__':unittest.main()
