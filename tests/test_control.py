from __future__ import annotations
import unittest,tempfile,copy,os,json,sys
from pathlib import Path
from engine.core import *
from engine import gates,install,catalogue,workers

def make_repo(root):
    repo=Path(root)/'repo';repo.mkdir();git(repo,'init');git(repo,'config','user.email','fixture@example.invalid');git(repo,'config','user.name','Fixture')
    (repo/'src').mkdir();(repo/'src/a.py').write_text('value = 1\n',encoding='utf-8');(repo/'.gitignore').write_text('.ai/local/\n',encoding='utf-8')
    git(repo,'add','.');git(repo,'commit','-m','fixture baseline');return repo

def bundle(repo):
    return {'schema':1,'id':'fixture-task','repo':str(repo),'base_sha':head(repo),'mode':'single-primary-dispatch','phase':'implementation','trust':'owned-private','data_policy':{'classification':'public','sensitive_data_reviewed':True,'approved_surfaces':['claude','codex','cursor'],'consent_evidence':'synthetic fixture data only'},'goal':'Change a bounded fixture','selections':[],
      'agents':[{'id':'main','role':'integration-owner','platform':'claude','permission':'primary-writer','model':'claude-sonnet-5','effort':'medium'}],
      'acceptance':[{'id':'t','type':'command','argv':[sys.executable,'-m','unittest']}],'approved':True,'cost':{'api_paid':False,'auto_topup':False},'stop_conditions':['scope changed']}

def worker(root,repo,n='one',scope='src/**'):
    return {'id':n,'role':'isolated-code-worker','platform':'codex','permission':'isolated-writer','model':'gpt-5.6-terra','effort':'medium','worktree':str(Path(root)/('worker-'+n)),'branch':'pw/'+n,'fork_point_sha':head(repo),'allowed_paths':[scope],'protected_paths':['docs/ai/**']}

def availability(root,agents):
    evidence=Path(root)/'native.txt';evidence.write_text('Synthetic native evidence fixture; NOT a real model availability record.',encoding='utf-8')
    def rec(a):
        proof=lambda cap:{'granted':True,'outcome':'SUCCESS' if cap!='readonly-enforced' else 'TOOL_DENIED','at':now(),'evidence_path':str(evidence),'evidence_sha256':sha(evidence),'source':'synthetic fixture'} # 3.1.2: each grant carries its own proof
        base={'status':'AVAILABLE','efforts':['low','medium','high'],'auth':'subscription-login','verified_at':now(),'evidence_path':str(evidence),'evidence_sha256':sha(evidence),'cli_help_verified':True,'cli_check':{'at':now(),'evidence_path':str(evidence),'evidence_sha256':sha(evidence),'source':'synthetic fixture'},'tool_permissions_tested':True,'observed_model':a['model'],'grants':{c:proof(c) for c in ('read','write','readonly-enforced')},'last_probe':{'capability':'write','outcome':'SUCCESS'}}
        if plan()['models'][a['model']].get('kind')=='auto-selector':base.update({'kind':'auto-selector','selector':'auto','efforts':['default'],'observed_model':'auto'}) # 3.1.0: a Cursor Auto probe record, no fixed backend
        return base
    return {'mythos_enabled':False,'bindings':{a['platform']+':'+a['model']:rec(a) for a in agents}}

class GateCases(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name);self.repo=make_repo(self.root);self.b=bundle(self.repo)
    def tearDown(self):self.t.cleanup()
    def bad(self):
        with self.assertRaises((GateError,ValueError,TypeError)):gates.validate(self.b)
    def test_valid(self):self.assertEqual(gates.validate(self.b)['status'],'VALID_DRAFT')
    def test_missing_data_consent(self):
        del self.b['data_policy']
        with self.assertRaises(GateError):gates.validate(self.b,True,availability(self.root,self.b['agents']))
    def test_restricted_data(self):
        self.b['data_policy']['classification']='restricted'
        with self.assertRaises(GateError):gates.validate(self.b,True,availability(self.root,self.b['agents']))
    def test_unapproved_data_surface(self):
        self.b['data_policy']['approved_surfaces']=['codex']
        with self.assertRaises(GateError):gates.validate(self.b,True,availability(self.root,self.b['agents']))
    def test_false_approval_not_execution(self):
        self.b['approved']=False;gates.validate(self.b)
        with self.assertRaises(GateError):gates.validate(self.b,True,availability(self.root,self.b['agents']))
    def test_incomplete(self):self.b={'approved':True};self.bad()
    def test_unknown_skill(self):self.b['selections']=[{'id':'made-up','phase':'implementation','surface':'web','operation':'method'}];self.bad()
    def test_unknown_role(self):self.b['agents'][0]['role']='made-up';self.bad()
    def test_missing_permissions(self):del self.b['agents'][0]['permission'];self.bad()
    def test_reviewer_writer(self):self.b['agents'][0]['role']='independent-reviewer';self.bad()
    def test_duplicate_primary(self):self.b['agents'].append(dict(self.b['agents'][0],id='other'));self.bad()
    def test_notes_deny_name_not_selection(self):
        self.b['notes']='Do not install humanizer-zh';gates.validate(self.b)
    def test_two_engines_same_surface(self):
        self.b['selections']=[{'id':i,'phase':'implementation','surface':'web','operation':'design-lead'} for i in ['frontend-design','minimalist-ui']];self.bad()
    def test_two_engines_different_surface(self):
        self.b['selections']=[{'id':i,'phase':'implementation','surface':s,'operation':'design-lead'} for i,s in [('frontend-design','web'),('minimalist-ui','admin')]];gates.validate(self.b)
    def test_sequential_motion(self):
        self.b['selections']=[{'id':'animate','phase':'implementation','surface':'web','operation':'build'},{'id':'review-animations','phase':'review','surface':'web','operation':'review'}];gates.validate(self.b)
    def test_execution_duplicate(self):
        self.b['selections']=[{'id':i,'phase':'implementation','surface':'project','operation':'method'} for i in ['executing-plans','subagent-driven-development']];self.bad()
    def test_research_duplicate(self):
        self.b['selections']=[{'id':i,'phase':'implementation','surface':'project','operation':'method'} for i in ['research','deep-research']];self.bad()
    def test_wrapper_dependency(self):
        self.b['selections']=[{'id':'grill-me','phase':'implementation','surface':'project','operation':'method'}];self.bad()
    def test_wrapper_pair_passes(self):
        self.b['selections']=[{'id':i,'phase':'implementation','surface':'project','operation':'method'} for i in ['grill-me','grilling']];gates.validate(self.b)
    def test_worktree_duplicate(self):
        w=worker(self.root,self.repo);v=dict(w,id='two',branch='pw/two',allowed_paths=['tests/**']);self.b['agents']+=[w,v];self.bad()
    def test_scope_overlap(self):
        self.b['agents']+=[worker(self.root,self.repo),worker(self.root,self.repo,'two','src/sub/**')];self.bad()
    def test_protected_scope(self):self.b['agents'].append(worker(self.root,self.repo,scope='.ai/**'));self.bad()
    def test_primary_worktree(self):
        w=worker(self.root,self.repo);w['worktree']=str(self.repo);self.b['agents'].append(w);self.bad()
    def test_unknown_model(self):self.b['agents'][0]['model']='mythos-5-1';self.bad()
    def test_wrong_provider(self):self.b['agents'][0]['model']='gpt-5.6-terra';self.bad()
    def test_astra_none(self):
        self.b['agents'][0].update(platform='codex',model='gpt-6-astra',effort='none');self.bad()
    def test_api_billing(self):self.b['cost']['api_paid']=True;self.bad()
    def test_untrusted_execute(self):
        self.b['trust']='untrusted'
        with self.assertRaises(GateError):gates.validate(self.b,True,availability(self.root,self.b['agents']))
    def test_missing_evidence(self):
        v=availability(self.root,self.b['agents']);(self.root/'native.txt').unlink()
        with self.assertRaises(GateError):gates.validate(self.b,True,v)
    def test_approval_receipt(self):
        v=availability(self.root,self.b['agents']);r=gates.approve(self.b,self.repo,self.root/'approvals','Philip',digest(self.b)[:12],'consent-fixture')
        self.assertTrue(gates.authorize(self.b,r,v,self.repo))
    def test_changed_after_approval(self):
        v=availability(self.root,self.b['agents']);r=gates.approve(self.b,self.repo,self.root/'approvals','Philip',digest(self.b)[:12],'consent-fixture')
        self.b['goal']='changed';
        with self.assertRaises(GateError):gates.authorize(self.b,r,v,self.repo)
    def test_head_changed(self):
        v=availability(self.root,self.b['agents']);r=gates.approve(self.b,self.repo,self.root/'approvals','Philip',digest(self.b)[:12],'consent-fixture')
        (self.repo/'src/a.py').write_text('value=2',encoding='utf-8');git(self.repo,'add','.');git(self.repo,'commit','-m','drift')
        with self.assertRaises(GateError):gates.authorize(self.b,r,v,self.repo)
    def test_policy_fallback_stop(self):
        for reason in ['safety_refusal','policy_denial','residency','permission','auth','workspace_policy','safeguard']:
            with self.subTest(reason=reason),self.assertRaises(GateError):gates.fallback(reason,['gpt-5.6-sol'])
    def test_rate_fallback_only_proposal(self):self.assertEqual(gates.fallback('rate_limit',['gpt-6-astra'])['status'],'FALLBACK_PROPOSAL')
    def test_prepare_and_diff_real_git(self):
        self.b['agents'].append(worker(self.root,self.repo));v=availability(self.root,self.b['agents']);r=gates.approve(self.b,self.repo,self.root/'approvals','Philip',digest(self.b)[:12],'consent-fixture')
        w=workers.prepare(self.repo,self.b,r,v,'one');wt=Path(w['worktree']);(wt/'src/a.py').write_text('value=2',encoding='utf-8')
        self.assertEqual(workers.inspect(wt,w['fork_point_sha'],w['allowed_paths'],w['protected_paths'])['status'],'DIFF_SCOPE_PASS')
        (wt/'AGENTS.md').write_text('tamper',encoding='utf-8')
        self.assertEqual(workers.inspect(wt,w['fork_point_sha'],w['allowed_paths'],w['protected_paths'])['status'],'SCOPE_VIOLATION')
        self.assertEqual((self.repo/'src/a.py').read_text(encoding='utf-8'),'value = 1\n')

class InstallCases(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
    def tearDown(self):self.t.cleanup()
    def test_preview_no_writes(self):
        self.assertEqual(install.bootstrap(self.root)['status'],'PREVIEW');self.assertEqual(list(self.root.iterdir()),[])
    def test_apply_global_first_and_idempotent(self):
        x=install.bootstrap(self.root,True);self.assertEqual(x['status'],'FILES_PREPARED')
        before=(self.root/'.claude/CLAUDE.md').read_bytes();install.bootstrap(self.root,True)
        self.assertEqual(before,(self.root/'.claude/CLAUDE.md').read_bytes())
        self.assertIn('CATALOG-INDEX',(self.root/'.codex/AGENTS.md').read_text(encoding='utf-8'))
        self.assertTrue((self.root/'.cursor/agents/pw-researcher.md').exists())
    def test_user_changes_not_overwritten(self):
        install.bootstrap(self.root,True);p=self.root/'.claude/CLAUDE.md';p.write_text('user change',encoding='utf-8')
        with self.assertRaises(GateError):install.bootstrap(self.root,True)
        self.assertEqual(p.read_text(encoding='utf-8'),'user change')
    def test_unmanaged_no_overwrite(self):
        p=self.root/'.claude/CLAUDE.md';p.parent.mkdir();p.write_text('existing',encoding='utf-8')
        with self.assertRaises(GateError):install.bootstrap(self.root,True)
        self.assertEqual(p.read_text(encoding='utf-8'),'existing')
    def test_rollback_preserves_user_edit(self):
        install.bootstrap(self.root,True);p=self.root/'.claude/CLAUDE.md';p.write_text('user change',encoding='utf-8')
        result=install.Managed(self.root/'.ai-dev-workflow').rollback()
        self.assertIn(str(p),result['retained_user_modified_files']);self.assertEqual(p.read_text(encoding='utf-8'),'user change')
        self.assertFalse((self.root/'.agents/skills/capability-router').is_symlink())
    def test_init_once(self):
        repo=make_repo(self.root);install.init_project(repo,self.root,'single-primary-dispatch','claude')
        p=repo/'AGENTS.md';before=p.read_bytes();second=install.init_project(repo,self.root,'single-primary-dispatch','claude')
        self.assertFalse(second['changed']);self.assertEqual(before,p.read_bytes())
    def test_core_not_activated_without_sources(self):
        install.bootstrap(self.root,True)
        with self.assertRaises((GateError,FileNotFoundError)):install.activate_core(self.root)
        self.assertFalse((self.root/'.claude/skills/brainstorming').exists())
    def test_catalog_index_exposes_dormant_meta(self):
        install.bootstrap(self.root,True);text=(self.root/'.ai-dev-workflow/CATALOG-INDEX.md').read_text(encoding='utf-8')
        self.assertIn('minimalist-ui',text);self.assertFalse((self.root/'.claude/skills/minimalist-ui').exists())
    def test_fetched_name_uses_frontmatter_not_folder(self):
        repo=make_repo(self.root);d=repo/'skills/different-folder';d.mkdir(parents=True);(d/'SKILL.md').write_text('---\nname: actual-skill\ndescription: example\n---\nfixture',encoding='utf-8')
        (repo/'LICENSE').write_text('MIT License\nfixture',encoding='utf-8');git(repo,'add','.');git(repo,'commit','-m','source')
        rec={'id':'actual-skill','upstream_name':'actual-skill','selected':True,'tier':'project-catalog','commit':head(repo),'path_hint':'wrong/path','repo':'fixture'}
        folder,licenses,signals=catalogue.inspect_source(repo,rec);self.assertEqual(folder,d);self.assertTrue(licenses)
    def test_source_commit_mismatch(self):
        repo=make_repo(self.root)
        with self.assertRaises(GateError):catalogue.inspect_source(repo,{'commit':'0'*40,'upstream_name':'x','path_hint':''})
    def test_demote_old_active_phase(self):
        install.bootstrap(self.root,True);repo=make_repo(self.root);b=bundle(repo);rid='social-visual-production'
        b['selections']=[{'id':rid,'phase':'implementation','surface':'ig','operation':'build'}]
        # social skill has no imposed dependency in the actual source registry; inspect stored rule.
        from engine.core import registry
        for dep in registry()[rid]['dependencies']:b['selections'].append({'id':dep,'phase':'implementation','surface':'ig','operation':'method'})
        v=availability(self.root,b['agents']);r=gates.approve(b,repo,self.root/'approval1','Philip',digest(b)[:12],'consent')
        install.promote(self.root,repo,b,r,v);self.assertTrue((repo/'.claude/skills'/rid).exists())
        # Locally promoted metadata dirs are untracked in this small fixture; no execution follows.
        b['selections']=[];b['id']='next-phase';r=gates.approve(b,repo,self.root/'approval2','Philip',digest(b)[:12],'consent')
        install.promote(self.root,repo,b,r,v);self.assertFalse((repo/'.claude/skills'/rid).exists())
        self.assertFalse((repo/'.agents/skills'/rid).is_symlink())

if __name__=='__main__':unittest.main()
