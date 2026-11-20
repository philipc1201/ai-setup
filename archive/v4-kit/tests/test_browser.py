from __future__ import annotations
import os,shutil,tempfile,unittest
from pathlib import Path
from engine.core import *
from engine import media

BROWSER=os.environ.get('PW_BROWSER') or shutil.which('chromium')
@unittest.skipUnless(BROWSER,'Set PW_BROWSER to an installed Chromium executable for real browser tests.')
class BrowserTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
        (self.root/'approval.txt').write_text('Synthetic content/rights approval for QA only.')
        self.base='''<!doctype html><html><meta charset="utf-8"><style>html,body{margin:0;width:360px;height:450px}*{box-sizing:border-box}.canvas{width:360px;height:450px;padding:40px;background:#fff;font-family:Arial,sans-serif}p{font-size:24px;line-height:1.4;margin:0}</style><body><main data-social-canvas class="canvas">CONTENT</main></body></html>'''
    def tearDown(self):self.t.cleanup()
    def setup_case(self,body):
        source=self.root/'slide.html';source.write_text(self.base.replace('CONTENT',body))
        m={'schema':1,'channel':'instagram','territory':'HK','commercial':True,'inventory_complete':True,'review':{'status':'approved','by':'QA','evidence':'approval.txt'},
        'assets':[{'id':'s1','source':'slide.html','source_sha256':sha(source),'output':'slide.png','width':360,'height':450,'asset_ids':[],'claim_ids':[],'minimum_text_px':18,'safe_margin':25,'logo_max':1,'slide_numbers':False}]}
        write_json(self.root/'manifest.json',m);write_json(self.root/'rights.json',{'schema':1,'assets':[]});write_json(self.root/'claims.json',{'schema':1,'claims':[]})
    def run_export(self):return media.render(self.root,self.root/'manifest.json',self.root/'rights.json',self.root/'claims.json',self.root/'out',BROWSER)
    def test_exact_png(self):
        self.setup_case('<p>Hong Kong<br>Quality test</p>');r=self.run_export()
        self.assertEqual(r['assets'][0]['width'],360);self.assertTrue((self.root/'out/slide.png').exists())
    def test_nested_clipped_text(self):
        self.setup_case('<p style="width:200px;height:30px;overflow:hidden">First line<br>Second line<br>Third line</p>')
        with self.assertRaisesRegex(GateError,'clipped|overflow'):self.run_export()
        self.assertFalse((self.root/'out').exists())
    def test_small_text(self):
        self.setup_case('<p style="font-size:8px">Unreadable at thumbnail</p>')
        with self.assertRaisesRegex(GateError,'small text'):self.run_export()
    def test_safe_zone(self):
        self.setup_case('<p style="position:absolute;left:0;top:0">Outside</p>')
        with self.assertRaisesRegex(GateError,'safe zone'):self.run_export()
    def test_slide_number_disabled(self):
        self.setup_case('<p data-slide-number>1</p>')
        with self.assertRaisesRegex(GateError,'slide number'):self.run_export()
    def test_duplicate_logo(self):
        self.setup_case('<p data-brand-logo>A</p><p data-brand-logo>B</p>')
        with self.assertRaisesRegex(GateError,'too many logos'):self.run_export()
    def test_undeclared_local_image(self):
        from PIL import Image
        Image.new('RGB',(20,20)).save(self.root/'missing-in-ledger.png')
        self.setup_case('<img src="missing-in-ledger.png" width="20" height="20">')
        with self.assertRaisesRegex(GateError,'resource|image'):self.run_export()
    def test_no_claims_file_no_export(self):
        self.setup_case('<p>Hello</p>');(self.root/'claims.json').unlink()
        with self.assertRaises(FileNotFoundError):self.run_export()
        self.assertFalse((self.root/'out').exists())
    def test_script_is_rejected_pre_browser(self):
        self.setup_case('<script>console.log("BAD")</script><p>Hello</p>')
        with self.assertRaisesRegex(GateError,'static audited HTML'):self.run_export()
    def test_approved_claim_must_be_visible(self):
        self.setup_case('<p>Hello</p>');m=read_json(self.root/'manifest.json');m['assets'][0]['claim_ids']=['price'];write_json(self.root/'manifest.json',m)
        write_json(self.root/'claims.json',{'schema':1,'claims':[{'id':'price','status':'approved','wording':'HK$100','evidence':'approval.txt'}]})
        with self.assertRaisesRegex(GateError,'claim not present'):self.run_export()

if __name__=='__main__':unittest.main()
