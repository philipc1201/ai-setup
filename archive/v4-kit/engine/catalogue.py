from __future__ import annotations
import shutil, re, os
from pathlib import Path
import yaml
from .core import *


def skill_name(folder):
    text=(Path(folder)/'SKILL.md').read_text(encoding='utf-8-sig')
    m=re.match(r'^---\s*\n(.*?)\n---(?:\n|$)',text,re.S)
    require(bool(m),'SKILL.md requires YAML frontmatter')
    data=yaml.safe_load(m.group(1)); require(isinstance(data,dict) and nonempty_name(data.get('name')),'frontmatter name invalid')
    return data['name']

def nonempty_name(x):return isinstance(x,str) and re.fullmatch('[a-z0-9][a-z0-9_-]*',x) is not None

def file_manifest(folder):
    # Every regular file a model may follow or execute (any suffix, nested, binary), as sorted POSIX relpaths; only the kit-added notices are excluded.
    folder=Path(folder);return sorted(x for x in (p.relative_to(folder).as_posix() for p in folder.rglob('*') if p.is_file()) if not x.startswith('_UPSTREAM_LICENSES/'))

REFERENCE=re.compile(r'(?<![\w/])(?:\.\./)+[\w.\-]+(?:/[\w.\-]+)*')
def external_references(folder):
    # Informational hint list for the curator, never proof of absence: '../' path tokens in text files (NUL-bearing files are skipped as binary).
    folder=Path(folder);found=set()
    for p in sorted(folder.rglob('*')):
        if p.is_file() and not p.relative_to(folder).as_posix().startswith('_UPSTREAM_LICENSES/'):
            data=p.read_bytes()
            if b'\0' not in data:found.update(REFERENCE.findall(data.decode('utf-8',errors='replace')))
    return sorted(found)

def inspect_source(checkout,rec):
    checkout=Path(checkout).resolve()
    require(head(checkout)==rec['commit'],'source commit differs from lock')
    require(clean(checkout),'upstream checkout is dirty')
    folders=[]
    for p in checkout.rglob('SKILL.md'):
        if '.git' in p.relative_to(checkout).parts:continue
        require(not p.is_symlink(),'upstream skill symlink forbidden')
        try:n=skill_name(p.parent)
        except (GateError,yaml.YAMLError):continue
        if n==rec['upstream_name']:folders.append(p.parent)
    hint=checkout/rec['path_hint']
    if hint in folders: folder=hint
    else:require(len(folders)==1,f"expected unique frontmatter {rec['upstream_name']}; found {len(folders)}");folder=folders[0]
    require(folder!=checkout,'root-level full-repository skill needs a reviewed packaging adapter')
    require(not (folder/'_UPSTREAM_LICENSES').exists(),'reserved directory in upstream skill: _UPSTREAM_LICENSES')
    licenses=[]
    for d in [folder,*folder.parents]:
        if not d.is_relative_to(checkout):break
        for p in d.iterdir():
            if p.is_file() and (p.name.lower().startswith('license') or p.name=='NOTICE'):
                require(not p.is_symlink(),'symlink license');licenses.append(p)
        if any(p.name.lower().startswith('license') for p in licenses):break
    require(any(p.name.lower().startswith('license') for p in licenses),'no applicable license file')
    texts='\n'.join(p.read_text(encoding='utf-8',errors='replace') for p in licenses)
    accepted=any(x in texts for x in ['MIT License','Apache License','Redistribution and use in source and binary forms'])
    require(accepted and 'license: internal' not in texts.lower(),'license requires manual review; no automatic copy')
    for rel in rec.get('notice_files') or []:
        # 3.2.0: a notice the LICENSE walk cannot see (e.g. student-kit licenses/PIPELINE-USE-PERMISSION.txt) must travel with the staged copy; it is checked after the licence texts so it can never stand in for one.
        p=checkout/rel;require(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(checkout),'notice file named by the registry is missing in the upstream checkout: '+rel)
        licenses.append(p)
    # Never run installation scripts or hooks in staging. Every staged file (not only scripts) needs curator review.
    _=tree_hash(folder)
    return folder,licenses,file_manifest(folder)

def stage_from_checkout(state,rec,checkout):
    require(rec['selected'] and rec['tier'] not in {'excluded','platform-capability','project-tool-profile','project-preset','high-risk-manual'},'not ordinary installable skill')
    require(not project_resident(rec),'project-resident skill: lives in its own repository at '+str(rec.get('path_hint'))+'; nothing to stage (3.2.0)')
    folder,licenses,signals=inspect_source(checkout,rec)
    state=Path(state);dest=state/'catalog'/rec['id'];aside=dest.with_name('.'+dest.name+'.superseded')
    if dest.exists():
        old=read_json(state/'catalog-state.json').get(rec['id'],{})
        require(old.get('tree_hash')==tree_hash(dest),'existing catalog drift; do not overwrite')
        if old.get('repo')==rec['repo'] and old.get('commit')==rec['commit']:return old
        # Untampered stage of a superseded pin: set it aside (never delete in place) and stage fresh; the new row starts PENDING.
        try:os.replace(dest,aside)
        except OSError as e:raise GateError(f'cannot replace superseded stage; remove manually: {aside if aside.exists() else dest} ({e})')
    dest.parent.mkdir(parents=True,exist_ok=True)
    tmp=dest.with_name('.'+dest.name+'.stage');require(not tmp.exists(),'stale staging directory')
    try:
        shutil.copytree(folder,tmp,symlinks=False)
        notices=tmp/'_UPSTREAM_LICENSES';notices.mkdir(exist_ok=True)
        for i,p in enumerate(licenses):shutil.copy2(p,notices/(str(i)+'-'+p.name))
        h=tree_hash(tmp);os.replace(tmp,dest)
    finally:
        if tmp.exists():shutil.rmtree(tmp)
    inventory=read_json(state/'catalog-state.json') if (state/'catalog-state.json').exists() else {}
    row={'id':rec['id'],'name':skill_name(dest),'repo':rec['repo'],'commit':rec['commit'],'resolved_path':folder.relative_to(Path(checkout).resolve()).as_posix(),'tree_hash':h,'identity':'VERIFIED','license':'RECOGNIZED_UPSTREAM_FILE','notice_files':list(rec.get('notice_files') or []),'scripts_review':'PENDING','review_signals':signals,'external_references':external_references(folder),'staged_at':now()}
    inventory[rec['id']]=row;write_json(state/'catalog-state.json',inventory);index(state)
    if aside.exists():
        try:shutil.rmtree(aside) # only after the fresh row is recorded, so a failure here leaves a consistent stage
        except OSError as e:raise GateError(f'cannot replace superseded stage; remove manually: {aside} ({e})')
    return row

FETCH_TIMEOUT=3600 # 3.2.3: heygen-com/hyperframes at ea7e1dbd is a 447 MB shallow fetch; the 60 s default killed the checkout and left a stale index.lock
def fetch(state,ids,network_approved=False):
    require(network_approved,'explicit public GitHub read approval required')
    state=Path(state);reg=registry();out=[]
    for rid in ids:
        require(rid in reg,'unknown registry ID');r=reg[rid]
        require(r['selected'] and r['tier'] in {'global-method','project-catalog'},'not fetchable ordinary upstream skill')
        require(re.fullmatch(r'https://github.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',r['repo']) is not None,'public GitHub repo only')
        require(re.fullmatch('[0-9a-f]{40}',r['commit']) is not None,'exact source commit required')
        cache=state/'sources'/r['repo'].removeprefix('https://github.com/')/r['commit'];cache.parent.mkdir(parents=True,exist_ok=True)
        if not cache.exists():
            git(cache.parent,'init',str(cache));git(cache,'remote','add','origin',r['repo']+'.git')
        if git(cache,'cat-file','-e',r['commit']+'^{commit}',check=False).returncode!=0:
            try:
                git(cache,'fetch','--depth','1','origin',r['commit'],timeout=FETCH_TIMEOUT)
            except Exception:
                # Retain failed clone as evidence; never silently substitute HEAD.
                raise
        if not (cache/'.git/HEAD').is_file() or git(cache,'rev-parse','HEAD',check=False).stdout.strip()!=r['commit']:
            git(cache,'checkout','--detach',r['commit'],timeout=FETCH_TIMEOUT)
        out.append(stage_from_checkout(state,r,cache))
    return out

def index(state):
    state=Path(state);inventory=read_json(state/'catalog-state.json') if (state/'catalog-state.json').exists() else {}
    lines=['# Available capability index','Metadata permits recommendations, not installation, execution or paid calls.','']
    for rid,r in registry().items():
        if not r['selected']:continue
        row=inventory.get(rid,{});status='PIN_DRIFT' if row and not pinned(row,r) else row.get('identity',r['source_status'])
        lines.append(f"- `{rid}` | {r['tier']} | {status} | {r['purpose']} | {r['trigger']}")
    write_bytes(state/'CATALOG-INDEX.md',('\n'.join(lines)+'\n').encode());return lines

def review_scripts(state,rid,by,evidence):
    require(bool(by.strip()) and bool(evidence.strip()),'reviewer and evidence required')
    proof=Path(evidence);require(proof.is_file() and not proof.is_symlink(),'actual curator report JSON required')
    report=read_json(proof)
    p=Path(state)/'catalog-state.json';inv=read_json(p);require(rid in inv,'skill not staged')
    require(report.get('id')==rid and report.get('tree_hash')==inv[rid]['tree_hash'],'curator report must bind exact staged hash')
    require(report.get('decision')=='approve' and report.get('reviewer')==by and report.get('dependencies_reviewed') is True,'incomplete curator decision')
    folder=Path(state)/'catalog'/rid;require(tree_hash(folder)==inv[rid]['tree_hash'],'catalog modified')
    read=report.get('read_files');require(isinstance(read,list) and all(isinstance(x,str) for x in read) and 'SKILL.md' in read,'read_files must be a list of staged file paths including SKILL.md')
    require(not any('\\' in x for x in read),'read_files must use POSIX separators (references/x.md, not references\\x.md)')
    # Coverage is recomputed from the staged bytes, never from the row: every file is required and none may be invented; the kit's own notices are tolerated.
    files=file_manifest(folder);missing=sorted(set(files)-set(read));unknown=sorted(x for x in set(read)-set(files) if not x.startswith('_UPSTREAM_LICENSES/'))
    require(not missing and not unknown,'report must name every staged file exactly; missing: '+', '.join(missing)+'; unknown: '+', '.join(unknown))
    inv[rid]['scripts_review']='REVIEWED';inv[rid]['reviewed_by']=by;inv[rid]['review_evidence']=str(proof.resolve());inv[rid]['review_evidence_sha256']=sha(proof);write_json(p,inv)

def pinned(row,r):
    # Packaged rows carry no upstream pin; every other kind must match the CURRENT registry repo/commit (fail-closed for unknown kinds).
    return r['source_status']=='PACKAGE_SOURCE' or (row.get('repo')==r['repo'] and row.get('commit')==r['commit'])

def pin_status(state,rid):
    r=registry().get(rid);require(r is not None,'unknown registry ID');p=Path(state)/'catalog-state.json';inv=read_json(p) if p.exists() else {}
    return 'NOT_STAGED' if rid not in inv else 'MATCH' if pinned(inv[rid],r) else 'PIN_DRIFT'

def usable(state,rid):
    r=registry().get(rid); require(r and r['selected'],'unknown/excluded skill')
    p=Path(state)/'catalog-state.json';inv=read_json(p);require(rid in inv,'skill not staged: '+rid)
    row=inv[rid];folder=Path(state)/'catalog'/rid
    require(pinned(row,r),'staged source differs from locked registry pin; re-fetch and re-review: '+rid)
    require(row['identity']=='VERIFIED' and row['tree_hash']==tree_hash(folder),'skill identity/hash not verified')
    require(row.get('scripts_review') in {'REVIEWED','PACKAGE_REVIEWED'},'scripts need curator review: '+rid)
    require(skill_name(folder)==r['upstream_name'],'name differs from locked registry')
    return folder,row
