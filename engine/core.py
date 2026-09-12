"""Shared primitives. No network, platform login, or user-home changes on import."""
from __future__ import annotations
import contextlib, hashlib, json, os, re, stat, subprocess, tempfile, time
from pathlib import Path, PurePosixPath
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
class GateError(ValueError): pass

def require(ok, message):
    if not ok: raise GateError(message)

def read_json(path):
    def unique(pairs):
        out={}
        for k,v in pairs:
            require(k not in out, f'duplicate JSON key: {k}'); out[k]=v
        return out
    return json.loads(Path(path).read_text(encoding='utf-8-sig'), object_pairs_hook=unique)

def read_text(path): return Path(path).read_bytes().decode('utf-8-sig') # kit-owned text is UTF-8; never the locale codec

def canonical(obj): return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def digest(obj): return hashlib.sha256(canonical(obj)).hexdigest()
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat()

def is_link(p):
    # A symlink on any OS, or a Windows directory junction / symlink reparse point read from lstat: Path.is_junction only exists on
    # 3.12+, and "cannot check" must never read as "not a link" on the 3.11 the kit still supports. Other reparse tags (for example
    # OneDrive cloud placeholders) are ordinary files and directories, not links.
    p=Path(p)
    if p.is_symlink():return True
    try:st=os.lstat(p)
    except OSError:return False
    if not (getattr(st,'st_file_attributes',0) & getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',0)):return False
    return getattr(st,'st_reparse_tag',0) in {getattr(stat,'IO_REPARSE_TAG_MOUNT_POINT',0xA0000003),getattr(stat,'IO_REPARSE_TAG_SYMLINK',0xA000000C)}

def write_json(path,obj): write_bytes(path,(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode())
REPLACE_RETRIES=10;REPLACE_BACKOFF=0.1 # 3.2.3: a cloud-sync client (OneDrive) briefly holds a just-written file on Windows (WinError 5/32)
def write_bytes(path,data):
    p=Path(path); p.parent.mkdir(parents=True,exist_ok=True)
    require(not p.is_symlink(), f'refuse write through symlink: {p}')
    fd,tmp=tempfile.mkstemp(prefix='.'+p.name+'-',dir=p.parent)
    try:
        with os.fdopen(fd,'wb') as f:f.write(data); f.flush(); os.fsync(f.fileno())
        for attempt in range(REPLACE_RETRIES):
            try:os.replace(tmp,p);break
            except PermissionError as e:
                # 3.2.3 (ignite 2026-09-12): retry the atomic replace, then refuse by name instead of surfacing a raw WinError 5 mid-promote.
                if attempt==REPLACE_RETRIES-1:raise GateError(f'could not replace {p} after {REPLACE_RETRIES} attempts ({e}); a sync client (OneDrive) or another process is holding it - pause sync for this folder and retry') from e
                time.sleep(REPLACE_BACKOFF)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

def relpath(value, glob=False):
    require(isinstance(value,str) and value and '\\' not in value, 'path must be nonempty POSIX relative path')
    require(not any(c in value for c in ['\x00','\n','\r',':']), 'unsafe path characters')
    p=PurePosixPath(value)
    require(not p.is_absolute() and '..' not in p.parts and '.' != value and not value.startswith('/'), 'absolute/traversal path forbidden')
    require(all(x not in ['', '.', '..'] for x in value.split('/')), 'noncanonical path')
    if not glob:require(not any(x in value for x in '*?[]'), 'glob not allowed here')
    else:require('?' not in value and '[' not in value and ']' not in value, 'only literal paths and * / ** supported')
    return value

def contained(root,value,exists=True):
    root=Path(root).resolve(); relpath(value); p=root/value
    for q in [p,*list(p.parents)]:
        if q==root:break
        require(not is_link(q), f'symlink or junction not allowed: {q}')
    require(p.resolve().is_relative_to(root), 'path escapes root')
    if exists: require(p.is_file(), f'missing file: {value}')
    return p

def tree_hash(root):
    root=Path(root); require(root.is_dir(),'not a directory'); require(not is_link(root),'source folder is a symlink or junction')
    h=hashlib.sha256()
    for p in sorted(root.rglob('*')):
        require(not is_link(p),f'symlink or junction in source tree: {p}')
        if p.is_file():
            r=p.relative_to(root).as_posix()
            require('.git' not in p.relative_to(root).parts, '.git content cannot be a skill resource')
            h.update(r.encode()+b'\0'+p.read_bytes()+b'\0')
    return h.hexdigest()

def registry(): return {r['id']:r for r in read_json(ROOT/'config/registry.json')['records']}
def roles():return read_json(ROOT/'config/roles.json')
def plan():return read_json(ROOT/'config/account-plan.json')

def match_path(path,pattern):
    relpath(path);relpath(pattern,True)
    if pattern.endswith('/**'):
        base=pattern[:-3];return path==base or path.startswith(base+'/')
    expression=re.escape(pattern).replace(r'\*\*','.*').replace(r'\*','[^/]*')
    return re.fullmatch(expression,path) is not None

def scopes_overlap(a,b):
    # Conservative static prefix overlap: false positives ask to partition more precisely.
    pa=a.split('*',1)[0].rstrip('/');pb=b.split('*',1)[0].rstrip('/')
    return not pa or not pb or pa==pb or pa.startswith(pb+'/') or pb.startswith(pa+'/')

PROTECTED=['AGENTS.md','CLAUDE.md','.ai/**','.claude/**','.codex/**','.cursor/**','.agents/**','.git/**','.github/workflows/**','docs/ai/**']
PROJECT_TIERS={'project-catalog','project-custom'}
def project_resident(rec):
    # 3.2.0: a project-custom skill whose source lives in its own repository (source_status PROJECT_SOURCE; path_hint = its folder there).
    # Never fetched, staged or projected: the bundle's base_sha is its pin and the worker opens it at that path inside the worktree.
    return rec.get('tier') in PROJECT_TIERS and rec.get('source_status')=='PROJECT_SOURCE'
def allowed_change(path,allowed,protected=(),ignorecase=False):
    # On a case-insensitive checkout (git core.ignorecase) '.CLAUDE/x' is '.claude/x': fold both sides so case cannot dodge a pattern.
    f=(lambda s:s.casefold()) if ignorecase else (lambda s:s)
    return not any(match_path(f(path),f(x)) for x in [*PROTECTED,*protected]) and any(match_path(f(path),f(x)) for x in allowed)

def resolve_argv0(argv,cwd=None):
    # 3.2.2 (ignite 2026-09-12): Windows CreateProcess resolves a RELATIVE executable against the PARENT process cwd, not subprocess's cwd=,
    # and rejects forward slashes in it, so `.venv/Scripts/python.exe` bound as an acceptance command died with a bare WinError 2. A relative
    # argv[0] that carries a path separator is resolved against cwd here and must exist; bare names (git, python) keep their PATH lookup.
    require(isinstance(argv,list) and argv and all(isinstance(x,str) for x in argv),'argv list required')
    exe=argv[0]
    if ('/' in exe or '\\' in exe) and not Path(exe).is_absolute():
        base=Path(cwd) if cwd else Path.cwd();target=(base/exe).resolve()
        require(target.is_file(),f'executable not found: {exe} (relative to cwd {base.resolve()} -> {target}); bind an absolute interpreter path')
        return [str(target),*argv[1:]]
    return argv

def run(argv,cwd=None,timeout=60,check=True,input=None):
    argv=resolve_argv0(argv,cwd)
    try:p=subprocess.run(argv,cwd=cwd,text=True,encoding='utf-8',errors='surrogateescape',input=input,capture_output=True,timeout=timeout)
    except FileNotFoundError as e:raise GateError(f'executable not found: {argv[0]} (cwd {Path(cwd).resolve() if cwd else Path.cwd()}): {e}') # 3.2.2: never a bare WinError 2
    except subprocess.TimeoutExpired as e:raise GateError(f'command timed out after {timeout} s: {argv[0]} {" ".join(argv[1:6])} (cwd {Path(cwd).resolve() if cwd else Path.cwd()}); the child was killed') from e # 3.2.3: never a raw traceback
    if check: require(p.returncode==0, f'command failed {argv[0]}: {p.stderr[-3000:] or p.stdout[-3000:]}')
    return p

def git(repo,*args,check=True,timeout=60):return run(['git','-c','core.hooksPath='+str(ROOT/'engine/no-hooks'),'-c','protocol.file.allow=never','-C',str(repo),*args],check=check,timeout=timeout) # 3.2.3: fetch/checkout pass a long timeout
def head(repo):return git(repo,'rev-parse','HEAD').stdout.strip()
def git_root(repo):return Path(git(repo,'rev-parse','--show-toplevel').stdout.strip()).resolve()
def clean(repo):return not git(repo,'status','--porcelain','--untracked-files=all').stdout.strip()

@contextlib.contextmanager
def lock(directory):
    p=Path(directory);p.parent.mkdir(parents=True,exist_ok=True)
    try:p.mkdir()
    except FileExistsError:raise GateError(f'busy lock: {p}; verify no active process before manual recovery')
    try:yield
    finally:p.rmdir()

def verify_package(root=ROOT):
    root=Path(root).resolve();p=root/'SHA256SUMS'
    require(p.is_file(),'checksum manifest missing from original distribution')
    n=0
    for line in p.read_text(encoding='utf-8').splitlines():
        expected,name=line.split('  ',1);target=contained(root,name)
        require(sha(target)==expected,'package file modified/missing: '+name);n+=1
    return {'status':'PACKAGE_BYTES_VERIFIED','files':n,'not_a_claim':'native platform/model behaviour not checked by hashes'}

def write_package_manifest(root=ROOT,version=None):
    """Release step for a source tree (never an installed copy): regenerate PACKAGE-MANIFEST.json, then SHA256SUMS that lists it."""
    root=Path(root).resolve();manifest=root/'PACKAGE-MANIFEST.json';previous=read_json(manifest) if manifest.is_file() else {}
    version=version or previous.get('version');require(isinstance(version,str) and bool(version.strip()),'package version required (--version)')
    skip={'.git','.claude','__pycache__','.venv'};omit={'SHA256SUMS','.gitattributes','PACKAGE-MANIFEST.json'}
    names=sorted(p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and not p.is_symlink() and not skip&set(p.relative_to(root).parts))
    files=[{'path':n,'bytes':(root/n).stat().st_size,'sha256':sha(root/n)} for n in names if n not in omit]
    write_json(manifest,{'version':version,'files':files,**{k:v for k,v in previous.items() if k not in {'version','files'}}}) # keeps operator_* keys after files
    listed=sorted([f['path'] for f in files]+['PACKAGE-MANIFEST.json']);write_bytes(root/'SHA256SUMS',''.join(sha(root/n)+'  '+n+'\n' for n in listed).encode())
    return {'status':'PACKAGE_MANIFEST_WRITTEN','root':str(root),'version':version,'files':len(files),'checksums':len(listed)}
