"""Cluster C fix-release regressions: registry pin binding of staged sources (F07), curator review coverage (F08),
tool-profile tier/operation binding (F09) and aggregated hard-dependency messages (F10). Temp homes only; no network."""
from __future__ import annotations
import unittest,tempfile,subprocess,json,sys
from pathlib import Path
from unittest.mock import patch
from engine.core import *
from engine import catalogue,gates,install
from tests.test_control import make_repo,bundle,worker,availability

MIXED={'RUN.PY':b'print(1)\n','Setup.Sh':b'echo hi\n','scripts/review-package':b'#!/usr/bin/env bash\necho x\n','references/x.md':b'# reference\n','blob.bin':b'\x00\x01\x02\xff'}
REVISION=b'---\nname: brainstorming\ndescription: fixture\n---\nSecond upstream revision\n'

def source(root,skills,body='Fixture only'):
    # Fixture upstream checkout: skills/<id>/SKILL.md (+ files) and an MIT LICENSE, committed so head() is the fixture pin.
    Path(root).mkdir(parents=True,exist_ok=True);repo=make_repo(root)
    for rid,files in skills.items():
        name=registry().get(rid,{}).get('upstream_name',rid);folder=repo/'skills'/rid;folder.mkdir(parents=True)
        (folder/'SKILL.md').write_bytes(f'---\nname: {name}\ndescription: fixture\n---\n{body}\n'.encode('utf-8'))
        for rel,data in files.items():
            p=folder/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
    (repo/'LICENSE').write_bytes(b'MIT License\nfixture');git(repo,'add','.');git(repo,'commit','-m','source');return repo

def rec(rid,repo):
    base=registry().get(rid) or {'id':rid,'upstream_name':rid,'selected':True,'tier':'project-catalog','repo':'fixture','source_status':'NOT_FETCHED','dependencies':[]}
    return dict(base,commit=head(repo),path_hint='skills/'+rid)

def repin(r):return patch.object(catalogue,'registry',return_value=dict(registry(),**{r['id']:r})) # registry as if re-pinned to the fixture commit

def proof(root,row,read_files):
    p=Path(root)/(row['id']+'-'+row['tree_hash'][:12]+'.json');write_json(p,{'id':row['id'],'tree_hash':row['tree_hash'],'decision':'approve','reviewer':'Curator','dependencies_reviewed':True,'read_files':read_files});return str(p)

def review(state,root,row,read_files=None):
    catalogue.review_scripts(state,row['id'],'Curator',proof(root,row,row['review_signals'] if read_files is None else read_files));return read_json(Path(state)/'catalog-state.json')[row['id']]

def cli(home,*args):
    # Documented invocation; the child inherits the caller's environment, so the -X utf8=0 run drives it in locale mode.
    r=subprocess.run([sys.executable,str(ROOT/'workflow.py'),'--home',str(home),*[str(a) for a in args]],cwd=str(ROOT),capture_output=True,timeout=600)
    err=[x for x in r.stderr.decode('utf-8').splitlines() if x.strip()]
    return r.returncode,json.loads(err[-1]) if err else {}

def move_upstream(repo):
    (repo/'skills/brainstorming/SKILL.md').write_bytes(REVISION);git(repo,'add','.');git(repo,'commit','-m','upstream moved');return rec('brainstorming',repo)

class CatalogueFixes(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name);self.home=self.root/'home';self.state=self.home/'.ai-dev-workflow'
    def tearDown(self):self.t.cleanup()
    def stage(self,rid,files=None,body='Fixture only',sub='src'):
        repo=source(self.root/sub,{rid:files or {}},body);r=rec(rid,repo);return repo,r,catalogue.stage_from_checkout(self.state,r,repo)
    def inventory(self,rid):return read_json(self.state/'catalog-state.json')[rid]
    # F07: a staged copy is only usable while it matches the CURRENT registry pin.
    def test_usable_rejects_registry_pin_drift(self):
        repo,r,row=self.stage('brainstorming');row=review(self.state,self.root,row)
        self.assertNotEqual(row['commit'],registry()['brainstorming']['commit']);self.assertEqual(row['scripts_review'],'REVIEWED')
        with self.assertRaises(GateError) as cm:catalogue.usable(self.state,'brainstorming')
        self.assertIn('registry pin',str(cm.exception))
    def test_usable_accepts_matching_pin_and_packaged_rows(self):
        r=registry()['brainstorming'];folder=self.state/'catalog/brainstorming';folder.mkdir(parents=True)
        (folder/'SKILL.md').write_bytes(b'---\nname: brainstorming\ndescription: fixture\n---\nFixture only\n')
        write_json(self.state/'catalog-state.json',{'brainstorming':{'id':'brainstorming','name':'brainstorming','repo':r['repo'],'commit':r['commit'],'tree_hash':tree_hash(folder),'identity':'VERIFIED','scripts_review':'REVIEWED','review_signals':['SKILL.md']}})
        self.assertEqual(catalogue.usable(self.state,'brainstorming')[1]['commit'],r['commit']);self.assertEqual(catalogue.pin_status(self.state,'brainstorming'),'MATCH')
        install.stage_custom(self.state);self.assertEqual(catalogue.usable(self.state,'capability-router')[1]['scripts_review'],'PACKAGE_REVIEWED')
        self.assertEqual(catalogue.pin_status(self.state,'capability-router'),'MATCH')
    def test_pin_change_restages_untampered_copy_as_pending(self):
        repo,r1,row1=self.stage('brainstorming');row1=review(self.state,self.root,row1);old=proof(self.root,row1,row1['review_signals']);r2=move_upstream(repo)
        self.assertNotEqual(r1['commit'],r2['commit']);aside=self.state/'catalog/.brainstorming.superseded'
        with repin(r2):
            row2=catalogue.stage_from_checkout(self.state,r2,repo)
            self.assertEqual((row2['commit'],row2['scripts_review'],row2['tree_hash']),(r2['commit'],'PENDING',tree_hash(self.state/'catalog/brainstorming')))
            self.assertNotIn('reviewed_by',row2);self.assertNotIn('review_evidence',row2);self.assertFalse(aside.exists());self.assertEqual(self.inventory('brainstorming'),row2)
            with self.assertRaises(GateError) as cm:catalogue.review_scripts(self.state,'brainstorming','Curator',old)
            self.assertIn('bind exact staged hash',str(cm.exception))
            row2=review(self.state,self.root,row2);folder,row=catalogue.usable(self.state,'brainstorming');self.assertEqual(row['commit'],r2['commit'])
            again=catalogue.stage_from_checkout(self.state,r2,repo);self.assertEqual(again,row2);self.assertEqual((again['scripts_review'],again['reviewed_by']),('REVIEWED','Curator'))
        self.assertEqual(catalogue.pin_status(self.state,'brainstorming'),'PIN_DRIFT') # the shipped registry still pins the real upstream commit
    def test_same_pin_restage_keeps_review(self):
        repo,r,row=self.stage('brainstorming');row=review(self.state,self.root,row);again=catalogue.stage_from_checkout(self.state,r,repo)
        self.assertEqual(again,row);self.assertEqual((again['scripts_review'],again['reviewed_by']),('REVIEWED','Curator'));self.assertEqual(again,self.inventory('brainstorming'))
    def test_tampered_stale_stage_refused(self):
        repo,r1,row1=self.stage('brainstorming');staged=self.state/'catalog/brainstorming/SKILL.md';staged.write_bytes(staged.read_bytes()+b'\nlocal edit\n');r2=move_upstream(repo)
        with self.assertRaises(GateError) as cm:catalogue.stage_from_checkout(self.state,r2,repo)
        self.assertIn('existing catalog drift',str(cm.exception));self.assertIn(b'local edit',staged.read_bytes())
        self.assertFalse((self.state/'catalog/.brainstorming.superseded').exists());self.assertEqual(self.inventory('brainstorming'),row1)
    def test_superseded_stage_replace_failure_is_gate_error(self):
        repo,r1,row1=self.stage('brainstorming');aside=self.state/'catalog/.brainstorming.superseded';aside.mkdir();(aside/'leftover').write_bytes(b'x');r2=move_upstream(repo)
        with self.assertRaises(GateError) as cm:catalogue.stage_from_checkout(self.state,r2,repo)
        self.assertIn('remove manually',str(cm.exception));self.assertIn(str(aside),str(cm.exception))
        self.assertEqual(self.inventory('brainstorming'),row1);self.assertEqual(tree_hash(self.state/'catalog/brainstorming'),row1['tree_hash'])
    def test_superseded_cleanup_failure_reports_after_fresh_row(self):
        repo,r1,row1=self.stage('brainstorming');r2=move_upstream(repo);aside=self.state/'catalog/.brainstorming.superseded'
        with patch.object(catalogue.shutil,'rmtree',side_effect=PermissionError('locked')),self.assertRaises(GateError) as cm:catalogue.stage_from_checkout(self.state,r2,repo)
        self.assertIn('remove manually',str(cm.exception));self.assertIn(str(aside),str(cm.exception));self.assertEqual(tree_hash(aside),row1['tree_hash'])
        row=self.inventory('brainstorming');self.assertEqual((row['commit'],row['scripts_review']),(r2['commit'],'PENDING'));self.assertEqual(tree_hash(self.state/'catalog/brainstorming'),row['tree_hash'])
    def test_index_reports_pin_drift(self):
        self.assertEqual(catalogue.pin_status(self.state,'brainstorming'),'NOT_STAGED');repo,r,row=self.stage('brainstorming');lines=catalogue.index(self.state)
        self.assertEqual(catalogue.pin_status(self.state,'brainstorming'),'PIN_DRIFT')
        self.assertTrue(any(x.startswith('- `brainstorming` | global-method | PIN_DRIFT |') for x in lines));self.assertIn('PIN_DRIFT',read_text(self.state/'CATALOG-INDEX.md'))
        with repin(r):
            self.assertEqual(catalogue.pin_status(self.state,'brainstorming'),'MATCH');self.assertTrue(any(x.startswith('- `brainstorming` | global-method | VERIFIED |') for x in catalogue.index(self.state)))
        with self.assertRaises(GateError):catalogue.pin_status(self.state,'made-up')
    def test_cli_activate_core_blocks_on_pin_drift(self):
        core=[x for x,r in registry().items() if r['tier']=='global-method'];repo=source(self.root/'src',{x:{} for x in core})
        for x in core:review(self.state,self.root,catalogue.stage_from_checkout(self.state,rec(x,repo),repo))
        code,out=cli(self.home,'activate-core');self.assertEqual(code,2,out);self.assertEqual(out['status'],'BLOCKED');self.assertIn('registry pin',out['error'])
        self.assertFalse(any((self.home/'.claude/skills'/x).exists() for x in core));self.assertFalse((self.state/'activated-core.json').exists())
    def test_promote_blocks_on_pin_drift(self):
        repo,r,row=self.stage('domain-modeling');review(self.state,self.root,row);(self.root/'proj').mkdir();proj=make_repo(self.root/'proj');b=bundle(proj)
        b['selections']=[{'id':'domain-modeling','phase':'implementation','surface':'project','operation':'method'}]
        v=availability(self.root,b['agents']);receipt=gates.approve(b,proj,self.root/'approvals','Philip',digest(b)[:12],'consent')
        with self.assertRaises(GateError) as cm:install.promote(self.home,proj,b,receipt,v)
        self.assertIn('registry pin',str(cm.exception));self.assertFalse((proj/'.claude/skills/domain-modeling').exists());self.assertFalse((proj/'.ai/local/PROMOTED.json').exists())
    # F08: the curator report must name every staged file exactly (POSIX paths), never fewer, never invented.
    def test_review_requires_every_staged_file(self):
        repo,r,row=self.stage('mock-cov',MIXED);expected=sorted(['SKILL.md',*MIXED]);self.assertEqual(row['review_signals'],expected)
        self.assertTrue((self.state/'catalog/mock-cov/_UPSTREAM_LICENSES/0-LICENSE').is_file())
        with self.assertRaises(GateError) as cm:review(self.state,self.root,row,['SKILL.md'])
        for name in MIXED:self.assertIn(name,str(cm.exception))
        self.assertEqual(self.inventory('mock-cov')['scripts_review'],'PENDING');self.assertEqual(review(self.state,self.root,row)['scripts_review'],'REVIEWED')
    def test_review_rejects_fabricated_path(self):
        repo,r,row=self.stage('mock-fab',{'run.py':b'print(1)\n'})
        with self.assertRaises(GateError) as cm:review(self.state,self.root,row,['SKILL.md','run.py','does-not-exist.py'])
        self.assertIn('unknown',str(cm.exception));self.assertIn('does-not-exist.py',str(cm.exception));self.assertEqual(self.inventory('mock-fab')['scripts_review'],'PENDING')
    def test_review_rejects_non_string_entry(self):
        repo,r,row=self.stage('mock-type',{'run.py':b'print(1)\n'})
        with self.assertRaises(GateError):review(self.state,self.root,row,['SKILL.md',{'path':'run.py'}])
        with self.assertRaises(GateError):review(self.state,self.root,row,'SKILL.md run.py')
    def test_review_rejects_backslash_path(self):
        repo,r,row=self.stage('mock-sep',{'references/x.md':b'# reference\n'})
        with self.assertRaises(GateError) as cm:review(self.state,self.root,row,['SKILL.md','references\\x.md'])
        self.assertIn('POSIX',str(cm.exception));self.assertEqual(self.inventory('mock-sep')['scripts_review'],'PENDING')
    def test_review_tolerates_license_notice_entry(self):
        repo,r,row=self.stage('mock-lic',{'run.py':b'print(1)\n'})
        self.assertEqual(review(self.state,self.root,row,['SKILL.md','run.py','_UPSTREAM_LICENSES/0-LICENSE'])['scripts_review'],'REVIEWED')
    def test_upstream_reserved_notice_directory_refused(self):
        repo=source(self.root/'src',{'mock-res':{'_UPSTREAM_LICENSES/evil.py':b'print(1)\n'}})
        with self.assertRaises(GateError) as cm:catalogue.stage_from_checkout(self.state,rec('mock-res',repo),repo)
        self.assertIn('_UPSTREAM_LICENSES',str(cm.exception));self.assertFalse((self.state/'catalog').exists());self.assertFalse((self.state/'catalog-state.json').exists())
    def test_external_references_recorded(self):
        repo,r,row=self.stage('mock-ref',{'notes.txt':b'see ../shared/lib.py again\n','bin.dat':b'\x00../binary/only'},body='Run ../shared/lib.py before starting')
        self.assertEqual(row['external_references'],['../shared/lib.py']);self.assertEqual(self.inventory('mock-ref')['external_references'],['../shared/lib.py'])
        self.assertEqual(self.stage('mock-plain',sub='src2')[2]['external_references'],[])
    def test_mutation_after_review_refused(self):
        repo,r,row=self.stage('domain-modeling',{'helper.cmd':b'@echo off\n'});review(self.state,self.root,row)
        with repin(r):
            catalogue.usable(self.state,'domain-modeling');p=self.state/'catalog/domain-modeling/helper.cmd';p.write_bytes(p.read_bytes()+b'rem changed\n')
            with self.assertRaises(GateError) as cm:catalogue.usable(self.state,'domain-modeling')
            self.assertIn('hash',str(cm.exception))
            with self.assertRaises(GateError) as cm:catalogue.stage_from_checkout(self.state,r,repo)
            self.assertIn('drift',str(cm.exception))
    def test_skill_and_script_report_still_passes(self):
        repo,r,row=self.stage('mock-test',{'run.py':b'print("fixture")\n'});self.assertEqual(row['review_signals'],['SKILL.md','run.py'])
        self.assertEqual(review(self.state,self.root,row,['SKILL.md','run.py'])['scripts_review'],'REVIEWED')

class GateFixes(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name);self.repo=make_repo(self.root);self.b=bundle(self.repo)
    def tearDown(self):self.t.cleanup()
    def select(self,*ids,op='method',surface='project',phase='implementation'):self.b['selections']+=[{'id':i,'phase':phase,'surface':surface,'operation':op} for i in ids]
    def blocked(self,*parts):
        with self.assertRaises(GateError) as cm:gates.validate(self.b)
        for x in parts:self.assertIn(x,str(cm.exception))
        return str(cm.exception)
    # F09: the tool-profile operation and the project-tool-profile tier imply each other, in every phase of the bundle.
    def test_tool_profile_operation_bound_to_tier(self):
        self.select('security-scanner-profile',op='build');self.assertEqual(self.blocked(),'project-tool-profile records must use operation tool-profile: security-scanner-profile')
        self.b['selections']=[];self.select('brainstorming',op='tool-profile');self.assertEqual(self.blocked(),'tool-profile operation is reserved for project-tool-profile records: brainstorming')
        self.b['selections']=[];self.select('security-scanner-profile',op='tool-profile');self.assertEqual(gates.validate(self.b)['status'],'VALID_DRAFT')
        self.b['selections']=[];self.select('security-scanner-profile',op='build',phase='review');self.blocked('security-scanner-profile')
    # F10: hard dependencies are unchanged; every missing one is named in a single message.
    def test_hard_dependencies_unchanged(self):
        self.select('grill-me');self.assertEqual(self.blocked(),'missing approved dependencies for grill-me: grilling')
        self.b['selections']=[];self.select('grill-with-docs');self.assertEqual(self.blocked(),'missing approved dependencies for grill-with-docs: grilling, domain-modeling')
        self.b['selections']=[];self.select('grill-with-docs','grilling');self.assertEqual(self.blocked(),'missing approved dependencies for grill-with-docs: domain-modeling')
        self.b['selections']=[];self.select('grill-me','grilling');self.assertEqual(gates.validate(self.b)['status'],'VALID_DRAFT')
        self.b['selections']=[];self.select('grill-with-docs','grilling','domain-modeling');self.assertEqual(gates.validate(self.b)['active_ids'],['domain-modeling','grill-with-docs','grilling'])
    def test_router_alone_names_all_leaves_once(self):
        leaves=registry()['web-quality-audit']['dependencies'];self.assertEqual(len(leaves),5);self.select('web-quality-audit')
        self.assertEqual(self.blocked(),'missing approved dependencies for web-quality-audit: '+', '.join(leaves))
        self.select(*leaves,phase='review');self.assertEqual(self.blocked(),'missing approved dependencies for web-quality-audit: '+', '.join(leaves)) # a later phase never satisfies
        self.b['selections']=[];self.select('web-quality-audit',*leaves);self.assertEqual(gates.validate(self.b)['active_ids'],sorted(['web-quality-audit',*leaves]))
    def test_leaf_bundles_valid(self):
        self.select('accessibility');self.assertEqual(gates.validate(self.b)['active_ids'],['accessibility'])
        self.b['selections']=[];self.select('performance','seo');self.assertEqual(gates.validate(self.b)['active_ids'],['performance','seo'])
    def test_cross_surface_dependency_satisfaction_unchanged(self):
        self.select('grill-me',surface='project');self.select('grilling',surface='web');self.assertEqual(gates.validate(self.b)['status'],'VALID_DRAFT')
        self.b['selections']=[];self.select('web-quality-audit',surface='web');self.select(*registry()['web-quality-audit']['dependencies'],surface='admin');self.assertEqual(gates.validate(self.b)['status'],'VALID_DRAFT')
    def test_cli_validate_blocked_names_missing_ids(self):
        self.select('web-quality-audit');path=self.root/'bundle.json';write_json(path,self.b);home=self.root/'home';home.mkdir()
        code,out=cli(home,'validate',path);self.assertEqual(code,2,out);self.assertEqual(out['status'],'BLOCKED')
        for leaf in registry()['web-quality-audit']['dependencies']:self.assertIn(leaf,out['error'])

if __name__=='__main__':unittest.main()
