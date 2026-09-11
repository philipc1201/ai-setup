from __future__ import annotations
import unittest, tempfile, json, sys
from pathlib import Path
from engine.core import GateError, sha, write_json, git, head
from engine import media, workers

class MediaRegression(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        (self.root/'slide.html').write_text('<main>test</main>')
        (self.root/'photo.png').write_bytes(b'asset')
        (self.root/'consent.txt').write_text('Client confirms commercial website/social license.')
        self.m={'schema':1,'channel':'instagram','commercial':True,'territory':'HK','inventory_complete':True,
          'assets':[{'id':'s1','source':'slide.html','output':'s1.png','width':1080,'height':1350,'asset_ids':['p1'],'claim_ids':['c1'],
          'source_sha256':sha(self.root/'slide.html'),'minimum_text_px':22,'safe_margin':30,'logo_max':1,'slide_numbers':False}],
          'review':{'status':'approved','by':'Philip','evidence':'consent.txt'}}
        self.r={'schema':1,'assets':[{'id':'p1','path':'photo.png','sha256':sha(self.root/'photo.png'),'status':'approved',
          'license':'client-owned','commercial_use':True,'channels':['instagram'],'territories':['HK'],'expires':'2099-01-01',
          'evidence':'consent.txt','attribution_required':False,'depicts_identifiable_person':False,'depicts_private_property':False}]}
        self.c={'schema':1,'claims':[{'id':'c1','status':'approved','wording':'HK$100','evidence':'consent.txt'}]}
    def tearDown(self):self.tmp.cleanup()
    def good(self):return media.preflight(self.root,self.m,self.r,self.c)
    def test_valid(self):self.assertEqual(self.good()['status'],'PRECHECK_PASS')
    def test_expired(self):
        self.r['assets'][0]['expires']='2000-01-01'
        with self.assertRaises(GateError):self.good()
    def test_noncommercial(self):
        self.r['assets'][0]['commercial_use']=False
        with self.assertRaises(GateError):self.good()
    def test_wrong_channel(self):
        self.r['assets'][0]['channels']=['editorial']
        with self.assertRaises(GateError):self.good()
    def test_wrong_territory(self):
        self.r['assets'][0]['territories']=['US']
        with self.assertRaises(GateError):self.good()
    def test_unapproved_claim(self):
        self.c['claims'][0]['status']='draft'
        with self.assertRaises(GateError):self.good()
    def test_missing_claim(self):
        self.c['claims']=[]
        with self.assertRaises(GateError):self.good()
    def test_missing_inventory(self):
        del self.m['assets'][0]['asset_ids']
        with self.assertRaises(GateError):self.good()
    def test_inventory_not_complete(self):
        self.m['inventory_complete']=False
        with self.assertRaises(GateError):self.good()
    def test_hash_changed(self):
        (self.root/'photo.png').write_bytes(b'changed')
        with self.assertRaises(GateError):self.good()
    def test_html_changed(self):
        (self.root/'slide.html').write_text('changed')
        with self.assertRaises(GateError):self.good()
    def test_missing_evidence(self):
        self.c['claims'][0]['evidence']='missing.txt'
        with self.assertRaises(GateError):self.good()
    def test_duplicate_output(self):
        extra=dict(self.m['assets'][0],id='s2');self.m['assets'].append(extra)
        with self.assertRaises(GateError):self.good()
    def test_parent_path(self):
        self.m['assets'][0]['source']='../slide.html'
        with self.assertRaises(GateError):self.good()
    def test_person_release(self):
        self.r['assets'][0]['depicts_identifiable_person']=True
        with self.assertRaises(GateError):self.good()

class CopyRegression(unittest.TestCase):
    def test_chinese_adjacent_number(self):
        self.assertEqual(media.copy_check('優惠低至47折','優惠低至99折',[],[])['status'],'BLOCKED')
    def test_person_name(self):
        self.assertEqual(media.copy_check('客戶Philip。','客戶Natalie。',['Philip'],[])['status'],'BLOCKED')
    def test_qualifier(self):
        self.assertEqual(media.copy_check('可能有效，未獲證實','必定有效，已獲證實',[],['可能','未獲證實'])['status'],'BLOCKED')
    def test_correct_place(self):
        self.assertEqual(media.copy_check('皇后大道中','皇后大道中',['皇后大道中'],[])['status'],'MECHANICAL_PASS_SEMANTIC_REVIEW_REQUIRED')
    def test_missing_required_entity_in_input(self):
        self.assertEqual(media.copy_check('原文','原文',['Philip'],[])['status'],'BLOCKED')
    def test_semantic_cannot_be_claimed(self):
        self.assertTrue(media.copy_check('良好','優秀',[],[])['semantic_review_required'])

class WorkerTools(unittest.TestCase):
    def test_policy_forbids_no_sandbox(self):
        a={'platform':'codex','model':'gpt-5.6-terra','effort':'medium','worktree':'/tmp/scratch','permission':'isolated-writer'}
        argv=workers.native_argv(a,'codex')
        self.assertIn('workspace-write',argv);self.assertIn('never',argv)
        self.assertFalse(any('yolo' in x or 'dangerously' in x for x in argv))
    def test_claude_no_shell(self):
        a={'platform':'claude','model':'claude-sonnet-5','effort':'medium','worktree':'/tmp/scratch','permission':'isolated-writer'}
        argv=workers.native_argv(a,'claude')
        self.assertNotIn('Bash',','.join(argv));self.assertNotIn('--dangerously-skip-permissions',argv)
    def test_timeout(self):
        with tempfile.TemporaryDirectory() as d:
            result=workers.process([sys.executable,'-c','import time;time.sleep(3)'],Path(d),'',0.1)
            self.assertEqual(result['status'],'TIMEOUT')

if __name__=='__main__':unittest.main()
