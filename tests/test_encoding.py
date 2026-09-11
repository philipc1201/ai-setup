"""Locale independence (F01): kit text I/O must not depend on the interpreter's default codec.
Every case drives a CHILD interpreter with UTF-8 mode explicitly OFF (-X utf8=0, PYTHONUTF8 removed),
which on Windows means cp1252 for text files, subprocess text and piped stdout."""
from __future__ import annotations
import unittest,tempfile,subprocess,shutil,json,os,sys,stat
from pathlib import Path
from engine.core import *
from tests.test_control import make_repo

# 專案 = project, 資料 = data, 開始 = start (Python source is UTF-8 regardless of locale)
def child_env():
    env={k:v for k,v in os.environ.items() if k not in {'PYTHONUTF8','PYTHONIOENCODING'}};env['PYTHONDONTWRITEBYTECODE']='1'
    if os.name!='nt':env.update(LC_ALL='C',PYTHONCOERCECLOCALE='0')
    return env

def child(args,utf8=0,cwd=None,stdout=subprocess.PIPE):
    return subprocess.run([sys.executable,'-X','utf8='+str(utf8),*[str(a) for a in args]],cwd=cwd and str(cwd),env=child_env(),stdin=subprocess.DEVNULL,stdout=stdout,stderr=subprocess.PIPE,timeout=600)

def wipe(path):
    # copytree keeps a read-only directory attribute (OneDrive-hosted kit); plain rmtree cannot remove such a directory.
    for p in [*Path(path).rglob('*'),Path(path)]:
        if not p.is_symlink():os.chmod(p,stat.S_IWRITE|stat.S_IREAD)
    shutil.rmtree(path)

_CJK=None
def cjk(text,fallback):
    # Never skip: when the child interpreter cannot encode CJK file names, the same cases run with ASCII names.
    global _CJK
    if _CJK is None:_CJK=child(['-c','import os;os.fsencode("\\u5c08\\u6848\\u8cc7\\u6599")']).returncode==0
    return text if _CJK else fallback

BOOT='''import sys,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from engine import install
home=Path(sys.argv[2]);a=install.bootstrap(home,True);b=install.bootstrap(home,True)
sys.stdout.buffer.write(json.dumps({'first':a['status'],'second':b['status'],'utf8_mode':sys.flags.utf8_mode}).encode('utf-8'))
'''
INIT='''import sys,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from engine import install
from engine.core import git_root
repo=Path(sys.argv[2]);home=Path(sys.argv[3])
first=install.init_project(repo,home,'single-primary-dispatch','claude')['status'];mid=(repo/'.gitignore').read_bytes()
second=install.init_project(repo,home,'single-primary-dispatch','claude')['status']
out={'first':first,'second':second,'root_ok':git_root(repo)==repo.resolve(),'unchanged':mid==(repo/'.gitignore').read_bytes(),'utf8_mode':sys.flags.utf8_mode}
sys.stdout.buffer.write(json.dumps(out).encode('utf-8'))
'''
INSPECT='''import sys,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from engine import workers
from engine.core import head
repo=Path(sys.argv[2]);r=workers.inspect(repo,head(repo),['src/**'],['docs/ai/**'])
sys.stdout.buffer.write(json.dumps({'status':r['status'],'files':r['files'],'utf8_mode':sys.flags.utf8_mode}).encode('utf-8'))
'''

class LocaleIndependence(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
    def tearDown(self):self.t.cleanup()
    def driver(self,name,source):
        p=self.root/name;p.write_bytes(source.encode('utf-8'));return p
    def cjk_repo(self):
        repo=make_repo(self.root);target=self.root/cjk('專案-repo','project-repo');repo.rename(target);return target
    def test_cli_verify_package_non_ascii_manifest_name(self):
        pkg=self.root/'package';(pkg/'engine').mkdir(parents=True)
        for p in (ROOT/'engine').glob('*.py'):shutil.copy(p,pkg/'engine'/p.name)
        shutil.copy(ROOT/'workflow.py',pkg/'workflow.py');(pkg/cjk('00-開始.md','00-start.md')).write_bytes('# 開始\n'.encode('utf-8'))
        names=sorted(x.relative_to(pkg).as_posix() for x in pkg.rglob('*') if x.is_file())
        (pkg/'SHA256SUMS').write_bytes(''.join(sha(pkg/n)+'  '+n+'\n' for n in names).encode('utf-8'))
        r=child([pkg/'workflow.py','--home',self.root,'verify-package'],cwd=pkg)
        self.assertEqual(r.returncode,0,r.stderr);self.assertIn(b'PACKAGE_BYTES_VERIFIED',r.stdout)
    def test_bootstrap_bytes_do_not_depend_on_locale(self):
        drv=self.driver('boot.py',BOOT);home=self.root/'home';targets=['.claude/CLAUDE.md','.codex/AGENTS.md','.ai-dev-workflow/global/AGENTS.md'];seen={}
        for mode in (0,1):
            if home.exists():wipe(home) # same path both times: the installed text embeds the state path
            home.mkdir();r=child([drv,ROOT,home],utf8=mode)
            self.assertEqual(r.returncode,0,r.stderr);out=json.loads(r.stdout)
            self.assertEqual((out['first'],out['second'],out['utf8_mode']),('FILES_PREPARED','FILES_PREPARED',mode))
            seen[mode]={t:(home/t).read_bytes() for t in targets}
        self.assertIn(b'\x81',seen[0]['.codex/AGENTS.md']);self.assertEqual(seen[0],seen[1])
    def test_init_project_appends_gitignore_bytes_on_cjk_repo(self):
        repo=self.cjk_repo();original=b'# \xe4\xb9\x81 ignor\xc3\xa9s\r\n.ai/local/\r\n'
        (repo/'.gitignore').write_bytes(original);git(repo,'add','.');git(repo,'commit','-m','user ignore file')
        drv=self.driver('init.py',INIT);home=self.root/'home';home.mkdir();r=child([drv,ROOT,repo,home])
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(json.loads(r.stdout),{'first':'PROJECT_SCAFFOLD_CREATED','second':'ALREADY_INITIALIZED','root_ok':True,'unchanged':True,'utf8_mode':0})
        data=(repo/'.gitignore').read_bytes();self.assertTrue(data.startswith(original));self.assertIn(b'\n.ai/local/\n.agents/skills/\n',data)
    def test_inspect_reports_cjk_path_without_mojibake(self):
        repo=make_repo(self.root);name='src/'+cjk('資料.py','data.py');(repo/name).write_bytes(b'value = 2\n')
        r=child([self.driver('inspect.py',INSPECT),ROOT,repo]);self.assertEqual(r.returncode,0,r.stderr)
        out=json.loads(r.stdout);self.assertEqual((out['status'],out['files'],out['utf8_mode']),('DIFF_SCOPE_PASS',[name],0))
    def test_cli_draft_cjk_repo_stdout_file_is_utf8_json(self):
        repo=self.cjk_repo();home=self.root/'home';home.mkdir();wf=ROOT/'workflow.py'
        r=child([wf,'--home',home,'init','--repo',repo],cwd=ROOT);self.assertEqual(r.returncode,0,r.stderr)
        out=self.root/'draft.stdout';bundle=self.root/'bundle.json'
        with open(out,'wb') as fh:r=child([wf,'--home',home,'draft','--repo',repo,'--out',bundle],cwd=ROOT,stdout=fh)
        self.assertEqual(r.returncode,0,r.stderr);result=json.loads(out.read_bytes().decode('utf-8'))
        self.assertEqual(result['repo'],str(repo.resolve()));self.assertEqual(read_json(bundle)['repo'],str(repo.resolve()))

if __name__=='__main__':unittest.main()
