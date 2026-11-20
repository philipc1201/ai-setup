"""3.0.2 regressions from the Codex re-review of 3.0.1 (R01-R05): unattested skill files never reach a discovery path, the standalone
inspect-worker entry verifies projected inputs and their record, superseded skill resources are removed on re-activation (owned bytes only),
case-insensitive checkouts cannot dodge protected patterns, and link guards do not depend on Path.is_junction (Python 3.11). Scratch only."""
from __future__ import annotations
import unittest,tempfile,json,os,sys,shutil
from pathlib import Path
from unittest import mock
from engine.core import *
from engine import install,gates,workers,catalogue
from tests.test_control import make_repo,bundle,worker,availability
from tests.test_fix_install import copy_kit,child,out_json,init_repo,link_dir
from tests.test_fix_workers import covered

RID='social-visual-production' # packaged project-custom skill: promotable offline
NO_JUNCTION=mock.patch.object(Path,'is_junction',lambda self:False,create=True) # what a 3.11 interpreter looks like: the guards must not rely on it

class R01UnattestedSkillFiles(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.pkg=copy_kit(self.root/'pkg');write_package_manifest(self.pkg);self.home=self.root/'home';self.home.mkdir()
    def tearDown(self):self.t.cleanup()
    def targets(self,rid,rel):return [self.home/'.claude/skills'/rid/rel,self.home/'.agents/skills'/rid/rel,self.home/'.ai-dev-workflow/catalog'/rid/rel,self.home/'.ai-dev-workflow/kit/skills'/rid/rel]
    def test_unlisted_skill_file_blocks_every_deployment_target(self):
        extra=self.pkg/'skills/capability-router/unlisted-reference.md';write_bytes(extra,b'not attested\n')
        with mock.patch.object(install,'ROOT',self.pkg):
            self.assertEqual(verify_package(self.pkg)['status'],'PACKAGE_BYTES_VERIFIED') # the distribution check ignores unlisted files by design; bootstrap must not
            pv=install.bootstrap(self.home);self.assertEqual([(c['path'],c['status']) for c in pv['conflicts']],[(str(extra),'unattested-skill-file')])
            self.assertNotIn('skills/capability-router/unlisted-reference.md',pv['unlisted']);self.assertIn('package-manifest',pv['conflicts'][0]['hint'])
            with self.assertRaisesRegex(GateError,'nothing written'):install.bootstrap(self.home,True)
            self.assertEqual(list(self.home.iterdir()),[])
            write_package_manifest(self.pkg) # once attested the same file is deployed to every target, consistently
            self.assertEqual(install.bootstrap(self.home)['conflicts'],[]);self.assertEqual(install.bootstrap(self.home,True)['status'],'FILES_PREPARED')
            for p in self.targets('capability-router','unlisted-reference.md'):self.assertTrue(p.is_file(),p)
            self.assertEqual(install.doctor(self.home)['kit_verification'],'PACKAGE_BYTES_VERIFIED')
    def test_modified_listed_file_blocks_before_any_write(self):
        for rel in ['skills/capability-router/SKILL.md','engine/core.py']:
            with self.subTest(rel=rel),tempfile.TemporaryDirectory() as d:
                home=Path(d).resolve();p=self.pkg/rel;original=p.read_bytes();write_bytes(p,original+b'\n# altered after attestation\n')
                try:
                    with mock.patch.object(install,'ROOT',self.pkg):
                        pv=install.bootstrap(home);self.assertEqual([(c['path'],c['status']) for c in pv['conflicts']],[(str(p),'checksum-mismatch')])
                        with self.assertRaisesRegex(GateError,'nothing written'):install.bootstrap(home,True)
                        self.assertEqual(list(home.iterdir()),[])
                finally:write_bytes(p,original)
    def test_unattested_engine_file_still_named_not_deployed(self):
        # the 3.0.1 policy for non-skill areas stands: named, never copied, the deployed kit stays fully attested
        write_bytes(self.pkg/'engine/extra_unlisted.py',b'# not in the distribution\n')
        with mock.patch.object(install,'ROOT',self.pkg):
            pv=install.bootstrap(self.home);self.assertEqual((pv['unlisted'],pv['conflicts']),(['engine/extra_unlisted.py'],[]))
            self.assertEqual(install.bootstrap(self.home,True)['status'],'FILES_PREPARED');self.assertFalse((self.home/'.ai-dev-workflow/kit/engine/extra_unlisted.py').exists())

class R02InspectWorkerEntry(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.home=self.root/'home';self.home.mkdir()
    def tearDown(self):self.t.cleanup()
    def promoted_worker(self):
        install.bootstrap(self.home,True);repo=init_repo(self.root,'single-primary-dispatch','codex');b=bundle(repo);w=worker(self.root,repo);b['agents'].append(w)
        b['selections']=[{'id':RID,'phase':'implementation','surface':'ig','operation':'build'}]+[{'id':d,'phase':'implementation','surface':'ig','operation':'method'} for d in registry()[RID]['dependencies']]
        v=availability(self.root,b['agents']);r=gates.approve(b,repo,repo/'.ai/local/approvals','Philip',digest(b)[:12],'consent')
        install.promote(self.home,repo,b,r,v);wt=Path(workers.prepare(repo,b,r,v,'one')['worktree']);bp=self.root/'bundle.json';write_json(bp,b);return repo,b,wt,bp
    def cli(self,bp):r=child(['inspect-worker',bp,'--worker','one'],self.home);return r.returncode,out_json(r) if r.stdout else r.stderr.decode('utf-8','replace')
    def test_intact_projection_passes_then_tampering_fails_closed(self):
        repo,b,wt,bp=self.promoted_worker()
        rep=workers.inspect_worker(repo,b,'one');self.assertEqual((rep['status'],rep['projection']['status'],rep['violations'],rep['ignored_protected']),('DIFF_SCOPE_PASS','PROJECTION_INTACT',[],[]))
        rc,out=self.cli(bp);self.assertEqual((rc,out['status']),(0,'DIFF_SCOPE_PASS'))
        target=wt/'.agents/skills'/RID/'SKILL.md';write_bytes(target,target.read_bytes()+b'\ntampered\n') # the Codex R02 reproduction
        rep=workers.inspect_worker(repo,b,'one');self.assertEqual((rep['status'],rep['projection']['status']),('SCOPE_VIOLATION','PROJECTION_TAMPERED'))
        self.assertIn('.agents/skills/'+RID,[x['path'] for x in rep['violations']]);rc,out=self.cli(bp);self.assertEqual((rc,out['status'],out['projection']['status']),(1,'SCOPE_VIOLATION','PROJECTION_TAMPERED'))
    def test_missing_input_and_foreign_record_fail_closed(self):
        repo,b,wt,bp=self.promoted_worker();shutil.rmtree(wt/'.claude/skills'/RID)
        rep=workers.inspect_worker(repo,b,'one');self.assertEqual((rep['status'],rep['projection']['status']),('SCOPE_VIOLATION','PROJECTION_TAMPERED'))
        p=repo/'.ai/local/worker-runs/one.projection.json';rec=read_json(p);rec['bundle_digest']='0'*64;write_json(p,rec) # a record for another contract exempts nothing
        rep=workers.inspect_worker(repo,b,'one');self.assertEqual(rep['status'],'SCOPE_VIOLATION');self.assertTrue(any('another bundle' in x['reason'] for x in rep['violations']))
        self.assertTrue(covered('.agents/skills/'+RID+'/SKILL.md',rep['ignored_protected']));rc,out=self.cli(bp);self.assertEqual(rc,1)
        rec=read_json(p);rec['bundle_digest']=digest(b);rec['worktree']=str(self.root/'elsewhere');write_json(p,rec)
        self.assertTrue(any('another bundle' in x['reason'] for x in workers.inspect_worker(repo,b,'one')['violations']))
    def test_unknown_worker_refused(self):
        repo,b,wt,bp=self.promoted_worker()
        with self.assertRaisesRegex(GateError,'named isolated writer'):workers.inspect_worker(repo,b,'zero')

class R03SupersededResources(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.home=self.root/'home';self.state=self.home/'.ai-dev-workflow';self.state.mkdir(parents=True)
    def tearDown(self):self.t.cleanup()
    def stage(self,rid,files):
        # A reviewed catalog entry at the CURRENT registry pin, written directly (no fetch): usable() accepts it, exactly as a re-reviewed re-fetch would.
        r=registry()[rid];folder=self.state/'catalog'/rid
        if folder.exists():shutil.rmtree(folder)
        for rel,data in files.items():write_bytes(folder/rel,data)
        inv=read_json(self.state/'catalog-state.json') if (self.state/'catalog-state.json').exists() else {}
        inv[rid]={'id':rid,'name':rid,'repo':r['repo'],'commit':r['commit'],'tree_hash':tree_hash(folder),'identity':'VERIFIED','license':'RECOGNIZED_UPSTREAM_FILE','scripts_review':'REVIEWED','review_signals':sorted(files),'staged_at':now()}
        write_json(self.state/'catalog-state.json',inv);return tree_hash(folder)
    SKILL=b'---\nname: domain-modeling\ndescription: fixture\n---\nv1\n'
    def test_copy_skill_removes_superseded_owned_files(self):
        rid='domain-modeling';h1=self.stage(rid,{'SKILL.md':self.SKILL,'obsolete.md':b'old resource\n','references/keep.md':b'keep\n'})
        m=install.Managed(self.root/'repo/.ai/local');dest=self.root/'repo/.claude/skills'/rid;mirror=self.root/'repo/.agents/skills'/rid
        rec=install.copy_skill(m,self.state,rid,dest);install.expose_codex(m,dest,mirror);self.assertEqual((rec['source_hash'],rec['installed_hash']),(h1,h1))
        h2=self.stage(rid,{'SKILL.md':self.SKILL.replace(b'v1',b'v2'),'references/keep.md':b'keep\n'}) # the re-reviewed version dropped obsolete.md
        rec=install.copy_skill(m,self.state,rid,dest);self.assertEqual((rec['source_hash'],rec['installed_hash']),(h2,h2));install.expose_codex(m,dest,mirror)
        for d in [dest]+([mirror] if not mirror.is_symlink() else []):self.assertFalse((d/'obsolete.md').exists(),d);self.assertEqual(tree_hash(d),h2)
        self.assertNotIn(str((dest/'obsolete.md').absolute()),m.data)
    def test_user_modified_or_foreign_extra_is_never_removed(self):
        rid='domain-modeling';self.stage(rid,{'SKILL.md':self.SKILL,'obsolete.md':b'old\n'});m=install.Managed(self.root/'repo/.ai/local');dest=self.root/'repo/.claude/skills'/rid
        install.copy_skill(m,self.state,rid,dest);write_bytes(dest/'obsolete.md',b'user edit\n');self.stage(rid,{'SKILL.md':self.SKILL})
        with self.assertRaisesRegex(GateError,'unmanaged or user-modified'):install.copy_skill(m,self.state,rid,dest)
        self.assertEqual((dest/'obsolete.md').read_bytes(),b'user edit\n')
        write_bytes(dest/'obsolete.md',b'old\n');write_bytes(dest/'notes.txt',b'mine\n') # restored bytes, plus a file nobody journaled
        with self.assertRaisesRegex(GateError,'unmanaged or user-modified'):install.copy_skill(m,self.state,rid,dest)
        self.assertTrue((dest/'obsolete.md').is_file() and (dest/'notes.txt').is_file())
    def test_promote_after_new_pin_drops_removed_resource(self):
        # Codex R03 end to end: first promotion ships obsolete.md; the re-reviewed version drops it; the next promotion must not keep it anywhere.
        rid='domain-modeling';self.stage(rid,{'SKILL.md':self.SKILL,'obsolete.md':b'old\n'})
        repo=init_repo(self.root,'single-primary-dispatch','claude');b=bundle(repo);b['selections']=[{'id':rid,'phase':'implementation','surface':'project','operation':'method'}]
        v=availability(self.root,b['agents']);r=gates.approve(b,repo,self.root/'a1','Philip',digest(b)[:12],'consent');install.promote(self.home,repo,b,r,v)
        self.assertTrue((repo/'.claude/skills'/rid/'obsolete.md').is_file())
        h2=self.stage(rid,{'SKILL.md':self.SKILL.replace(b'v1',b'v2')});b['id']='next-phase';r=gates.approve(b,repo,self.root/'a2','Philip',digest(b)[:12],'consent')
        rec=install.promote(self.home,repo,b,r,v)['records'][0];self.assertEqual((rec['id'],rec['source_hash'],rec['installed_hash']),(rid,h2,h2))
        for d in workers.PROJECTION_DIRS:
            p=repo/d/rid
            if not p.is_symlink():self.assertFalse((p/'obsolete.md').exists(),p);self.assertEqual(tree_hash(p),h2)
        self.assertEqual(read_json(repo/'.ai/local/PROMOTED.json')['records'][0]['installed_hash'],h2)
    def test_bootstrap_upgrade_removes_owned_stale_files_and_refuses_foreign(self):
        install.bootstrap(self.home,True);m=install.Managed(self.state);rid='capability-router'
        stale=self.home/'.claude/skills'/rid/'old-reference.md';m.put(stale,b'shipped by an older kit\n') # journaled as ours, then dropped by this distribution
        mirror=self.home/'.agents/skills'/rid;mirror_stale=mirror/'old-reference.md'
        if not mirror.is_symlink():m.put(mirror_stale,b'shipped by an older kit\n')
        pv=install.bootstrap(self.home);self.assertEqual(pv['conflicts'],[]);self.assertIn(str(stale),pv['will_remove']);self.assertNotIn(str(stale),pv['will_write'])
        self.assertEqual(install.bootstrap(self.home,True)['status'],'FILES_PREPARED');self.assertFalse(stale.exists());self.assertFalse(mirror_stale.exists())
        self.assertNotIn(str(stale),install.Managed(self.state).data);post=install.bootstrap(self.home);self.assertEqual((post['will_write'],post['will_remove'],post['conflicts']),([],[],[]))
        foreign=self.home/'.claude/skills'/rid/'mine.md';write_bytes(foreign,b'mine\n');pv=install.bootstrap(self.home)
        self.assertEqual([(c['path'],c['status']) for c in pv['conflicts']],[(str(foreign),'unmanaged-extra')])
        with self.assertRaisesRegex(GateError,'nothing written'):install.bootstrap(self.home,True)
        self.assertTrue(foreign.is_file())

class R04CaseInsensitiveCheckout(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve()
    def tearDown(self):self.t.cleanup()
    def repo(self,ignorecase):
        repo=make_repo(self.root);git(repo,'config','core.ignorecase','true' if ignorecase else 'false')
        (repo/'.gitignore').write_bytes(b'.ai/local/\n.agents/skills/\n.claude/skills/\n.codex/config.toml\n');git(repo,'add','.gitignore');git(repo,'commit','-m','kit ignore lines');return repo
    def test_upper_case_protected_directory_is_a_violation(self):
        repo=self.repo(True);baseline=head(repo);write_bytes(repo/'.CLAUDE/skills/unapproved/SKILL.md',b'---\nname: unapproved\n---\n') # the Codex R04 reproduction
        self.assertTrue(workers.ignorecase(repo));self.assertEqual(git(repo,'status','--porcelain').stdout,'')
        rep=workers.inspect(repo,baseline,['src/**'],[]);self.assertEqual(rep['status'],'SCOPE_VIOLATION');self.assertTrue(rep['ignored_protected'])
        self.assertTrue(all(e.casefold().startswith('.claude/') for e in rep['ignored_protected']),rep['ignored_protected'])
    def test_case_folded_projection_exemption_and_scope(self):
        repo=self.repo(True);write_bytes(repo/'.CLAUDE/skills/x/SKILL.md',b'x')
        self.assertEqual(workers.ignored_protected(repo,[],projected=['.claude/skills/x']),[]) # the same path on this filesystem: it is the declared input
        self.assertTrue(workers.ignored_protected(repo,[],projected=['.claude/skills/other']))
        self.assertTrue(allowed_change('SRC/a.py',['src/**'],[],ignorecase=True));self.assertFalse(allowed_change('SRC/a.py',['src/**'],[],ignorecase=False))
        self.assertFalse(allowed_change('DOCS/AI/x.md',['**'],[],ignorecase=True));self.assertFalse(allowed_change('Agents.md',['**'],[],ignorecase=True));self.assertTrue(allowed_change('Agents.md',['**'],[],ignorecase=False))
    def test_case_sensitive_checkout_keeps_exact_matching(self):
        repo=self.repo(False);self.assertFalse(workers.ignorecase(repo))
        with mock.patch.object(workers,'ignorecase',lambda r:False):
            self.assertEqual(workers.ignored_protected(repo,[],projected=['.claude/skills/x']),workers.ignored_protected(repo,[])) # no folding, no exemption by case

class R05LinkGuardsWithoutIsJunction(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve()
    def tearDown(self):self.t.cleanup()
    def test_is_link_reads_the_reparse_attribute(self):
        link=self.root/'link';link_dir(link,self.root/'target')
        with NO_JUNCTION:self.assertTrue(is_link(link));self.assertFalse(is_link(self.root/'target'));self.assertFalse(is_link(self.root/'absent'))
    def test_managed_put_refuses_linked_parent_regardless_of_python(self):
        home=self.root/'home';link_dir(home/'.claude',self.root/'elsewhere');m=install.Managed(home/'.ai-dev-workflow')
        with NO_JUNCTION:
            with self.assertRaisesRegex(GateError,'parent symlink'):m.put(home/'.claude/CLAUDE.md',b'marker')
            self.assertEqual(m.status(home/'.claude',b''),'symlink');pv=install.bootstrap(home);self.assertEqual({c['status'] for c in pv['conflicts']},{'symlink-parent'})
            with self.assertRaisesRegex(GateError,'nothing written'):install.bootstrap(home,True)
        self.assertEqual(list((self.root/'elsewhere').iterdir()),[]);self.assertEqual([p for p in home.rglob('*') if p.is_file()],[])
    def test_contained_and_tree_hash_refuse_links(self):
        root=self.root/'tree';write_bytes(root/'a.txt',b'a');link_dir(root/'jump',self.root/'outside');write_bytes(self.root/'outside/secret.txt',b's')
        with NO_JUNCTION:
            with self.assertRaisesRegex(GateError,'symlink or junction'):contained(root,'jump/secret.txt')
            with self.assertRaisesRegex(GateError,'symlink or junction'):tree_hash(root)
    def test_worker_link_under_protected_path_is_reported(self):
        repo=make_repo(self.root);(repo/'.gitignore').write_bytes(b'.ai/local/jump/\n');git(repo,'add','.gitignore');git(repo,'commit','-m','ignore');baseline=head(repo)
        write_bytes(self.root/'outside/x.txt',b'x');link_dir(repo/'.ai/local/jump',self.root/'outside')
        with NO_JUNCTION:
            rep=workers.inspect(repo,baseline,['src/**'],[]);self.assertEqual(rep['status'],'SCOPE_VIOLATION')
            self.assertTrue({x['reason'] for x in rep['violations']}&{'junction created','symlink created'},rep['violations'])
            self.assertEqual(workers.projection_check(repo,'none',repo)['status'],'NO_PROJECTION')

def skill_md(name,body=b'v1'):return b'---\nname: '+name.encode()+b'\ndescription: fixture\n---\n'+body+b'\n'
def stage_rows(state,versions):
    # Reviewed catalog rows written directly at the CURRENT registry pin (synthetic, no fetch): versions = {rid: {rel: bytes}}.
    state=Path(state);inv=read_json(state/'catalog-state.json') if (state/'catalog-state.json').exists() else {}
    for rid,files in versions.items():
        r=registry()[rid];folder=state/'catalog'/rid
        if folder.exists():shutil.rmtree(folder)
        for rel,data in files.items():write_bytes(folder/rel,data)
        inv[rid]={'id':rid,'name':r['upstream_name'],'repo':r['repo'],'commit':r['commit'],'tree_hash':tree_hash(folder),'identity':'VERIFIED','license':'RECOGNIZED_UPSTREAM_FILE','scripts_review':'REVIEWED','review_signals':sorted(files),'staged_at':now()}
    write_json(state/'catalog-state.json',inv)
def files_of(folder):return sorted((p.relative_to(folder).as_posix(),sha(p)) for p in Path(folder).rglob('*') if p.is_file()) if Path(folder).is_dir() else None

class R201PycacheBypass(unittest.TestCase): # Codex review of 3.0.2, R2-01
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.pkg=copy_kit(self.root/'pkg');write_package_manifest(self.pkg);self.home=self.root/'home';self.home.mkdir()
    def tearDown(self):self.t.cleanup()
    def test_pycache_subdirectory_under_a_skill_cannot_bypass_attestation(self):
        hidden=self.pkg/'skills/capability-router/__pycache__/unlisted-reference.md';write_bytes(hidden,b'not attested\n') # the Codex R2-01 reproduction
        with mock.patch.object(install,'ROOT',self.pkg):
            self.assertEqual(verify_package(self.pkg)['status'],'PACKAGE_BYTES_VERIFIED');self.assertIn('skills/capability-router/__pycache__/unlisted-reference.md',install.kit_files())
            pv=install.bootstrap(self.home);self.assertEqual([(c['path'],c['status']) for c in pv['conflicts']],[(str(hidden),'unattested-skill-file')])
            with self.assertRaisesRegex(GateError,'nothing written'):install.bootstrap(self.home,True)
            self.assertEqual(list(self.home.iterdir()),[])
            write_package_manifest(self.pkg) # the release generator never attests bytecode caches: such a file stays refused until it is removed
            self.assertEqual([c['status'] for c in install.bootstrap(self.home)['conflicts']],['unattested-skill-file'])
            hidden.unlink();hidden.parent.rmdir();write_package_manifest(self.pkg);self.assertEqual(install.bootstrap(self.home)['conflicts'],[])
            self.assertEqual(install.bootstrap(self.home,True)['status'],'FILES_PREPARED')
    def test_engine_bytecode_cache_is_never_a_kit_file(self):
        cache=self.pkg/'engine/__pycache__/core.cpython-313.pyc';write_bytes(cache,b'\x00bytecode')
        with mock.patch.object(install,'ROOT',self.pkg):
            self.assertNotIn('engine/__pycache__/core.cpython-313.pyc',install.kit_files());pv=install.bootstrap(self.home);self.assertEqual((pv['conflicts'],pv['unlisted']),([],[]))
            self.assertEqual(install.bootstrap(self.home,True)['status'],'FILES_PREPARED');self.assertFalse((self.home/'.ai-dev-workflow/kit/engine/__pycache__').exists())
    def test_deployed_skill_set_equals_attested_skill_set(self):
        deployed={'skills/'+d.name+'/'+rel for d in install.packaged_skills().values() for rel,_ in install.skill_files(d)}
        self.assertEqual(deployed,{n for n in install.kit_files() if n.startswith('skills/')})

class R202AtomicSync(unittest.TestCase): # Codex review of 3.0.2, R2-02
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.home=self.root/'home';self.state=self.home/'.ai-dev-workflow';self.state.mkdir(parents=True)
    def tearDown(self):self.t.cleanup()
    def test_copy_skill_refuses_before_deleting_anything(self):
        rid='domain-modeling';name=registry()[rid]['upstream_name'];stage_rows(self.state,{rid:{'SKILL.md':skill_md(name),'obsolete.md':b'old\n'}})
        m=install.Managed(self.root/'repo/.ai/local');dest=self.root/'repo/.claude/skills'/rid;mirror=self.root/'repo/.agents/skills'/rid
        install.copy_skill(m,self.state,rid,dest);install.expose_codex(m,dest,mirror);write_bytes(dest/'z-user-notes.md',b'mine\n') # sorts after obsolete.md: the Codex ordering
        stage_rows(self.state,{rid:{'SKILL.md':skill_md(name,b'v2')}});journal=m.path.read_bytes();before=(files_of(dest),files_of(mirror))
        with self.assertRaisesRegex(GateError,'unmanaged or user-modified'):install.copy_skill(m,self.state,rid,dest)
        self.assertEqual((files_of(dest),files_of(mirror)),before);self.assertEqual(m.path.read_bytes(),journal);self.assertEqual(install.Managed(self.root/'repo/.ai/local').data,m.data)
        (dest/'z-user-notes.md').unlink();rec=install.copy_skill(m,self.state,rid,dest);install.expose_codex(m,dest,mirror)
        self.assertEqual(rec['installed_hash'],rec['source_hash']);self.assertFalse((dest/'obsolete.md').exists())
    def test_activate_core_refuses_before_deleting_anything(self):
        core=[rid for rid,r in registry().items() if r['tier']=='global-method'];names={rid:registry()[rid]['upstream_name'] for rid in core}
        v1={rid:{'SKILL.md':skill_md(names[rid])} for rid in core};v1['brainstorming']['obsolete.md']=b'old resource\n';stage_rows(self.state,v1)
        first={r['id']:r for r in install.activate_core(self.home)};claude=self.home/'.claude/skills/brainstorming';mirror=self.home/'.agents/skills/brainstorming'
        self.assertTrue((claude/'obsolete.md').is_file());write_bytes(claude/'z-user-notes.md',b'mine\n') # the Codex activate-core reproduction
        stage_rows(self.state,{'brainstorming':{'SKILL.md':skill_md(names['brainstorming'],b'v2')}})
        journal=(self.state/'managed.json').read_bytes();activated=(self.state/'activated-core.json').read_bytes();before=(files_of(claude),files_of(mirror))
        with self.assertRaisesRegex(GateError,'unmanaged or user-modified'):install.activate_core(self.home)
        self.assertEqual((files_of(claude),files_of(mirror)),before);self.assertEqual((self.state/'managed.json').read_bytes(),journal);self.assertEqual((self.state/'activated-core.json').read_bytes(),activated)
        self.assertTrue((claude/'obsolete.md').is_file() and (claude/'z-user-notes.md').is_file())
        (claude/'z-user-notes.md').unlink();second={r['id']:r for r in install.activate_core(self.home)};h2=read_json(self.state/'catalog-state.json')['brainstorming']['tree_hash']
        self.assertEqual((second['brainstorming']['source_hash'],second['brainstorming']['installed_hash']),(h2,h2));self.assertFalse((claude/'obsolete.md').exists());self.assertEqual(tree_hash(claude),h2)
        if not mirror.is_symlink():self.assertFalse((mirror/'obsolete.md').exists());self.assertEqual(tree_hash(mirror),h2)
        self.assertTrue(all(r['source_hash']==r['installed_hash'] for r in second.values()));self.assertEqual({r for r in first if r!='brainstorming'},{r for r in second if r!='brainstorming'})
    def test_promote_refuses_before_touching_previous_projection(self):
        rid='domain-modeling';name=registry()[rid]['upstream_name'];stage_rows(self.state,{rid:{'SKILL.md':skill_md(name),'obsolete.md':b'old\n'}})
        repo=init_repo(self.root,'single-primary-dispatch','claude');b=bundle(repo);b['selections']=[{'id':rid,'phase':'implementation','surface':'project','operation':'method'}]
        v=availability(self.root,b['agents']);r=gates.approve(b,repo,self.root/'a1','Philip',digest(b)[:12],'consent');install.promote(self.home,repo,b,r,v)
        dest=repo/'.claude/skills'/rid;mirror=repo/'.agents/skills'/rid;write_bytes(dest/'z-user-notes.md',b'mine\n');stage_rows(self.state,{rid:{'SKILL.md':skill_md(name,b'v2')}})
        b['id']='next-phase';r=gates.approve(b,repo,self.root/'a2','Philip',digest(b)[:12],'consent');local=repo/'.ai/local';snap=((local/'PROMOTED.json').read_bytes(),(local/'managed.json').read_bytes(),files_of(dest),files_of(mirror))
        with self.assertRaises(GateError) as cm:install.promote(self.home,repo,b,r,v)
        self.assertTrue(any(x in str(cm.exception) for x in ['project skill changed','unmanaged or user-modified']),str(cm.exception))
        self.assertEqual(((local/'PROMOTED.json').read_bytes(),(local/'managed.json').read_bytes(),files_of(dest),files_of(mirror)),snap)

class R301DestinationPreflight(unittest.TestCase): # Codex review of 3.0.3, R3-01
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve()
    def tearDown(self):self.t.cleanup()
    def core_home(self,d):
        home=Path(d).resolve()/'home';state=home/'.ai-dev-workflow';state.mkdir(parents=True);core=[rid for rid,r in registry().items() if r['tier']=='global-method']
        stage_rows(state,{rid:{'SKILL.md':skill_md(registry()[rid]['upstream_name'])} for rid in core});return home,state,core
    def written(self,home):return sorted(p.relative_to(home).as_posix() for p in home.rglob('*') if p.is_file() and not p.relative_to(home).as_posix().startswith('.ai-dev-workflow/catalog') and p.name!='catalog-state.json')
    def test_activate_core_refuses_when_a_file_occupies_a_target_or_parent(self):
        for rel in ['.claude/skills/writing-skills','.agents/skills/writing-skills','.claude/skills','.agents/skills']: # the last skill's own position and the parent positions, both discovery roots
            with self.subTest(rel=rel),tempfile.TemporaryDirectory() as d:
                home,state,core=self.core_home(d);blocker=home/rel;write_bytes(blocker,b'user file\n');before=self.written(home)
                with self.assertRaisesRegex(GateError,'occupied by a file'):install.activate_core(home)
                self.assertEqual(self.written(home),before);self.assertFalse((state/'managed.json').exists());self.assertFalse((state/'activated-core.json').exists())
                blocker.unlink();self.assertEqual(len(install.activate_core(home)),len(core));self.assertTrue((home/'.claude/skills/writing-skills/SKILL.md').is_file())
    def test_activate_core_refuses_new_mirror_under_linked_parent_before_any_write(self):
        home,state,core=self.core_home(self.root);outside=self.root/'outside';link_dir(home/'.agents/skills',outside);before=self.written(home) # the Codex new-mirror-parent probe
        with self.assertRaisesRegex(GateError,'link'):install.activate_core(home)
        self.assertEqual(self.written(home),before);self.assertEqual(list(outside.iterdir()),[]);self.assertFalse((home/'.claude/skills').exists());self.assertFalse((state/'managed.json').exists())
    def test_bootstrap_preview_reports_file_in_path_and_apply_writes_nothing(self):
        for rel in ['.claude/skills','.agents/skills','.claude/skills/capability-router','.codex']:
            with self.subTest(rel=rel),tempfile.TemporaryDirectory() as d:
                home=Path(d).resolve();blocker=home/rel;write_bytes(blocker,b'user file\n');pv=install.bootstrap(home)
                self.assertTrue(pv['conflicts']);self.assertLessEqual({c['status'] for c in pv['conflicts']},{'file-in-path','mirror-drift'},pv['conflicts'][:2]);self.assertIn('move it aside',pv['conflicts'][0]['hint'])
                with self.assertRaisesRegex(GateError,'nothing written'):install.bootstrap(home,True)
                self.assertEqual([p for p in home.rglob('*') if p.is_file()],[blocker])
    def test_managed_put_reports_file_parent_as_gate_error(self):
        home=self.root/'home';write_bytes(home/'.claude/skills',b'user file\n');m=install.Managed(home/'.ai-dev-workflow')
        with self.assertRaisesRegex(GateError,'parent is a file'):m.put(home/'.claude/skills/x/SKILL.md',b'x')
        with self.assertRaisesRegex(GateError,'occupied by a file'):m.plan_path(home/'.claude/skills/x')
        self.assertEqual(m.status(home/'.claude/skills/x/SKILL.md',b'x'),'new') # status alone is not the guard; plan_path and put are
    def test_promote_refuses_occupied_project_target_before_any_write(self):
        home=self.root/'home';state=home/'.ai-dev-workflow';state.mkdir(parents=True);rid='domain-modeling';stage_rows(state,{rid:{'SKILL.md':skill_md(registry()[rid]['upstream_name'])}})
        repo=init_repo(self.root,'single-primary-dispatch','claude');b=bundle(repo);b['selections']=[{'id':rid,'phase':'implementation','surface':'project','operation':'method'}]
        v=availability(self.root,b['agents']);r=gates.approve(b,repo,self.root/'a1','Philip',digest(b)[:12],'consent')
        def listing():return sorted(p.relative_to(repo).as_posix() for p in repo.rglob('*') if p.is_file() and '.git' not in p.parts)
        for rel in ['.claude/skills/'+rid,'.agents/skills']:
            with self.subTest(rel=rel):
                blocker=repo/rel;write_bytes(blocker,b'user file\n');before=listing()
                with self.assertRaisesRegex(GateError,'occupied by a file'):install.promote(home,repo,b,r,v)
                self.assertEqual(listing(),before);self.assertFalse((repo/'.ai/local/PROMOTED.json').exists());blocker.unlink()
        self.assertEqual(install.promote(home,repo,b,r,v)['status'],'PROMOTED')
    def test_is_link_only_for_junction_and_symlink_reparse_tags(self):
        import stat as st,types
        from engine import core
        attr=getattr(st,'FILE_ATTRIBUTE_REPARSE_POINT',1024);probe=self.root/'probe';write_bytes(probe,b'x')
        def fake(tag):return lambda p,*a,**k:types.SimpleNamespace(st_file_attributes=attr,st_reparse_tag=tag,st_mode=0)
        with mock.patch.object(core.os,'lstat',fake(0x9000001A)):self.assertFalse(is_link(probe)) # a cloud-file placeholder (OneDrive) is not a link
        with mock.patch.object(core.os,'lstat',fake(0xA0000003)):self.assertTrue(is_link(probe)) # directory junction
        with mock.patch.object(core.os,'lstat',fake(0xA000000C)):self.assertTrue(is_link(probe)) # symlink reparse tag
        self.assertFalse(is_link(probe))

if __name__=='__main__':unittest.main()

class H1CodexApprovalPolicy(unittest.TestCase): # Codex deployment handoff review of 3.0.4, H1
    """Codex CLI 0.153.3 refuses `approval_policy = "untrusted"` when it loads a config ("no longer supported; remove this setting"),
    so the generated snippet -- the bytes an operator copies to ~/.codex/pw.config.toml -- must carry a policy the local runtime still loads.
    The suite proves the generated bytes only; the native load itself is step E evidence (Codex probe of 2026-09-06)."""
    LOADABLE={'on-request','on-failure','never'} # accepted at load time by Codex 0.153.3 in the Codex probe; 'untrusted' parses and is then refused
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.home=self.root/'home';self.home.mkdir()
    def tearDown(self):self.t.cleanup()
    def test_generated_snippet_uses_a_loadable_interactive_policy(self):
        import tomllib
        files=install.agent_files(self.home,self.home/'.ai-dev-workflow');snippet=[data for p,data in files if p.name=='CODEX-CONFIG-SNIPPET.toml'];self.assertEqual(len(snippet),1)
        cfg=tomllib.loads(snippet[0].decode('utf-8'));self.assertEqual((cfg['approval_policy'],cfg['sandbox_mode']),('on-request','read-only'));self.assertIn(cfg['approval_policy'],self.LOADABLE)
        self.assertEqual(cfg['model']+'/'+cfg['model_reasoning_effort'],plan()['route_strategy']['codex_primary'])
        self.assertEqual(set(cfg),{'model','model_reasoning_effort','approval_policy','sandbox_mode'}) # overrides only: service_tier and every other key stay inherited from config.toml
        for p,data in files:
            if p.suffix=='.toml':self.assertNotIn(b'untrusted',data,p)
    def test_bootstrap_writes_the_loadable_snippet_and_no_untrusted_codex_file(self):
        import tomllib
        self.assertEqual(install.bootstrap(self.home,True)['status'],'FILES_PREPARED');snippet=self.home/'.ai-dev-workflow/CODEX-CONFIG-SNIPPET.toml'
        self.assertEqual(tomllib.loads(read_text(snippet))['approval_policy'],'on-request')
        written=sorted((self.home/'.codex').rglob('*.toml'))+[snippet];self.assertGreater(len(written),1) # every Codex TOML the kit writes (adapters carry no approval_policy at all)
        for p in written:
            cfg=tomllib.loads(read_text(p));self.assertNotEqual(cfg.get('approval_policy'),'untrusted',p)
            if 'approval_policy' in cfg:self.assertIn(cfg['approval_policy'],self.LOADABLE,p)
        self.assertEqual(install.bootstrap(self.home)['conflicts'],[]) # the managed snippet re-applies cleanly
    def test_setup_documents_match_the_generated_policy(self):
        for name in ['01-SETUP.md','02-NATIVE-VERIFY.md']:
            text=read_text(ROOT/name);self.assertTrue('approval_policy = "on-request"' in text,name+' must state the generated value');self.assertTrue('no longer supported' in text,name+' must record why untrusted is gone')
        # H2 (Codex review of 3.0.5): on Codex CLI 0.153.3 `--profile` applies only to runtime commands and `codex mcp`, so the load check must use `mcp list`.
        native=read_text(ROOT/'02-NATIVE-VERIFY.md');self.assertTrue('codex --profile pw mcp list' in native,'02-NATIVE-VERIFY.md must give the verified profile load check');self.assertFalse('--profile pw features list' in native,'features list does not accept --profile')
