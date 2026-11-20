"""3.0.1 installer/project-state regressions: F02 draft reads SETUP-STATE, F03 draft destination guard, F04/F09 PROMOTED.json,
F11 bootstrap preflight (nothing written on conflict), O1 deployed kit record + checksums, O2 role efforts, package manifest generator."""
from __future__ import annotations
import unittest,tempfile,subprocess,json,os,sys,copy,io,hashlib
import platform as pyplatform
from pathlib import Path
from unittest import mock
from engine.core import *
from engine import install,gates,workers
from tests.test_control import make_repo,bundle,worker,availability

def child(args,home,cwd=None,utf8=1,script=None):
    # Drives the real CLI in a child interpreter that never inherits a leaked PYTHONUTF8 or a billing/CODEX_HOME environment.
    env={k:v for k,v in os.environ.items() if k not in {'PYTHONUTF8','PYTHONIOENCODING','CODEX_HOME',*workers.BILLING_KEYS}};env['PYTHONDONTWRITEBYTECODE']='1'
    argv=[sys.executable,'-X','utf8='+str(utf8),str(script or ROOT/'workflow.py'),'--home',str(home),*[str(a) for a in args]]
    return subprocess.run(argv,cwd=str(cwd or ROOT),env=env,stdin=subprocess.DEVNULL,capture_output=True,timeout=600)

def out_json(r):return json.loads(r.stdout.decode('utf-8'))

def copy_kit(dst,manifest=True,checksums=True,extra=()):
    # Byte copy of the shipped areas (no copytree: the OneDrive-hosted skill folders carry a read-only directory attribute).
    dst=Path(dst)
    for n in install.kit_files()+['PACKAGE-MANIFEST.json']*manifest+['SHA256SUMS']*checksums:write_bytes(dst/n,(ROOT/n).read_bytes())
    for n,data in extra:write_bytes(dst/n,data)
    return dst

def link_dir(link,target):
    # Directory link that needs no privilege on Windows (junction) or a symlink elsewhere; both are refused parents for managed writes.
    Path(target).mkdir(parents=True,exist_ok=True);Path(link).parent.mkdir(parents=True,exist_ok=True)
    if os.name=='nt':import _winapi;_winapi.CreateJunction(str(target),str(link))
    else:os.symlink(str(target),str(link),target_is_directory=True)

def unlink_dir(link):os.rmdir(link) if os.name=='nt' else os.unlink(link) # removes the link only, never its target

def init_repo(root,mode,platform):
    repo=make_repo(root);install.init_project(repo,root,mode,platform);git(repo,'add','.');git(repo,'commit','-m','governance');return repo

class DraftCases(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve()
    def tearDown(self):self.t.cleanup()
    def state_bytes(self,repo):return tuple((repo/'.ai'/n).read_bytes() for n in ['SETUP-STATE.json','CURRENT-STATE.json'])
    def test_draft_reads_setup_state(self):
        for mode,platform,mid in [('cross-platform-triad','cursor','cursor-auto'),('single-inline','claude','claude-opus-5'),('single-primary-dispatch','codex','gpt-6-astra')]: # 3.1.0: a Cursor project draft starts on the Auto selector (route_strategy cursor_auto)
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:
                repo=init_repo(Path(d).resolve(),mode,platform);before=self.state_bytes(repo);b=install.draft_bundle(repo);a=b['agents'][0]
                self.assertEqual((b['mode'],a['platform'],a['model'],a['permission'],b['phase'],b['approved'],b['repo'],b['base_sha']),(mode,platform,mid,'read-only','discovery',False,str(repo),head(repo)))
                self.assertEqual(gates.validate(b)['status'],'VALID_DRAFT');self.assertEqual(self.state_bytes(repo),before);self.assertTrue(clean(repo))
    def test_draft_explicit_override_does_not_write_back(self):
        repo=init_repo(self.root,'cross-platform-triad','claude');before=self.state_bytes(repo)
        b=install.draft_bundle(repo,platform='codex',mode='single-inline');a=b['agents'][0]
        self.assertEqual((b['mode'],a['platform'],a['model']),('single-inline','codex','gpt-6-astra'));self.assertEqual(gates.validate(b)['status'],'VALID_DRAFT')
        self.assertEqual(self.state_bytes(repo),before);self.assertEqual(read_json(repo/'.ai/SETUP-STATE.json')['mode'],'cross-platform-triad')
        b=install.draft_bundle(repo,platform='codex');self.assertEqual((b['mode'],b['agents'][0]['model']),('cross-platform-triad','gpt-6-astra'))
        with self.assertRaisesRegex(GateError,'invalid mode'):install.draft_bundle(repo,mode='bogus')
        with self.assertRaisesRegex(GateError,'invalid primary platform'):install.draft_bundle(repo,platform='bogus')
    def test_draft_requires_init_and_repository_root(self):
        repo=make_repo(self.root)
        with self.assertRaisesRegex(GateError,'init'):install.draft_bundle(repo)
        install.init_project(repo,self.root,'single-inline','claude');git(repo,'add','.');git(repo,'commit','-m','governance')
        with self.assertRaisesRegex(GateError,'repository root'):install.draft_bundle(repo/'src')
        self.assertEqual(install.draft_bundle(repo)['mode'],'single-inline')
    def test_init_state_is_phase_neutral_and_versioned(self):
        repo=make_repo(self.root);install.init_project(repo,self.root,'single-primary-dispatch','claude')
        self.assertEqual(read_json(repo/'.ai/CURRENT-STATE.json')['next'],'propose and approve a phase bundle; an active promotion is recorded in .ai/local/PROMOTED.json')
        version=read_json(ROOT/'PACKAGE-MANIFEST.json')['version'];self.assertEqual((install.version(),read_json(repo/'.ai/SETUP-STATE.json')['version']),(version,version))
        (self.root/'other').mkdir()
        with self.assertRaisesRegex(GateError,'invalid mode'):install.init_project(make_repo(self.root/'other'),self.root,'bogus','claude')
    def test_cli_draft_mirrors_setup_and_accepts_mode(self):
        repo=init_repo(self.root,'cross-platform-triad','cursor');out=self.root/'b.json'
        r=child(['draft','--repo',repo,'--out',out],self.root);self.assertEqual(r.returncode,0,r.stderr);b=read_json(out)
        self.assertEqual((b['mode'],b['agents'][0]['platform'],out_json(r)['mode']),('cross-platform-triad','cursor','cross-platform-triad'))
        r=child(['draft','--repo',repo,'--mode','single-inline','--platform','claude','--out',self.root/'b2.json'],self.root);self.assertEqual(r.returncode,0,r.stderr)
        b=read_json(self.root/'b2.json');self.assertEqual((b['mode'],b['agents'][0]['platform']),('single-inline','claude'));self.assertTrue(clean(repo))
    def test_cli_draft_relative_out_from_other_cwd(self):
        repo=init_repo(self.root,'single-primary-dispatch','claude')
        r=child(['draft','--repo',repo,'--out','repo/.ai/local/d.json'],self.root,cwd=self.root);self.assertEqual(r.returncode,0,r.stderr)
        self.assertTrue((repo/'.ai/local/d.json').is_file());self.assertTrue(clean(repo))
        r=child(['draft','--repo',repo,'--out','repo/.ai/d.json'],self.root,cwd=self.root);self.assertEqual(r.returncode,2,r.stdout)
        self.assertIn(b'BLOCKED',r.stderr);self.assertIn(b'git-ignored',r.stderr);self.assertFalse((repo/'.ai/d.json').exists());self.assertTrue(clean(repo))
        r=child(['draft','--repo',repo,'--out','outside.json'],self.root,cwd=self.root);self.assertEqual(r.returncode,0,r.stderr)
        self.assertNotIn(b'outside repository',r.stderr);self.assertTrue((self.root/'outside.json').is_file());self.assertTrue(clean(repo))
    def test_cli_draft_refuses_tracked_documented_existing_and_subdirectory(self):
        repo=init_repo(self.root,'single-primary-dispatch','claude');tracked=repo/'src/a.py';before=tracked.read_bytes()
        r=child(['draft','--repo',repo,'--out',tracked],self.root);self.assertEqual(r.returncode,2);self.assertIn(b'git-ignored',r.stderr);self.assertEqual(tracked.read_bytes(),before)
        r=child(['draft','--repo',repo,'--out',repo/'.ai/discovery-bundle.json'],self.root);self.assertEqual(r.returncode,2);self.assertIn(b'git-ignored',r.stderr)
        self.assertFalse((repo/'.ai/discovery-bundle.json').exists());self.assertTrue(clean(repo))
        existing=repo/'.ai/local/x.json';write_json(existing,{});r=child(['draft','--repo',repo,'--out',existing],self.root);self.assertEqual(r.returncode,2);self.assertIn(b'destination exists',r.stderr)
        r=child(['draft','--repo',repo/'src','--out',self.root/'y.json'],self.root);self.assertEqual(r.returncode,2);self.assertIn(b'repository root',r.stderr);self.assertFalse((self.root/'y.json').exists())
    def test_cli_draft_non_ascii_ignored_destination_legacy_codec(self):
        repo=init_repo(self.root,'single-primary-dispatch','claude');out=repo/'.ai/local/專案/bundle.json'
        r=child(['draft','--repo',repo,'--out',out],self.root,utf8=0);self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(read_json(out)['repo'],str(repo));self.assertTrue(clean(repo))

class PromoteCases(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();install.bootstrap(self.root,True)
        self.repo=init_repo(self.root,'single-primary-dispatch','claude');self.rid='social-visual-production';self.promoted=self.repo/'.ai/local/PROMOTED.json'
        self.b=bundle(self.repo);self.b['selections']=[{'id':self.rid,'phase':'implementation','surface':'ig','operation':'build'}]+[{'id':d,'phase':'implementation','surface':'ig','operation':'method'} for d in registry()[self.rid]['dependencies']]
    def tearDown(self):self.t.cleanup()
    def approve(self,b):
        v=availability(self.root,b['agents']);r=gates.approve(b,self.repo,self.repo/'.ai/local/approvals','Philip',digest(b)[:12],'consent-fixture');return r,v
    def test_promote_records_active_contract_locally(self):
        r,v=self.approve(self.b);state=self.repo/'.ai/SETUP-STATE.json';current=self.repo/'.ai/CURRENT-STATE.json';before=(state.read_bytes(),current.read_bytes())
        out=install.promote(self.root,self.repo,self.b,r,v)
        self.assertEqual((out['status'],[x['id'] for x in out['records']],out['not_materialised'],out['reload_required']),('PROMOTED',[self.rid],[],True))
        p=read_json(self.promoted)
        self.assertEqual({k:p[k] for k in ['schema','phase','mode','base_sha','write_owner','active_ids','not_materialised','reload_required','records']},{'schema':1,'phase':'implementation','mode':'single-primary-dispatch','base_sha':head(self.repo),'write_owner':'main','active_ids':[self.rid],'not_materialised':[],'reload_required':True,'records':out['records']})
        self.assertEqual((p['bundle'],p['bundle_digest'],digest(p['bundle'])),(self.b,digest(self.b),digest(self.b)));self.assertIn('promoted_at',p)
        self.assertTrue((self.repo/'.ai/local/approvals'/(p['bundle_digest']+'.json')).is_file())
        self.assertEqual((state.read_bytes(),current.read_bytes()),before);self.assertTrue(clean(self.repo));self.assertTrue(gates.authorize(self.b,r,v,self.repo))
        self.assertNotIn('PASS',json.dumps(out));self.assertNotIn('PASS',json.dumps(p))
    def test_tool_profile_not_materialised_then_next_phase_demotes(self):
        self.b['selections'].append({'id':'security-scanner-profile','phase':'implementation','surface':'project','operation':'tool-profile'})
        r,v=self.approve(self.b);out=install.promote(self.root,self.repo,self.b,r,v)
        self.assertEqual([x['id'] for x in out['records']],[self.rid]);self.assertTrue((self.repo/'.claude/skills'/self.rid).is_dir())
        self.assertEqual(len(out['not_materialised']),1);row=out['not_materialised'][0]
        self.assertEqual((row['id'],row['tier'],row['status'],sorted(row)),('security-scanner-profile','project-tool-profile','NOT_MATERIALISED',['id','note','status','tier']))
        text=json.dumps(out);self.assertNotIn('PASS',text);self.assertNotIn('visual-regression-profile',text);self.assertNotIn('NOT_APPLICABLE',text)
        p=read_json(self.promoted);self.assertEqual((p['active_ids'],p['not_materialised']),(['security-scanner-profile',self.rid],out['not_materialised']))
        b2=copy.deepcopy(self.b);b2['id']='next-phase';b2['selections']=[];r2,v2=self.approve(b2);out2=install.promote(self.root,self.repo,b2,r2,v2)
        self.assertEqual((out2['status'],out2['records'],out2['not_materialised']),('PROMOTED',[],[]))
        self.assertFalse((self.repo/'.claude/skills'/self.rid).exists());self.assertFalse((self.repo/'.agents/skills'/self.rid).exists())
        self.assertEqual((read_json(self.promoted)['active_ids'],read_json(self.promoted)['write_owner']),([],'main'))
    def test_write_owner_follows_bundle(self):
        b=copy.deepcopy(self.b);b['id']='triad';b['mode']='cross-platform-triad';b['agents'][0].update({'platform':'cursor','model':'cursor-auto','effort':'default'});r,v=self.approve(b);install.promote(self.root,self.repo,b,r,v) # 3.1.0: a Cursor integration-owner runs on the Auto selector; fixed Cursor routes are refused
        p=read_json(self.promoted);self.assertEqual((p['write_owner'],p['mode'],p['bundle']['id']),('main','cross-platform-triad','triad'))
        b=copy.deepcopy(self.b);b['id']='review-phase';b['phase']='review';b['agents'][0]['permission']='read-only';b['selections']=[{'id':self.rid,'phase':'review','surface':'ig','operation':'review'}]
        r,v=self.approve(b);out=install.promote(self.root,self.repo,b,r,v);p=read_json(self.promoted)
        self.assertEqual((p['write_owner'],p['phase'],[x['id'] for x in out['records']]),(None,'review',[self.rid]))
    def test_legacy_promoted_tolerated_and_repromote_idempotent(self):
        r,v=self.approve(self.b);first=install.promote(self.root,self.repo,self.b,r,v);skill=self.repo/'.claude/skills'/self.rid;h=tree_hash(skill)
        write_json(self.promoted,{'bundle_digest':digest(self.b),'records':first['records'],'reload_required':True}) # 3.0.0 shape
        second=install.promote(self.root,self.repo,self.b,r,v);self.assertEqual((second['records'],read_json(self.promoted)['schema']),(first['records'],1))
        third=install.promote(self.root,self.repo,self.b,r,v);self.assertEqual((third['records'],tree_hash(skill)),(first['records'],h))
        write_json(self.promoted,{'bundle_digest':digest(self.b),'records':first['records'],'reload_required':True})
        b2=copy.deepcopy(self.b);b2['id']='next-phase';b2['selections']=[];r2,v2=self.approve(b2);install.promote(self.root,self.repo,b2,r2,v2)
        self.assertFalse(skill.exists());self.assertEqual(read_json(self.promoted)['records'],[])
    def test_head_drift_after_promotion_blocks_and_template_states_rule(self):
        r,v=self.approve(self.b);install.promote(self.root,self.repo,self.b,r,v)
        (self.repo/'src/a.py').write_text('value = 2\n',encoding='utf-8');git(self.repo,'add','.');git(self.repo,'commit','-m','writer work')
        p=read_json(self.promoted);self.assertEqual(p['phase'],'implementation');self.assertNotEqual(p['base_sha'],head(self.repo))
        with self.assertRaisesRegex(GateError,'drifted'):gates.authorize(self.b,r,v,self.repo)
        template=read_text(ROOT/'templates/PROJECT-AGENTS.md');installed=read_text(self.repo/'AGENTS.md')
        for needle in ['.ai/local/PROMOTED.json','base_sha','bundle_digest','.ai/local/approvals/','not_materialised','only discovery','cannot raise the phase']:
            self.assertIn(needle,template);self.assertIn(needle,installed)
        self.assertLess(template.index('SETUP-STATE.json'),template.index('PROMOTED.json'));self.assertLess(template.index('PROMOTED.json'),template.index('CURRENT-STATE.json'))
    def test_cli_approve_then_promote(self):
        bp=self.repo/'.ai/local/implementation-bundle.json';write_json(bp,self.b);av=self.root/'availability.json';write_json(av,availability(self.root,self.b['agents']))
        r=child(['approve',bp,'--by','Philip','--consent-evidence','fixture record','--confirm',digest(self.b)[:12]],self.root);self.assertEqual(r.returncode,0,r.stderr)
        receipt=self.repo/'.ai/local/approvals'/(digest(self.b)+'.json');self.assertTrue(receipt.is_file())
        r=child(['promote',bp,'--receipt',receipt,'--availability',av],self.root);self.assertEqual(r.returncode,0,r.stderr);out=out_json(r)
        self.assertEqual((out['status'],[x['id'] for x in out['records']]),('PROMOTED',[self.rid]));p=read_json(self.promoted)
        self.assertEqual((p['phase'],p['write_owner'],p['base_sha']),('implementation','main',head(self.repo)));self.assertTrue(clean(self.repo))

class BootstrapCases(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.state=self.root/'.ai-dev-workflow'
    def tearDown(self):self.t.cleanup()
    def files(self):return sorted(str(p.relative_to(self.root)) for p in self.root.rglob('*') if p.is_file())
    def refused(self,home=None):
        with self.assertRaisesRegex(GateError,'nothing written') as cm:install.bootstrap(home or self.root,True)
        return str(cm.exception)
    def test_preview_full_plan_then_unmanaged_conflict_flow(self):
        seed=self.root/'.codex/AGENTS.md';seed.parent.mkdir();seed.write_text('existing',encoding='utf-8');only=[str(Path('.codex/AGENTS.md'))]
        pv=install.bootstrap(self.root);self.assertEqual((pv['status'],pv['no_model_calls'],pv['requires']),('PREVIEW',True,[str(ROOT/'SHA256SUMS')]))
        self.assertEqual([(c['path'],c['status']) for c in pv['conflicts']],[(str(seed),'unmanaged-exists')]);self.assertIn('move the file aside',pv['conflicts'][0]['hint'])
        names=[Path(x).name for x in pv['will_write']]
        for n in ['pw-researcher.md','pw-researcher.toml','capability-router','SHA256SUMS','CLAUDE.md','workflow.py','CODEX-CONFIG-SNIPPET.toml']:self.assertIn(n,names)
        self.assertGreater(len(pv['will_write']),40);self.assertEqual(pv['unchanged'],0);self.assertEqual(self.files(),only)
        msg=self.refused();self.assertIn('unmanaged-exists',msg);self.assertIn(str(seed),msg);self.assertEqual(self.files(),only);self.assertEqual(seed.read_text(encoding='utf-8'),'existing')
        # Hand-merging the exact kit bytes does not adopt the file: it stays unmanaged until moved aside.
        planned={str(p):d for p,d in install.planned_writes(self.root,self.state)};seed.write_bytes(planned[str(seed)])
        self.assertEqual([c['status'] for c in install.bootstrap(self.root)['conflicts']],['unmanaged-exists']);self.refused();self.assertEqual(self.files(),only)
        seed.rename(seed.with_name('AGENTS.md.bak'));self.assertEqual(install.bootstrap(self.root,True)['status'],'FILES_PREPARED');self.assertTrue((self.state/'bootstrap.json').is_file())
        # Re-merging the user's paragraph makes it user-modified: refused, listed by doctor, kept by rollback.
        seed.write_bytes(seed.read_bytes()+b'\nexisting user paragraph\n');pv=install.bootstrap(self.root)
        self.assertEqual([(c['path'],c['status'],c['hint']) for c in pv['conflicts']],[(str(seed),'user-modified','merge or restore, then re-run')])
        self.assertIn(str(seed),install.doctor(self.root)['managed_drift']);snapshot=self.files();self.refused();self.assertEqual(self.files(),snapshot)
        result=install.Managed(self.state).rollback();self.assertIn(str(seed),result['retained_user_modified_files']);self.assertIn(b'existing user paragraph',seed.read_bytes())
    def test_foreign_file_in_codex_mirror_blocks(self):
        seed=self.root/'.agents/skills/capability-router/notes.txt';seed.parent.mkdir(parents=True);seed.write_text('mine',encoding='utf-8')
        pv=install.bootstrap(self.root);self.assertEqual([(c['path'],c['status']) for c in pv['conflicts']],[(str(seed.parent),'mirror-drift')]);self.assertIn('notes.txt',pv['conflicts'][0]['hint'])
        self.refused();self.assertEqual(self.files(),[str(Path('.agents/skills/capability-router/notes.txt'))])
    def test_custom_catalog_drift_blocks_pending_writes(self):
        install.bootstrap(self.root,True);staged=self.state/'catalog/capability-router/SKILL.md';staged.write_bytes(staged.read_bytes()+b'\nlocal edit\n')
        gone=self.root/'.cursor/agents/pw-researcher.md';gone.unlink() # a legitimate pending write that must wait while any conflict exists
        pv=install.bootstrap(self.root);self.assertEqual([(c['path'],c['status']) for c in pv['conflicts']],[(str(staged.parent),'custom-catalog-drift')]);self.assertIn(str(gone),pv['will_write'])
        self.refused();self.assertFalse(gone.exists())
    def test_post_install_preview_empty_and_plan_complete(self):
        pre=install.bootstrap(self.root);self.assertEqual(pre['conflicts'],[]);install.bootstrap(self.root,True)
        post=install.bootstrap(self.root);self.assertEqual((post['will_write'],post['conflicts']),([],[]));self.assertGreater(post['unchanged'],40)
        journal=install.Managed(self.state).data;keys=[k for k in journal if not Path(k).is_relative_to(self.root/'.agents/skills')]
        self.assertTrue(keys);self.assertEqual(sorted(set(keys)-set(pre['will_write'])),[])
        self.assertEqual(sorted(set(str(p) for p,_ in install.planned_writes(self.root,self.state))-set(journal)),[])
        self.assertTrue((self.root/'.agents/skills/capability-router/SKILL.md').is_file() or (self.root/'.agents/skills/capability-router').is_symlink())
    def test_linked_parent_blocks_before_any_write(self):
        for rel in ['.claude','.agents/skills']:
            with self.subTest(rel=rel),tempfile.TemporaryDirectory() as d:
                home=Path(d).resolve();link_dir(home/rel,home/'elsewhere');pv=install.bootstrap(home)
                self.assertEqual({c['status'] for c in pv['conflicts']},{'symlink-parent'});self.assertTrue(all(Path(c['path']).is_relative_to(home/rel) for c in pv['conflicts']))
                self.refused(home);self.assertEqual([p for p in home.rglob('*') if p.is_file()],[])
    def test_discovery_link_classification(self):
        src=self.root/'.claude/skills/capability-router';dest=self.root/'.agents/skills/capability-router';link_dir(dest,src)
        pv=install.bootstrap(self.root);self.assertEqual(pv['conflicts'],[]);self.assertNotIn(str(dest),pv['will_write'])
        self.assertEqual(install.bootstrap(self.root,True)['status'],'FILES_PREPARED');self.assertTrue((dest/'SKILL.md').is_file())
        post=install.bootstrap(self.root);self.assertEqual((post['will_write'],post['conflicts']),([],[]))
        unlink_dir(dest);link_dir(dest,self.root/'elsewhere');pv=install.bootstrap(self.root)
        self.assertEqual([(c['path'],c['status']) for c in pv['conflicts']],[(str(dest),'unexpected-link')]);snapshot=self.files();self.refused();self.assertEqual(self.files(),snapshot)
    def test_source_tree_without_checksums_writes_nothing(self):
        pkg=copy_kit(self.root/'pkg',manifest=False,checksums=False);home=self.root/'home';home.mkdir()
        with mock.patch.object(install,'ROOT',pkg):
            pv=install.bootstrap(home);self.assertEqual(pv['requires'],[str(pkg/'SHA256SUMS')])
            self.assertEqual([(c['path'],c['status']) for c in pv['conflicts']],[(str(pkg/'SHA256SUMS'),'missing-checksum-manifest')]);self.assertTrue(pv['will_write'])
            self.refused(home);self.assertEqual(list(home.iterdir()),[]);self.assertEqual(install.version(),'3.0.1')
    def test_unlisted_copied_file_named_and_never_deployed(self):
        pkg=copy_kit(self.root/'pkg');write_package_manifest(pkg);write_bytes(pkg/'engine/extra_unlisted.py',b'# not in the distribution\n');home=self.root/'home';home.mkdir();kit=home/'.ai-dev-workflow/kit'
        with mock.patch.object(install,'ROOT',pkg):
            pv=install.bootstrap(home);self.assertEqual(pv['unlisted'],['engine/extra_unlisted.py']);self.assertFalse([x for x in pv['will_write'] if x.endswith('extra_unlisted.py')]);self.assertEqual(list(home.iterdir()),[])
            report=install.bootstrap(home,True);self.assertEqual((report['status'],report['kit']['unlisted']),('FILES_PREPARED',['engine/extra_unlisted.py']))
            d=install.doctor(home);self.assertEqual((d['kit']['unlisted'],d['kit_verification']),(['engine/extra_unlisted.py'],'PACKAGE_BYTES_VERIFIED'))
        self.assertFalse((kit/'engine/extra_unlisted.py').exists());self.assertTrue((kit/'engine/install.py').is_file())
        deployed={p.relative_to(kit).as_posix() for p in kit.rglob('*') if p.is_file()}-{'SHA256SUMS'};self.assertEqual(deployed,{l.split('  ',1)[1] for l in read_text(kit/'SHA256SUMS').splitlines()})
    def test_deployed_kit_verifiable_and_records_interpreter(self):
        pkg=copy_kit(self.root/'pkg');write_package_manifest(pkg);version=read_json(pkg/'PACKAGE-MANIFEST.json')['version'];home=self.root/'home';home.mkdir();state=home/'.ai-dev-workflow';kit=state/'kit'
        with mock.patch.object(install,'ROOT',pkg):
            report=install.bootstrap(home,True);k=report['kit'];names=install.kit_files()
            self.assertEqual(k,{'source_root':str(pkg),'version':version,'interpreter':sys.executable,'python':pyplatform.python_version(),'files':len(names),'checksums_listed':len(names),'unlisted':[]})
            self.assertEqual((read_json(state/'bootstrap.json')['kit'],read_json(state/'catalog-state.json')['capability-router']['commit']),(k,'package-'+version))
            d=install.doctor(home);self.assertEqual((d['kit'],d['kit_verification'],d['managed_drift']),(k,'PACKAGE_BYTES_VERIFIED',[]))
            repo=make_repo(self.root);install.init_project(repo,home,'single-inline','claude');self.assertEqual(read_json(repo/'.ai/SETUP-STATE.json')['version'],version)
        deployed={p.relative_to(kit).as_posix() for p in kit.rglob('*') if p.is_file()}-{'SHA256SUMS'}
        listed={l.split('  ',1)[1] for l in read_text(kit/'SHA256SUMS').splitlines()};self.assertEqual(deployed,listed);self.assertEqual(verify_package(kit)['files'],len(names))
        r=child(['verify-package'],home,cwd=kit,utf8=0,script=kit/'workflow.py');self.assertEqual(r.returncode,0,r.stderr);self.assertIn(b'PACKAGE_BYTES_VERIFIED',r.stdout)
        r=child(['doctor'],home,utf8=0,script=kit/'workflow.py');self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(out_json(r)['kit_verification'],'PACKAGE_BYTES_VERIFIED')
    def test_doctor_reports_malformed_kit_checksums_without_crash(self):
        install.bootstrap(self.root,True);sums=self.state/'kit/SHA256SUMS';lines=read_text(sums).splitlines();d=install.doctor(self.root)
        self.assertTrue(d['kit_verification']=='PACKAGE_BYTES_VERIFIED' or d['kit_verification'].startswith('BLOCKED: package file modified/missing: '),d['kit_verification'])
        self.assertEqual(d['kit']['interpreter'],sys.executable);self.assertEqual((d['kit']['source_root'],d['kit']['files']),(str(ROOT),len(install.kit_manifest()['copied'])))
        write_bytes(sums,('garbage-without-separator\n'+'\n'.join(lines)+'\n').encode())
        d=install.doctor(self.root);self.assertTrue(d['kit_verification'].startswith('BLOCKED'),d['kit_verification']);self.assertIn(str(sums),d['managed_drift'])
        r=child(['doctor'],self.root,utf8=0);self.assertEqual(r.returncode,0,r.stderr);self.assertTrue(out_json(r)['kit_verification'].startswith('BLOCKED'))
    def test_upgrade_over_300_shaped_state(self):
        install.bootstrap(self.root,True);m=install.Managed(self.state);sums=self.state/'kit/SHA256SUMS';sums.unlink();del m.data[str(sums)];changed=[]
        for p in sorted((self.root/'.codex/agents').glob('*.toml')):
            old=p.read_bytes().replace(b'"high"',b'"medium"')
            if old!=p.read_bytes():write_bytes(p,old);m.data[str(p)]['sha256']=hashlib.sha256(old).hexdigest();changed.append(str(p))
        write_json(m.path,m.data);boot=read_json(self.state/'bootstrap.json');del boot['kit'];write_json(self.state/'bootstrap.json',boot);self.assertEqual(len(changed),8) # 3.1.15: every Codex role adapter is high (effort floor), so all eight tomls change; before 3.1.15 only reviewer + architecture-advisor were high
        d=install.doctor(self.root);self.assertEqual((d['kit'],d['managed_drift']),('NOT_RECORDED',[]));self.assertTrue(d['kit_verification'].startswith('BLOCKED: checksum manifest missing'),d['kit_verification'])
        pv=install.bootstrap(self.root);self.assertEqual((sorted(pv['will_write']),pv['conflicts']),(sorted([str(sums),*changed]),[]))
        self.assertEqual(install.bootstrap(self.root,True)['status'],'FILES_PREPARED');self.assertTrue(sums.is_file())
        for p in changed:self.assertIn(b'"high"',Path(p).read_bytes())
        d=install.doctor(self.root);self.assertEqual((d['managed_drift'],d['kit']['files']),([],len(install.kit_manifest()['copied'])))
    def test_role_efforts_policy_and_validation(self):
        models=plan()['models'];eff=install.role_efforts()
        for name,r in roles()['roles'].items():
            self.assertEqual((set(eff[name]),r['effort']),({'claude','codex','cursor'},eff[name]))
            for platform,mid in [('claude',r['claude']),('codex',r['codex']),('cursor',r['cursor'])]:self.assertIn(eff[name][platform],models[mid]['efforts'])
            self.assertEqual(eff[name]['claude'],'high',name) # 3.1.15: effort floor high
            self.assertEqual((r['cursor'],eff[name]['cursor']),('cursor-auto','default'),name) # 3.1.0: Cursor runs Auto only; no per-role Cursor model or effort
            self.assertEqual(eff[name]['codex'],'high',name) # 3.1.15: every fixed route at the floor or above
        bad=copy.deepcopy(roles());bad['roles']['researcher']['effort']['codex']='xhigh' # gpt-5.6-terra has no xhigh
        with mock.patch.object(install,'roles',lambda:bad):
            with self.assertRaisesRegex(GateError,'account plan'):install.bootstrap(self.root)
            with self.assertRaisesRegex(GateError,'account plan'):install.bootstrap(self.root,True)
        missing=copy.deepcopy(roles());del missing['roles']['researcher']['effort']
        with mock.patch.object(install,'roles',lambda:missing):
            with self.assertRaisesRegex(GateError,'effort'):install.bootstrap(self.root,True)
        self.assertEqual(list(self.root.iterdir()),[])
    def test_adapters_follow_role_effort_and_stay_identical(self):
        import yaml,tomllib
        install.bootstrap(self.root,True);eff=install.role_efforts()
        for name,r in roles()['roles'].items():
            ident='pw-'+name;cc=yaml.safe_load(read_text(self.root/'.claude/agents'/(ident+'.md')).split('---\n')[1]);self.assertEqual(cc['effort'],eff[name]['claude'],ident)
            co=tomllib.loads(read_text(self.root/'.codex/agents'/(ident+'.toml')));self.assertEqual((co['model_reasoning_effort'],co['model'],co['sandbox_mode']),(eff[name]['codex'],r['codex'],'read-only'),ident)
            cu=yaml.safe_load(read_text(self.root/'.cursor/agents'/(ident+'.md')).split('---\n')[1]);self.assertEqual((cu['model'],cu['readonly']),('inherit',True),ident);self.assertNotIn('[effort=',read_text(self.root/'.cursor/agents'/(ident+'.md'))) # 3.1.0: Cursor adapters inherit the session's Auto selector
        self.assertEqual(tomllib.loads(read_text(self.root/'.codex/agents/pw-independent-reviewer.toml'))['model_reasoning_effort'],'high')
        adapters=sorted(p for d in ['.claude/agents','.codex/agents','.cursor/agents'] for p in (self.root/d).iterdir());before={p:p.read_bytes() for p in adapters};self.assertEqual(len(adapters),24)
        self.assertEqual(install.bootstrap(self.root,True)['status'],'FILES_PREPARED');self.assertEqual({p:p.read_bytes() for p in adapters},before)
        snippet=tomllib.loads(read_text(self.state/'CODEX-CONFIG-SNIPPET.toml'));self.assertEqual(snippet['model']+'/'+snippet['model_reasoning_effort'],plan()['route_strategy']['codex_primary'])
    def test_user_modified_adapter_refused_and_retained(self):
        install.bootstrap(self.root,True);p=self.root/'.codex/agents/pw-researcher.toml';p.write_bytes(p.read_bytes()+b'# my tweak\n')
        pv=install.bootstrap(self.root);self.assertEqual(([(c['path'],c['status']) for c in pv['conflicts']],pv['will_write']),([(str(p),'user-modified')],[str(p)])) # planned but blocked
        self.refused();self.assertIn(b'# my tweak',p.read_bytes());self.assertIn(str(p),install.Managed(self.state).rollback()['retained_user_modified_files']);self.assertIn(b'# my tweak',p.read_bytes())
    def test_managed_status_classifier(self):
        m=install.Managed(self.state);p=self.root/'file.txt'
        self.assertEqual(m.status(p,b'a'),'new');p.write_bytes(b'a');self.assertEqual(m.status(p,b'a'),'unmanaged-exists')
        p.unlink();m.put(p,b'a');self.assertEqual((m.status(p,b'a'),m.status(p,b'b')),('unchanged','update'))
        p.write_bytes(b'user');self.assertEqual(m.status(p,b'a'),'user-modified');self.assertEqual(self.files(),[str(Path('.ai-dev-workflow/managed.json')),'file.txt'])
        link=self.root/'linked';link_dir(link,self.root/'target');self.assertEqual(m.status(link,b'a'),'symlink')
        with self.assertRaisesRegex(GateError,'parent symlink'):m.put(link/'inner.txt',b'x')
        self.assertFalse((self.root/'target/inner.txt').exists())
    def test_global_contract_names_recorded_interpreter(self):
        install.bootstrap(self.root,True)
        for p in [self.state/'global/AGENTS.md',self.root/'.codex/AGENTS.md']:
            text=read_text(p);self.assertIn('CATALOG-INDEX',text);self.assertIn('kit.interpreter',text);self.assertIn(self.state.as_posix()+'/bootstrap.json',text)

class PackageManifestCases(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve()
    def tearDown(self):self.t.cleanup()
    def test_generator_shape_exclusions_and_verification(self):
        tree=self.root/'tree';files={'README.md':b'# r\n','LICENSE':b'lic\n','config/a.json':b'{}\n','engine/core.py':b'x=1\n','00-開始.md':'# 開始\n'.encode('utf-8'),'workflow.py':b'\n'}
        for n,d in files.items():write_bytes(tree/n,d)
        for n in ['.git/HEAD','.claude/settings.json','engine/__pycache__/core.cpython-313.pyc','.venv/pyvenv.cfg','.gitattributes','SHA256SUMS']:write_bytes(tree/n,b'skip\n')
        write_json(tree/'PACKAGE-MANIFEST.json',{'version':'1.2.3','files':[{'path':'stale','bytes':0,'sha256':'0'}],'operator_start':'00-開始.md','operator_instruction':'01-SETUP.md'})
        out=write_package_manifest(tree);self.assertEqual((out['version'],out['files'],out['checksums']),('1.2.3',len(files),len(files)+1))
        raw=(tree/'PACKAGE-MANIFEST.json').read_bytes();self.assertNotIn(b'\r',raw);self.assertIn('00-開始.md'.encode('utf-8'),raw);self.assertNotIn(b'\\u',raw);self.assertTrue(raw.endswith(b'}\n'))
        m=json.loads(raw.decode('utf-8'));self.assertEqual(list(m),['version','files','operator_start','operator_instruction']);self.assertEqual(m['operator_start'],'00-開始.md')
        order=[f['path'] for f in m['files']];self.assertEqual(order,sorted(files));self.assertLess(order.index('LICENSE'),order.index('config/a.json'))
        self.assertEqual([list(f) for f in m['files']],[['path','bytes','sha256']]*len(files))
        self.assertEqual([(f['bytes'],f['sha256']) for f in m['files']],[(len(files[n]),hashlib.sha256(files[n]).hexdigest()) for n in sorted(files)])
        self.assertEqual(raw,(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
        sums=(tree/'SHA256SUMS').read_bytes();self.assertNotIn(b'\r',sums);lines=sums.decode('utf-8').splitlines()
        self.assertEqual([l.split('  ',1)[1] for l in lines],sorted([*files,'PACKAGE-MANIFEST.json']));self.assertEqual(lines[-1],sha(tree/'workflow.py')+'  workflow.py');self.assertTrue(sums.endswith(b'\n'))
        self.assertEqual((verify_package(tree)['status'],verify_package(tree)['files']),('PACKAGE_BYTES_VERIFIED',len(files)+1))
        self.assertEqual(write_package_manifest(tree,'2.0.0')['version'],'2.0.0');self.assertEqual(read_json(tree/'PACKAGE-MANIFEST.json')['version'],'2.0.0');self.assertEqual(verify_package(tree)['status'],'PACKAGE_BYTES_VERIFIED')
        (tree/'PACKAGE-MANIFEST.json').unlink()
        with self.assertRaisesRegex(GateError,'version'):write_package_manifest(tree)
    def test_generator_matches_shipped_layout(self):
        tree=self.root/'kit';skip={'.git','.claude','__pycache__','.venv'}
        for p in ROOT.rglob('*'):
            if p.is_file() and not skip&set(p.relative_to(ROOT).parts):write_bytes(tree/p.relative_to(ROOT),p.read_bytes())
        shipped=read_json(ROOT/'PACKAGE-MANIFEST.json');write_package_manifest(tree);m=read_json(tree/'PACKAGE-MANIFEST.json')
        self.assertEqual((list(m),m['version']),(list(shipped),shipped['version']));got={f['path']:f for f in m['files']}
        self.assertLessEqual({f['path'] for f in shipped['files']},set(got));self.assertEqual(got['LICENSE'],next(f for f in shipped['files'] if f['path']=='LICENSE'))
        for n in ['SHA256SUMS','.gitattributes','PACKAGE-MANIFEST.json']:self.assertNotIn(n,got)
        self.assertEqual(list(got),sorted(got));self.assertEqual(verify_package(tree)['status'],'PACKAGE_BYTES_VERIFIED')
    def test_cli_package_manifest_prints_counts(self):
        pkg=copy_kit(self.root/'pkg',manifest=False,checksums=False);script=pkg/'workflow.py'
        r=child(['package-manifest','--version','0.0.1'],self.root,cwd=self.root,script=script);self.assertEqual(r.returncode,0,r.stderr);out=out_json(r)
        self.assertEqual((out['version'],out['files'],out['checksums']),('0.0.1',len(install.kit_files()),len(install.kit_files())+1));self.assertTrue((pkg/'SHA256SUMS').is_file())
        r=child(['verify-package'],self.root,cwd=self.root,script=script);self.assertEqual(r.returncode,0,r.stderr);self.assertIn(b'PACKAGE_BYTES_VERIFIED',r.stdout)
        r=child(['package-manifest'],self.root,script=script,utf8=0);self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(out_json(r)['version'],'0.0.1')

class InspectWorkerWiring(unittest.TestCase):
    def test_cli_passes_projection_paths_to_inspect(self):
        import workflow
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve();repo=make_repo(root);b=bundle(repo);w=worker(root,repo);b['agents'].append(w);bp=root/'bundle.json';write_json(bp,b);seen=[]
            def fake(*a,**k):seen.append((a,k));return {'status':'DIFF_SCOPE_PASS'}
            def run(expect=0):
                with mock.patch.object(workers,'inspect',fake),mock.patch.object(sys,'argv',['workflow.py','--home',str(root),'inspect-worker',str(bp),'--worker','one']),mock.patch('sys.stdout',new=io.StringIO()):
                    self.assertEqual(workflow.main(),expect)
            run();self.assertEqual(seen[-1],((w['worktree'],w['fork_point_sha'],w['allowed_paths'],w['protected_paths']),{'projected':[]}))
            write_json(repo/'.ai/local/worker-runs/one.projection.json',{'schema':1,'worker_id':'one','bundle_digest':digest(b),'worktree':w['worktree'],'records':[{'id':'x','tree_hash':'0'*64,'paths':['.claude/skills/x','.agents/skills/x']}],'created_at':now()})
            run(1);self.assertEqual(seen[-1][1],{'projected':['.claude/skills/x','.agents/skills/x']}) # paths reach inspect; the recorded inputs do not exist, so the standalone entry fails closed (R02)
    def test_cli_inspect_worker_exempts_projected_inputs(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve();repo=init_repo(root,'single-primary-dispatch','claude');b=bundle(repo);w=worker(root,repo);b['agents'].append(w)
            v=availability(root,b['agents']);r=gates.approve(b,repo,repo/'.ai/local/approvals','Philip',digest(b)[:12],'consent');wt=Path(workers.prepare(repo,b,r,v,'one')['worktree'])
            for d in workers.PROJECTION_DIRS:write_bytes(wt/d/'x/SKILL.md',b'---\nname: x\n---\n') # git-ignored paths under protected patterns, both discovery roots
            bp=root/'bundle.json';write_json(bp,b)
            r1=child(['inspect-worker',bp,'--worker','one'],root);self.assertEqual(r1.returncode,1,r1.stderr);self.assertEqual(out_json(r1)['status'],'SCOPE_VIOLATION')
            write_json(repo/'.ai/local/worker-runs/one.projection.json',{'schema':1,'worker_id':'one','bundle_digest':digest(b),'worktree':str(wt),'records':[{'id':'x','tree_hash':tree_hash(wt/'.claude/skills/x'),'paths':['.claude/skills/x','.agents/skills/x']}],'created_at':now()})
            r2=child(['inspect-worker',bp,'--worker','one'],root);self.assertEqual(r2.returncode,0,r2.stderr);out=out_json(r2);self.assertEqual((out['status'],out['ignored_protected'],out['violations']),('DIFF_SCOPE_PASS',[],[]))

if __name__=='__main__':unittest.main()
