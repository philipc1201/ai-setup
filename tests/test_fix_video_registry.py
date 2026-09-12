"""3.2.0 (2026-09-12): the Ignite Marketing video entries and the three engine additions they need. Philip's decisions of 2026-09-11.
(1) Registry: reels-cut is a PROJECT-RESIDENT skill (source_status PROJECT_SOURCE, lives in its own repository) - promote and
projection_preflight leave it alone and method_inputs hands the worker its path inside the worktree; the six student-kit /
hyperframes records are ordinary project-catalog; four reference-only records are excluded; higgsfield is a hosted platform
capability that hard-depends on asset-rights-register; video-render-profile is a tool profile.
(2) notice_files: an upstream notice outside the LICENSE walk (student-kit licenses/PIPELINE-USE-PERMISSION.txt) travels into
_UPSTREAM_LICENSES/ at staging.
(3) Hosted-generation gate: client-confidential input never reaches a hosted generation service without Philip's recorded say-so.
Scratch homes and fixture repositories only; no network; no model call."""
from __future__ import annotations
import unittest,tempfile,copy,json
from pathlib import Path
from engine.core import *
from engine import catalogue,gates,install,workers
from tests.test_control import make_repo,bundle,worker,availability
from tests.test_fix_catalogue_gates import source,rec,repin
from tests.test_fix_install import init_repo

STUDENT='https://github.com/nateherkai/hyperframes-student-kit';STUDENT_SHA='b1afdb1dcbcad39dd27638ea699f132fe44ce6df'
OFFICIAL='https://github.com/heygen-com/hyperframes';OFFICIAL_SHA='ea7e1dbd0bd2afb77370b946461c4ea16afdb387'
PIPELINE='licenses/PIPELINE-USE-PERMISSION.txt'
RESIDENT='reels-cut';PACKAGED='social-visual-production'

def select(b,*ids,phase='implementation',op='method'):
    for rid in ids:b['selections'].append({'id':rid,'phase':phase,'surface':'reel','operation':op})

class Registry(unittest.TestCase):
    def test_record_count_and_video_records(self):
        r=registry();self.assertEqual(len(r),107)
        x=r[RESIDENT];self.assertEqual((x['tier'],x['selected'],x['source_status'],x['path_hint'],x['upstream_name'],x['promote_allowed']),('project-custom',True,'PROJECT_SOURCE','reels-cut','reels-cut',False))
        self.assertTrue(x['repo'].endswith('/ignite-marketing'))
        for rid in ['cut-silences','cut-mistakes','short-form-edit']:
            x=r[rid];self.assertEqual((x['tier'],x['selected'],x['repo'],x['commit'],x['path_hint'],x['upstream_name'],x['source_status']),('project-catalog',True,STUDENT,STUDENT_SHA,'.agents/skills/'+rid,rid,'NOT_FETCHED'))
            self.assertIn(PIPELINE,x['notice_files']);self.assertIn('THIRD_PARTY_NOTICES.md',x['notice_files']);self.assertFalse(x['license_verified'])
        for rid in ['hyperframes-core','hyperframes-cli','talking-head-recut']:
            x=r[rid];self.assertEqual((x['tier'],x['selected'],x['repo'],x['commit'],x['path_hint'],x['upstream_name'],x['source_status']),('project-catalog',True,OFFICIAL,OFFICIAL_SHA,'skills/'+rid,rid,'NOT_FETCHED'))
            self.assertIn('HYPERFRAMES_NO_TELEMETRY=1',x['notes'])
        self.assertEqual((r['hyperframes-cli']['dependencies'],r['talking-head-recut']['dependencies'],r['hyperframes-core']['dependencies']),(['hyperframes-core'],['hyperframes-cli'],[]))
        self.assertIn('54',r['short-form-edit']['notes']);self.assertIn('CJK',r['cut-mistakes']['notes'])
        for rid,repo,commit in [('embedded-captions',OFFICIAL,OFFICIAL_SHA),('media-use',OFFICIAL,OFFICIAL_SHA),('hyperframes-video-beats',STUDENT,STUDENT_SHA),('edit-video',STUDENT,STUDENT_SHA)]:
            x=r[rid];self.assertEqual((x['tier'],x['selected'],x['kind'],x['repo'],x['commit']),('excluded',False,'reference-only-skill',repo,commit))
        x=r['higgsfield'];self.assertEqual((x['tier'],x['kind'],x['selected'],x['dependencies'],x['hosted_generation'],x['source_status']),('platform-capability','platform-capability',True,['asset-rights-register'],True,'NOT_APPLICABLE'))
        for token in ['@higgsfield/cli 1.1.20','LEAVE THE MACHINE','prompt','licence','client-confidential','hosted_generation_consent']:self.assertIn(token,x['notes']+x['path_hint'])
        x=r['video-render-profile'];self.assertEqual((x['tier'],x['kind'],x['selected'],x['source_status']),('project-tool-profile','project-generated-profile',True,'NOT_APPLICABLE'))
        self.assertIn('/Scripts/python.exe -m reelscut all --plan reels/<slug>/edit-plan.json',x['notes']);self.assertIn('-m pytest -v',x['notes']) # 3.2.2: the interpreter is now shown as an absolute-path placeholder
        self.assertTrue(all('mythos' not in (v if isinstance(v,str) else '').lower() for x in r.values() for v in x.values()))
    def test_reference_only_and_hosted_dependency_in_validate(self):
        with tempfile.TemporaryDirectory() as d:
            repo=make_repo(d);b=bundle(repo);select(b,'embedded-captions')
            with self.assertRaises(GateError) as cm:gates.validate(b)
            self.assertIn('unknown / excluded skill: embedded-captions',str(cm.exception))
            b['selections']=[];select(b,'higgsfield')
            with self.assertRaises(GateError) as cm:gates.validate(b)
            self.assertEqual(str(cm.exception),'missing approved dependencies for higgsfield: asset-rights-register')
            b['selections']=[];select(b,'higgsfield');select(b,'asset-rights-register',op='tool-profile');select(b,'video-render-profile',op='tool-profile');select(b,RESIDENT,op='build')
            self.assertEqual(gates.validate(b)['active_ids'],['asset-rights-register','higgsfield','reels-cut','video-render-profile'])

class HostedGenerationGate(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name);self.repo=make_repo(self.root);self.b=bundle(self.repo);self.v=availability(self.root,self.b['agents'])
    def tearDown(self):self.t.cleanup()
    def hosted(self,classification):
        b=copy.deepcopy(self.b);b['data_policy']['classification']=classification;select(b,'higgsfield');select(b,'asset-rights-register',op='tool-profile');return b
    def test_client_confidential_needs_recorded_say_so(self):
        b=self.hosted('client-confidential');self.assertEqual(gates.validate(b)['status'],'VALID_DRAFT') # a draft may be discussed; execution is what the gate holds
        with self.assertRaises(GateError) as cm:gates.validate(b,True,self.v)
        self.assertIn('hosted generation',str(cm.exception));self.assertIn('higgsfield',str(cm.exception));self.assertIn('hosted_generation_consent',str(cm.exception))
        b['data_policy']['hosted_generation_consent']={'higgsfield':''}
        with self.assertRaises(GateError):gates.validate(b,True,self.v)
        b['data_policy']['hosted_generation_consent']={'higgsfield':'Philip, chat 2026-09-12: this client signed off on Higgsfield B-roll'}
        self.assertEqual(gates.validate(b,True,self.v)['status'],'AUTHORIZED_SCHEMA')
    def test_internal_and_public_input_pass_without_consent_and_non_hosted_bundles_unaffected(self):
        for c in ['internal','public']:self.assertEqual(gates.validate(self.hosted(c),True,self.v)['status'],'AUTHORIZED_SCHEMA')
        b=copy.deepcopy(self.b);b['data_policy']['classification']='client-confidential';select(b,'capability-router')
        self.assertEqual(gates.validate(b,True,self.v)['status'],'AUTHORIZED_SCHEMA')
        b=self.hosted('client-confidential');b['selections']=[dict(s,phase='review') for s in b['selections']] # not active in this phase
        self.assertEqual(gates.validate(b,True,self.v)['status'],'AUTHORIZED_SCHEMA')

class ProjectResident(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();install.bootstrap(self.root,True)
        self.repo=init_repo(self.root,'single-primary-dispatch','claude')
        (self.repo/'reels-cut').mkdir();(self.repo/'reels-cut/SKILL.md').write_bytes(b'---\nname: reels-cut\ndescription: fixture\n---\nProject-resident fixture\n')
        git(self.repo,'add','.');git(self.repo,'commit','-m','resident skill');self.b=bundle(self.repo)
        select(self.b,RESIDENT,op='build');select(self.b,PACKAGED,op='build');select(self.b,*registry()[PACKAGED]['dependencies'])
        self.b['agents'].append(worker(self.root,self.repo));self.a=self.b['agents'][1]
    def tearDown(self):self.t.cleanup()
    def approve(self,b):
        v=availability(self.root,b['agents']);r=gates.approve(b,self.repo,self.repo/'.ai/local/approvals','Philip',digest(b)[:12],'consent-fixture');return r,v
    def test_promote_leaves_resident_skill_in_place_and_says_so(self):
        r,v=self.approve(self.b);out=install.promote(self.root,self.repo,self.b,r,v)
        self.assertEqual((out['status'],[x['id'] for x in out['records']]),('PROMOTED',[PACKAGED]))
        row=next(x for x in out['not_materialised'] if x['id']==RESIDENT)
        self.assertEqual((row['tier'],row['status'],sorted(row)),('project-custom','NOT_MATERIALISED',['id','note','status','tier']))
        self.assertIn('reels-cut/SKILL.md',row['note']);self.assertIn('base_sha',row['note'])
        self.assertFalse((self.repo/'.claude/skills'/RESIDENT).exists());self.assertTrue(clean(self.repo))
        self.assertEqual([x['id'] for x in workers.projection_preflight(self.repo,self.b)],[PACKAGED]) # dispatch preflight agrees with promote
        p=read_json(self.repo/'.ai/local/PROMOTED.json');self.assertIn(RESIDENT,p['active_ids']);self.assertEqual([x['id'] for x in p['records']],[PACKAGED])
    def test_method_inputs_name_the_resident_path_inside_the_worktree(self):
        m=workers.method_inputs(self.b,self.a,self.root);ids=[x['id'] for x in m]
        self.assertIn(RESIDENT,ids);self.assertNotIn(PACKAGED,ids) # packaged project skills are projected, not method inputs
        row=next(x for x in m if x['id']==RESIDENT)
        self.assertEqual((row['path'],row['operation'],row['installed'],row['source']),(str(Path(self.a['worktree'])/'reels-cut/SKILL.md'),'build',True,'project-resident'))
        prompt=workers.worker_prompt(self.b,self.a,[],m);self.assertIn(json.dumps(row['path']),prompt);self.assertIn('project-resident',prompt)
    def test_resident_path_absent_at_base_sha_is_reported_not_invented(self):
        b=copy.deepcopy(self.b);older=git(self.repo,'rev-parse','HEAD~1').stdout.strip();b['base_sha']=older;b['agents'][1]['fork_point_sha']=older
        row=next(x for x in workers.method_inputs(b,b['agents'][1],self.root) if x['id']==RESIDENT);self.assertFalse(row['installed'])
    def test_resident_record_is_never_staged_or_fetched(self):
        state=self.root/'.ai-dev-workflow';src=source(self.root/'src',{RESIDENT:{}})
        with self.assertRaises(GateError) as cm:catalogue.stage_from_checkout(state,registry()[RESIDENT],src)
        self.assertIn('project-resident',str(cm.exception))
        with self.assertRaises(GateError):catalogue.fetch(state,[RESIDENT],True)
        self.assertEqual(catalogue.pin_status(state,RESIDENT),'NOT_STAGED')
        self.assertTrue(any(x.startswith('- `reels-cut` | project-custom | PROJECT_SOURCE |') for x in catalogue.index(state)))

class NoticeFiles(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name);self.state=self.root/'home/.ai-dev-workflow'
    def tearDown(self):self.t.cleanup()
    def upstream(self,notice=True):
        repo=source(self.root/'src',{'cut-silences':{'scripts/cut-silences.mjs':b'// fixture\n'}})
        if notice:
            (repo/'licenses').mkdir();(repo/PIPELINE).write_bytes(b'Student Kit Use Permission fixture\n');(repo/'THIRD_PARTY_NOTICES.md').write_bytes(b'# notices\n')
            git(repo,'add','.');git(repo,'commit','-m','notices')
        return repo
    def test_notice_files_travel_into_the_staged_copy(self):
        repo=self.upstream();r=rec('cut-silences',repo);self.assertEqual(r['notice_files'],[PIPELINE,'THIRD_PARTY_NOTICES.md'])
        with repin(r):row=catalogue.stage_from_checkout(self.state,r,repo)
        notices=sorted(p.name for p in (self.state/'catalog/cut-silences/_UPSTREAM_LICENSES').iterdir())
        self.assertEqual(notices,['0-LICENSE','1-PIPELINE-USE-PERMISSION.txt','2-THIRD_PARTY_NOTICES.md'])
        self.assertEqual((self.state/'catalog/cut-silences/_UPSTREAM_LICENSES/1-PIPELINE-USE-PERMISSION.txt').read_bytes(),b'Student Kit Use Permission fixture\n')
        self.assertEqual(row['notice_files'],[PIPELINE,'THIRD_PARTY_NOTICES.md']);self.assertNotIn('_UPSTREAM_LICENSES/1-PIPELINE-USE-PERMISSION.txt',row['review_signals'])
    def test_missing_notice_file_refuses_staging(self):
        repo=self.upstream(notice=False);r=rec('cut-silences',repo)
        with repin(r):
            with self.assertRaises(GateError) as cm:catalogue.stage_from_checkout(self.state,r,repo)
        self.assertIn(PIPELINE,str(cm.exception));self.assertFalse((self.state/'catalog/cut-silences').exists())
    def test_records_without_notice_files_stage_as_before(self):
        repo=source(self.root/'src',{'brainstorming':{}});r=rec('brainstorming',repo);self.assertNotIn('notice_files',r)
        with repin(r):row=catalogue.stage_from_checkout(self.state,r,repo)
        self.assertEqual(sorted(p.name for p in (self.state/'catalog/brainstorming/_UPSTREAM_LICENSES').iterdir()),['0-LICENSE']);self.assertEqual(row['notice_files'],[])

if __name__=='__main__':unittest.main()
