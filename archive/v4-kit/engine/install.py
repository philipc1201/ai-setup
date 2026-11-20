from __future__ import annotations
import shutil,json,os,sys
from pathlib import Path
from .core import *
from . import catalogue

HEADER='<!-- PHILIP-WORKFLOW MANAGED v3 -->\n'
PLATFORMS={'claude','codex','cursor'}
KIT_AREAS=['engine','config','templates','skills','tests','examples']
SKIP={'unchanged','same-source-link','managed-mirror'} # plan rows that apply would not write
HINTS={'unmanaged-exists':'back up / move the file aside, run bootstrap --apply, then re-merge your content (it becomes user-modified: never overwritten, kept by rollback, listed by doctor)',
 'user-modified':'merge or restore, then re-run',
 'symlink':'managed destination is a link; remove the link, then re-run',
 'symlink-parent':'a parent directory is a link; managed writes refuse linked parents',
 'unexpected-link':'discovery link points elsewhere; remove or retarget it, then re-run',
 'mirror-drift':'the Codex mirror folder holds files that are not the unchanged managed mirror; move it aside, then re-run',
 'custom-catalog-drift':'staged packaged skill differs from this distribution; move the folder aside, then re-run',
 'missing-checksum-manifest':'bootstrap only from a verified distribution: the source tree has no SHA256SUMS',
 'unattested-skill-file':'a packaged skill file is not attested by SHA256SUMS; regenerate the manifest on the verified source tree (workflow.py package-manifest) or remove the file; no skill is deployed until every skill file is attested',
 'checksum-mismatch':'a file to deploy differs from its SHA256SUMS line; run verify-package on the source tree and deploy only a verified distribution',
 'unmanaged-extra':'the managed skill folder holds a file this distribution does not ship and the journal does not own; move it aside, then re-run',
 'file-in-path':'a regular file occupies a directory position on the managed path; move it aside, then re-run',
 'stale-staging':'a catalog staging path is in the way: either an apply was interrupted before it could clean up, or something of yours uses that reserved name. The installer never deletes it; inspect it, move it aside, then re-run'}

def version():
    p=ROOT/'PACKAGE-MANIFEST.json';return read_json(p)['version'] if p.is_file() else '3.0.1'
# is_link comes from engine.core: a symlink anywhere, or a Windows reparse point (junction) on every supported Python version.
def _check_mode_platform(mode,platform):
    from .gates import MODES
    require(mode in MODES,'invalid mode');require(platform in PLATFORMS,'invalid primary platform')

def rmtree_force(path):
    """rmtree that also removes read-only files (copytree keeps the source mode bits, and packaged skill files may be read-only on Windows)."""
    import stat
    def onerror(func,p,exc):
        os.chmod(p,stat.S_IWRITE);func(p)
    shutil.rmtree(path,onerror=onerror)

def sync_folder_warning(path):
    # 3.2.1: on the first real dispatch (2026-09-12) OneDrive locked projection directories and silently removed two files from the Codex mirror. The kit cannot prevent that; it says so.
    if 'onedrive' in str(Path(path).resolve()).lower():return 'path is under OneDrive ('+str(Path(path).resolve())+'): cloud sync can lock or silently remove kit-managed files (seen 2026-09-12 on .agents/skills); pause sync for this folder or keep the repository and the kit home outside OneDrive'
    return None

class Txn:
    """Apply-time journal (3.1.1, Codex R13-03): every path bootstrap --apply is about to write or delete is captured once with its pre-apply
    bytes (None when it did not exist); a failure anywhere in the apply restores every captured path in reverse order and removes folders and
    links this apply created, using plain file primitives so a broken write path cannot also break the rollback."""
    def __init__(self):self.entries=[];self.seen=set();self.created_dirs=[];self.created_links=[];self.token=os.urandom(6).hex() # 3.1.3 (R15-02): staging paths belong to this apply alone
    def guard(self,p):
        p=Path(p).absolute();key=str(p)
        if key in self.seen:return
        self.seen.add(key);self.entries.append((p,p.read_bytes() if p.is_file() and not p.is_symlink() else None))
    def rollback(self):
        """Restore every journaled path, then VERIFY the result (3.1.2, Codex R14-02): the report of a rollback must match what is on disk."""
        problems=[];stats={'restored':0,'removed_files':0,'removed_dirs':0,'removed_links':0}
        for link in reversed(self.created_links):
            try:
                if link.is_symlink():link.unlink();stats['removed_links']+=1
            except OSError as e:problems.append({'path':str(link),'error':str(e)})
        for d in reversed(self.created_dirs): # created folders first: a staged copy or partial catalog folder must go before any file restore inside it
            try:
                if d.is_dir() and not is_link(d):rmtree_force(d);stats['removed_dirs']+=1
            except OSError as e:problems.append({'path':str(d),'error':str(e)})
        for p,original in reversed(self.entries):
            try:
                if original is None:
                    if p.is_file() or p.is_symlink():p.unlink();stats['removed_files']+=1
                else:
                    p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+'.txn-restore');tmp.write_bytes(original);os.replace(tmp,p);stats['restored']+=1
            except OSError as e:problems.append({'path':str(p),'error':str(e)})
        # Verification pass: the claim "rolled back" is only made when every path is back to its pre-apply state. 3.1.3 (Codex R15-03): an I/O error
        # while verifying is itself a problem to report (UNKNOWN, never "restored"), and it must not abandon the remaining paths or the caller's
        # INCOMPLETE handling, so every check here is individually guarded.
        for p,original in self.entries:
            try:
                if original is None:
                    if p.exists() or p.is_symlink():problems.append({'path':str(p),'error':'still present after rollback'})
                elif not p.is_file() or p.read_bytes()!=original:problems.append({'path':str(p),'error':'bytes differ from the pre-apply state after rollback'})
            except OSError as e:problems.append({'path':str(p),'error':'UNKNOWN: could not be verified after rollback: '+str(e)})
        for d in self.created_dirs:
            try:
                if d.exists():problems.append({'path':str(d),'error':'created folder still present after rollback'})
            except OSError as e:problems.append({'path':str(d),'error':'UNKNOWN: created folder could not be verified after rollback: '+str(e)})
        for link in self.created_links:
            try:
                if link.exists() or link.is_symlink():problems.append({'path':str(link),'error':'created link still present after rollback'})
            except OSError as e:problems.append({'path':str(link),'error':'UNKNOWN: created link could not be verified after rollback: '+str(e)})
        self.stats=stats;return problems

class Managed:
    """Refuses unmanaged files and drift. Journal enables safe rollback of own bytes only."""
    def __init__(self,state):
        self.state=Path(state);self.path=self.state/'managed.json'
        self.data=read_json(self.path) if self.path.exists() else {}
        self.links_path=self.state/'managed-links.json'
        self.links=read_json(self.links_path) if self.links_path.exists() else {}
        self.txn=None # set by bootstrap --apply so every write/delete of the apply is journaled for rollback (3.1.1)
    def status(self,p,data):
        # Pure classifier with put()'s checks and no write: symlink | new | unmanaged-exists | user-modified | unchanged | update.
        p=Path(p).absolute();key=str(p)
        if is_link(p):return 'symlink'
        if not p.exists():return 'new'
        if key not in self.data:return 'unmanaged-exists'
        if not p.is_file() or sha(p)!=self.data[key]['sha256']:return 'user-modified'
        return 'unchanged' if self.data[key]['sha256']==hashlib.sha256(data).hexdigest() else 'update'
    def put(self,p,data):
        p=Path(p).absolute();key=str(p); require(not p.is_symlink(),'managed destination symlink refused')
        for parent in p.parents:
            require(not is_link(parent),f'managed destination parent symlink refused: {parent}')
            require(not parent.is_file(),f'managed destination parent is a file: {parent}')
        new=hashlib.sha256(data).hexdigest()
        if p.exists():
            require(key in self.data,'unmanaged file exists; semantic merge required: '+key)
            require(sha(p)==self.data[key]['sha256'],'user modified managed file; no overwrite: '+key)
            if self.data[key]['sha256']==new:return
        if self.txn:self.txn.guard(p)
        previous=p.read_bytes() if p.exists() else None
        write_bytes(p,data);entry={'sha256':new,'installed_at':now()};journal=dict(self.data);journal[key]=entry
        try:write_json(self.path,journal)
        except Exception as e:
            # 3.2.3 (ignite 2026-09-12): the journal write failed (OneDrive held managed.json mid-promote). Disk and journal must never disagree,
            # so this put is undone before raising; the in-memory data and the on-disk journal stay as they were. Per-file journaling is kept (3.1.1 R13-03).
            try:
                if previous is None:p.unlink(missing_ok=True)
                else:write_bytes(p,previous)
            except Exception as undo:raise GateError(f'managed journal could not be written ({e}) and undoing {key} failed too ({undo}); repair by hand before re-running') from e
            raise GateError(f'managed journal could not be written ({e}); the write of {key} was undone, nothing is left unjournaled - a sync client (OneDrive) may be holding {self.path}: pause sync for this folder and retry') from e
        self.data[key]=entry
    def record_link(self,dest,src):
        self.links[str(Path(dest).absolute())]=str(Path(src).absolute());write_json(self.links_path,self.links)
    def plan_path(self,folder):
        # A managed folder and every directory above it must be absent or a real directory: a regular file or a link anywhere on that
        # chain would only surface at mkdir/put time, after earlier targets had already been written.
        folder=Path(folder).absolute()
        for q in [folder,*folder.parents]:
            require(not is_link(q),f'link on managed path refused: {q}')
            require(not q.is_file(),f'managed path is occupied by a file: {q}')
        return folder
    def plan_sync(self,folder,files):
        # Validate a whole managed folder against the files it must hold BEFORE anything is touched: the path chain, every extra (owned and
        # unchanged), every kept path (new, unchanged or an update) and no link anywhere in the tree or above it. Returns the removals.
        folder=self.plan_path(folder);keep={rel for rel,_ in files};removals=[]
        if folder.is_dir():
            for p in sorted(folder.rglob('*')):
                if p.is_dir() and not is_link(p):continue
                rel=p.relative_to(folder).as_posix();key=str(p)
                require(not is_link(p),f'link inside managed folder refused: {key}')
                if rel in keep:continue
                require(key in self.data and sha(p)==self.data[key]['sha256'],f'unmanaged or user-modified file in managed folder; move it aside: {key}')
                removals.append(p)
        for rel,data in files:
            p=folder/rel;s=self.status(p,data)
            require(s in {'new','unchanged','update'},{'symlink':'managed destination symlink refused','unmanaged-exists':'unmanaged file exists; semantic merge required','user-modified':'user modified managed file; no overwrite'}.get(s,s)+': '+str(p))
            for parent in p.parents:require(not is_link(parent),f'managed destination parent symlink refused: {parent}')
        return removals
    def sync(self,folder,files):
        # Two phases: plan_sync refuses with nothing changed; only then delete (journal follows every deletion) and put.
        removals=self.plan_sync(folder,files)
        for p in removals:
            if self.txn:self.txn.guard(p)
            p.unlink();del self.data[str(p)];write_json(self.path,self.data)
        for rel,data in files:self.put(Path(folder)/rel,data)
        folder=Path(folder).absolute()
        for d in sorted((x for x in folder.rglob('*') if x.is_dir() and not is_link(x)),reverse=True):
            if not any(d.iterdir()):d.rmdir()
        return [str(p) for p in removals]
    def remove_stale(self,folder,keep):
        # Files under a managed folder that the current source no longer ships, validated as a whole before the first deletion.
        folder=Path(folder).absolute()
        if not folder.is_dir():return []
        return self.sync(folder,[(rel,(folder/rel).read_bytes()) for rel in sorted(keep) if (folder/rel).is_file()])
    def rollback(self):
        problems=[]
        for key,target in list(self.links.items()):
            p=Path(key)
            if p.is_symlink() and str(p.resolve())==str(Path(target).resolve()):p.unlink();del self.links[key]
            elif p.exists() or p.is_symlink():problems.append(key)
            else:del self.links[key]
        write_json(self.links_path,self.links)
        for key,r in list(self.data.items())[::-1]:
            p=Path(key)
            if p.exists():
                if p.is_symlink() or sha(p)!=r['sha256']:problems.append(key);continue
                p.unlink()
            del self.data[key]
        write_json(self.path,self.data)
        return {'retained_user_modified_files':problems,'removed_only_owned_unchanged_files':True}

def packaged_skills():
    # Frontmatter name -> packaged folder, the same key stage_custom uses for the dormant catalog.
    out={}
    for d in sorted((ROOT/'skills').iterdir()):
        if d.is_dir():rid=catalogue.skill_name(d);require(rid in registry(),'unknown packaged custom skill');out[rid]=d
    return out

def skill_files(folder):return [(p.relative_to(folder).as_posix(),p.read_bytes()) for p in sorted(Path(folder).rglob('*')) if p.is_file()]
def control_ids():return [rid for rid,r in registry().items() if r['tier']=='global-control']

def stage_custom(state,txn=None):
    state=Path(state);inv=read_json(state/'catalog-state.json') if (state/'catalog-state.json').exists() else {}
    token=txn.token if txn is not None else os.urandom(6).hex()
    if txn:txn.guard(state/'catalog-state.json');txn.guard(state/'CATALOG-INDEX.md')
    for rid,d in packaged_skills().items():
        dst=state/'catalog'/rid
        if dst.exists():require(tree_hash(dst)==tree_hash(d),'custom catalog drift')
        else:
            # 3.1.2 (R14-02): copy into a staging folder that is journaled BEFORE any file can appear, then move it into place atomically; a copy that
            # fails half-way leaves only the staged folder, which the rollback removes, never a partial catalog entry. 3.1.3 (R15-02): that folder
            # carries this apply's own token and must not already exist, so the installer never deletes bytes it does not own; preflight reports any
            # leftover staging path as a conflict instead.
            tmp=dst.with_name(dst.name+'.txn-staging-'+token)
            require(not tmp.exists() and not is_link(tmp),'catalog staging path already exists; inspect and move it aside, then re-run: '+str(tmp))
            if txn:txn.created_dirs.append(tmp);txn.created_dirs.append(dst)
            dst.parent.mkdir(parents=True,exist_ok=True);shutil.copytree(d,tmp);os.replace(tmp,dst)
        inv[rid]={'id':rid,'name':rid,'identity':'VERIFIED','repo':'package','commit':'package-'+version(),'tree_hash':tree_hash(dst),'scripts_review':'PACKAGE_REVIEWED','behavior_evaluation':'LIVE_NOT_RUN'}
    write_json(state/'catalog-state.json',inv);catalogue.index(state)

def copy_skill(m,state,rid,dest):
    src,row=catalogue.usable(state,rid);dest=Path(dest);files=skill_files(src)
    # Copy bytes without changing upstream instructions. Resources the reviewed source no longer ships are removed (own unchanged bytes only),
    # after the whole destination has been validated, so the activated copy is the reviewed tree and nothing else, or nothing changes at all.
    m.sync(dest,files)
    installed=tree_hash(dest);require(installed==row['tree_hash'],'activated copy differs from the reviewed source: '+rid)
    return {'id':rid,'source_hash':row['tree_hash'],'installed_hash':installed,'location':str(dest)}

def expose_codex(m,src,dest):
    # Prefer native ~/.agents/skills link. Windows without symlink: managed mirror.
    src=Path(src);dest=Path(dest)
    if is_link(dest):require(dest.resolve()==src.resolve(),'unexpected discovery link');return 'same-source-link'
    if dest.exists():
        m.sync(dest,skill_files(src)) # mirror equals the source: stale owned files go, foreign files refuse, everything validated before any change
        require(tree_hash(src)==tree_hash(dest),'mirror drift');return 'managed-mirror'
    dest.parent.mkdir(parents=True,exist_ok=True)
    try:
        dest.symlink_to(src,target_is_directory=True)
        if m.txn:m.txn.created_links.append(dest)
        m.record_link(dest,src);return 'same-source-link'
    except (OSError,NotImplementedError):
        for p in src.rglob('*'):
            if p.is_file():m.put(dest/p.relative_to(src),p.read_bytes())
        require(tree_hash(src)==tree_hash(dest),'mirror mismatch');return 'managed-mirror'

def kit_files():
    # Persist code outside any application repo. Bytecode caches are never kit files for the code areas; under skills/ NOTHING is filtered,
    # so the attestation set and the set the skill copiers deploy are the same files (a __pycache__ entry there can never be attested and
    # therefore always refuses bootstrap).
    out=[]
    for area in KIT_AREAS:
        for p in sorted((ROOT/area).rglob('*')):
            if p.is_file() and (area=='skills' or '__pycache__' not in p.parts):out.append(p.relative_to(ROOT).as_posix())
    return out+['workflow.py']

def kit_manifest():
    # The distribution's attestation, applied to every deployment target. Unattested engine/config/tests/examples files are named and never
    # copied; a packaged skill with an unattested file, or any deployed file whose bytes differ from its line, refuses the whole bootstrap,
    # because skills reach the live discovery paths (~/.claude/skills, ~/.agents/skills, the catalog), not only the kit copy.
    names=kit_files();sums=ROOT/'SHA256SUMS'
    if not sums.is_file():return {'copied':names,'lines':None,'unlisted':[],'skill_unlisted':[],'mismatched':[]}
    lines={};expected={}
    for l in read_text(sums).splitlines():
        if l.strip():parts=l.split('  ',1);require(len(parts)==2,'malformed SHA256SUMS line: '+l);lines[parts[1]]=l;expected[parts[1]]=parts[0]
    copied=[n for n in names if n in lines];wanted=set(copied)
    return {'copied':copied,'lines':[l for n,l in lines.items() if n in wanted],'unlisted':[n for n in names if n not in lines and not n.startswith('skills/')],
      'skill_unlisted':[n for n in names if n not in lines and n.startswith('skills/')],'mismatched':[n for n in copied if sha(ROOT/n)!=expected[n]]}

def role_efforts():
    # Static candidate routing per role (never an availability claim); every value must exist in the account plan.
    out={};models=plan()['models']
    for name,r in roles()['roles'].items():
        eff=r.get('effort');require(isinstance(eff,dict),'roles.json: effort object missing for '+name)
        # Cursor has its own column (3.0.7); since 3.1.0 every role points at the Cursor auto-selector entry (Philip 2026-09-08: Cursor runs Auto only), never at a fixed backend or the Claude column.
        require(isinstance(r.get('cursor'),str) and r['cursor'] in models,'roles.json: cursor model missing or not in account plan for '+name)
        from .gates import cursor_route_error # the same machine-readable policy the bundle gate applies (3.0.8, R7-02; Auto only since 3.1.0)
        reason=cursor_route_error(name,r['cursor'],models);require(reason is None,'roles.json: Cursor route refused for pw-'+name+': '+str(reason))
        from .gates import codex_route_error
        reason=codex_route_error(name,r['codex']);require(reason is None,'roles.json: Codex route refused for pw-'+name+': '+str(reason))
        for platform,mid in [('claude',r['claude']),('codex',r['codex']),('cursor',r['cursor'])]:
            require(eff.get(platform) in models[mid]['efforts'],f'role effort not in account plan: pw-{name}/{platform}')
            from .gates import effort_floor_error # 3.1.15: the same floor the bundle gate applies
            reason=effort_floor_error(mid,eff.get(platform),models);require(reason is None,f'roles.json: pw-{name}/{platform} '+str(reason))
        out[name]=eff
    return out

def agent_files(home,state):
    """Native adapters for the eight roles as (path, bytes). Read-only previews: the dispatch runner grants worker tools per contract."""
    import yaml
    home=Path(home);state=Path(state);efforts=role_efforts();out=[]
    for name,r in roles()['roles'].items():
        ident='pw-'+name;eff=efforts[name]
        instructions=r['purpose']+'\nThis global adapter is source-read-only. For an actual writer the parent MUST use the approved dispatch runner or native isolated-worktree contract, not flip this global permission.\nRead the global contract and approved bundle. Skills are selected by phase, never preloaded wholesale. Return source references and evidence. No Mythos.\n'
        cc={'name':ident,'description':r['purpose'],'model':r['claude'],'effort':eff['claude'],'tools':['Read','Glob','Grep'],'permissionMode':'plan','maxTurns':20}
        if name=='researcher':cc['tools']+=['WebSearch','WebFetch']
        cc['tools']=','.join(cc['tools'])
        out.append((home/'.claude/agents'/(ident+'.md'),('---\n'+yaml.safe_dump(cc,sort_keys=False)+'---\n'+instructions).encode()))
        c='name = '+json.dumps(ident)+'\ndescription = '+json.dumps(r['purpose'])+'\nmodel = '+json.dumps(r['codex'])+'\nmodel_reasoning_effort = '+json.dumps(eff['codex'])+'\nsandbox_mode = "read-only"\ndeveloper_instructions = '+json.dumps(instructions)+'\n'
        # An isolated Codex writer is launched by runner, not unsafe global write defaults.
        out.append((home/'.codex/agents'/(ident+'.toml'),c.encode()))
        cm=plan()['models'][r['cursor']]
        if cm.get('kind')=='auto-selector':cur={'name':ident,'description':r['purpose'],'model':'inherit','readonly':True} # 3.1.0: Cursor runs Auto; the subagent inherits the session's selector (native `inherit`), no fixed backend, effort or speed suffix; readonly stays
        else:cur={'name':ident,'description':r['purpose'],'model':cm.get('cursor_id',r['cursor'])+'[effort='+eff['cursor']+']','readonly':True} # a fixed Cursor route (not a kit route since 3.1.0; kept for the generator's generality)
        out.append((home/'.cursor/agents'/(ident+'.md'),('---\n'+yaml.safe_dump(cur,sort_keys=False)+'---\n'+instructions).encode()))
    out.append((state/'CURSOR-USER-RULE.txt',(ROOT/'templates/CURSOR-USER-RULE.txt').read_bytes()))
    # Do not overwrite config.toml wholesale; explicit snippet can be merged by the native platform (or used verbatim as a `--profile` file).
    # approval_policy "untrusted" is refused at config load by Codex CLI 0.153.3 ("no longer supported; remove this setting"); on-request is the interactive policy it still accepts.
    out.append((state/'CODEX-CONFIG-SNIPPET.toml',b'model = "gpt-6-astra"\nmodel_reasoning_effort = "high"\napproval_policy = "on-request"\nsandbox_mode = "read-only"\n'))
    return out

def generate_agents(home,state,m):
    for p,data in agent_files(home,state):m.put(p,data)

def planned_writes(home,state):
    """Every managed write of bootstrap --apply, in order: the preview classifies this list and apply puts it."""
    home=Path(home);state=Path(state);k=kit_manifest();out=[(state/'kit'/n,(ROOT/n).read_bytes()) for n in k['copied']]
    global_text=read_text(ROOT/'templates/GLOBAL-AGENTS.md').replace('{{STATE}}',state.as_posix())
    out.append((state/'global/AGENTS.md',(HEADER+global_text).encode()))
    # Global governance is installed BEFORE upstream process methods are activated.
    out.append((home/'.claude/CLAUDE.md',(HEADER+'@'+(state/'global/AGENTS.md').as_posix()+'\n\n'+read_text(ROOT/'templates/CLAUDE-ADDENDUM.md')).encode()))
    out.append((home/'.codex/AGENTS.md',(HEADER+global_text).encode()))
    folders=packaged_skills()
    for rid in control_ids():
        require(rid in folders,'packaged control skill missing: '+rid)
        out+=[(home/'.claude/skills'/rid/rel,data) for rel,data in skill_files(folders[rid])]
    out+=agent_files(home,state)
    if k['lines'] is not None:out.append((state/'kit/SHA256SUMS',('\n'.join(k['lines'])+'\n').encode()))
    return out

def preflight(home,state):
    """Classify every planned write and discovery link before anything is written -> (plan rows, conflicts)."""
    home=Path(home).resolve();state=Path(state);m=Managed(state);rows=[];conflicts=[];links={}
    def blocked_parent(p):
        # First ancestor (below home) a managed write cannot go through: a link, or a regular file sitting where a directory must be.
        for q in p.parents:
            if q==home or not q.is_relative_to(home):return None,None
            if q not in links:links[q]='symlink-parent' if is_link(q) else 'file-in-path' if q.is_file() else None
            if links[q]:return links[q],q
        return None,None
    def add(path,status,detail=None):
        rows.append({'path':str(path),'status':status})
        if status in HINTS:conflicts.append({'path':str(path),'status':status,'hint':HINTS[status]+(': '+str(detail) if detail else '')})
    def classify(p,data):st,q=blocked_parent(p);add(p,st or m.status(p,data),q)
    for p,data in planned_writes(home,state):classify(p,data)
    k=kit_manifest()
    for n in k['skill_unlisted']:conflicts.append({'path':str(ROOT/n),'status':'unattested-skill-file','hint':HINTS['unattested-skill-file']})
    for n in k['mismatched']:conflicts.append({'path':str(ROOT/n),'status':'checksum-mismatch','hint':HINTS['checksum-mismatch']})
    def extras(folder,keep):
        # Files an earlier version left in a managed folder: journaled unchanged bytes are removed by apply ('stale-managed'); anything else is foreign.
        foreign=[]
        for x in sorted(Path(folder).rglob('*')) if Path(folder).is_dir() else []:
            if x.is_dir() and not is_link(x):continue
            rel=x.relative_to(folder).as_posix();key=str(x.absolute())
            if rel in keep and not is_link(x):continue
            if not is_link(x) and key in m.data and sha(x)==m.data[key]['sha256']:rows.append({'path':key,'status':'stale-managed'})
            else:foreign.append(x)
        return foreign
    folders=packaged_skills()
    for rid in control_ids():
        mirror=dict(skill_files(folders[rid]));src=home/'.claude/skills'/rid;dest=home/'.agents/skills'/rid
        if src.is_dir() and not is_link(src):
            for x in extras(src,set(mirror)):add(x,'unmanaged-extra')
        if is_link(dest):add(dest,'same-source-link' if dest.resolve()==src.resolve() else 'unexpected-link')
        elif dest.exists():
            for rel,data in mirror.items():classify(dest/rel,data)
            foreign=extras(dest,set(mirror)) if dest.is_dir() and not is_link(dest) else [dest]
            add(dest,'mirror-drift' if foreign else 'managed-mirror',foreign and foreign[0])
        else:st,q=blocked_parent(dest);add(dest,st or 'new-link-or-mirror',q)
    catalog=state/'catalog'
    if catalog.is_dir() and not is_link(catalog):
        # 3.1.3 (R15-02): a leftover staging folder (interrupted apply) or anything of the user's using that reserved name blocks the apply and is
        # named here; it is never removed by the installer.
        for x in sorted(catalog.iterdir()):
            if '.txn-staging' in x.name:conflicts.append({'path':str(x),'status':'stale-staging','hint':HINTS['stale-staging']})
    for rid,d in folders.items():
        dst=state/'catalog'/rid
        if dst.exists():
            try:drift=is_link(dst) or tree_hash(dst)!=tree_hash(d)
            except GateError:drift=True
            if drift:conflicts.append({'path':str(dst),'status':'custom-catalog-drift','hint':HINTS['custom-catalog-drift']})
    if not (ROOT/'SHA256SUMS').is_file():conflicts.append({'path':str(ROOT/'SHA256SUMS'),'status':'missing-checksum-manifest','hint':HINTS['missing-checksum-manifest']})
    return rows,conflicts

def bootstrap(home,apply=False):
    home=Path(home).resolve();state=home/'.ai-dev-workflow';require(home.is_dir(),'home must exist')
    if os.environ.get('CODEX_HOME') and home==Path.home().resolve():require(Path(os.environ['CODEX_HOME']).resolve()==home/'.codex','custom CODEX_HOME requires a separate adapter plan')
    rows,conflicts=preflight(home,state);k=kit_manifest()
    if not apply:return {'status':'PREVIEW','home':str(home),'will_write':[r['path'] for r in rows if r['status'] not in SKIP|{'stale-managed'}],'will_remove':[r['path'] for r in rows if r['status']=='stale-managed'],'unchanged':sum(r['status']=='unchanged' for r in rows),'conflicts':conflicts,'requires':[str(ROOT/'SHA256SUMS')],'unlisted':k['unlisted'],'no_model_calls':True}
    if conflicts:c=conflicts[0];raise GateError(f"bootstrap preflight found {len(conflicts)} conflict(s); nothing written. First: {c['status']} {c['path']} -- {c['hint']}")
    m=Managed(state);folders=packaged_skills();txn=Txn();m.txn=txn;txn.guard(m.path);txn.guard(m.links_path);txn.guard(state/'bootstrap.json')
    # 3.1.1 (Codex R13-03): the apply is a transaction. Every write and delete below is journaled first; any failure restores the pre-apply bytes and
    # managed state, so an interrupted upgrade never leaves a mixed-version deployment behind.
    try:
        for p,data in planned_writes(home,state):m.put(p,data)
        for rid in control_ids():m.remove_stale(home/'.claude/skills'/rid,{rel for rel,_ in skill_files(folders[rid])}) # owned files an older version shipped
        stage_custom(state,txn)
        for rid in control_ids():expose_codex(m,home/'.claude/skills'/rid,home/'.agents/skills'/rid)
        import platform
        kit={'source_root':str(ROOT),'version':version(),'interpreter':sys.executable,'python':platform.python_version(),'files':len(k['copied']),'checksums_listed':len(k['lines']),'unlisted':k['unlisted']}
        report={'status':'FILES_PREPARED','source_stage':'UPSTREAM_NOT_FETCHED','platform_discovery':'NOT_RUN','account_models':'NOT_VERIFIED','next':'fetch and review sources; activate; restart each platform; record live evidence','kit':kit,'created_at':now()}
        write_json(state/'bootstrap.json',report)
    except BaseException as e:
        # 3.1.3 (Codex R15-03): the recovery record is written even when the rollback itself fails or cannot verify a path; an exception in here
        # must never swallow the INCOMPLETE report.
        try:problems=txn.rollback()
        except BaseException as rb:problems=[{'path':str(state),'error':'rollback itself raised '+type(rb).__name__+': '+str(rb)}]
        m.txn=None
        if problems:
            journal=state/'.txn-failed.json'
            try:
                journal.parent.mkdir(parents=True,exist_ok=True)
                journal.write_bytes((json.dumps({'failed_at':now(),'error':str(e) or type(e).__name__,'restore_problems':problems,'note':'manual recovery needed; verify-package on the deployed kit copy and doctor will show the remaining drift'},ensure_ascii=False,indent=2)+'\n').encode())
                where=str(journal)
            except OSError as je:where='could NOT be written ('+str(je)+')'
            raise GateError(f'bootstrap apply failed ({type(e).__name__}: {e}); rollback INCOMPLETE for {len(problems)} path(s), journal: {where}') from e
        st=getattr(txn,'stats',{})
        raise GateError(f"bootstrap apply failed ({type(e).__name__}: {e}); every write of this apply was rolled back and verified ({st.get('restored',0)} file(s) restored, {st.get('removed_files',0)} new file(s), {st.get('removed_dirs',0)} folder(s) and {st.get('removed_links',0)} link(s) removed); the previous deployment and its managed state are intact") from e
    m.txn=None
    return report

def plan_skill(m,state,rid,dest,mirror):
    # Dry validation of an activation target and its Codex mirror: foreign or user-modified files and links refuse before anything is touched.
    src,row=catalogue.usable(state,rid);files=skill_files(src);m.plan_sync(dest,files);mirror=Path(mirror)
    if is_link(mirror):require(mirror.resolve()==Path(dest).resolve(),'unexpected discovery link')
    elif mirror.exists():m.plan_sync(mirror,files)
    else:m.plan_path(mirror) # a mirror that does not exist yet still needs a clean path chain (no file or link above it)

def activate_core(home):
    home=Path(home).resolve();state=home/'.ai-dev-workflow';m=Managed(state)
    ids=[x for x,r in registry().items() if r['tier']=='global-method']
    for rid in ids:catalogue.usable(state,rid) # Whole core must be staged before any activation.
    for rid in ids:plan_skill(m,state,rid,home/'.claude/skills'/rid,home/'.agents/skills'/rid) # every destination validated before any file changes
    result=[]
    for rid in ids:
        dest=home/'.claude/skills'/rid;result.append(copy_skill(m,state,rid,dest));expose_codex(m,dest,home/'.agents/skills'/rid)
    write_json(state/'activated-core.json',{'records':result,'native_discovery':'NOT_RUN'});return result

def init_project(repo,home,mode,platform):
    repo=Path(repo).resolve();require(git_root(repo)==repo,'run from repository root');_check_mode_platform(mode,platform)
    state=repo/'.ai/SETUP-STATE.json'
    if state.exists():return {'status':'ALREADY_INITIALIZED','state':read_json(state),'changed':False}
    require(clean(repo),'project has uncommitted changes; inspect before setup')
    # Empty Git repo accepted: caller must commit governance before selecting baseline.
    for target in ['AGENTS.md','CLAUDE.md','.ai','docs/ai']:
        require(not (repo/target).exists(),'existing project governance requires semantic merge: '+target)
    brain,reviewer={'claude':('Claude','Codex'),'codex':('Codex','Claude')}.get(platform,('Claude or Codex (the brain named by the approved bundle)','the other of Claude/Codex'))
    shared=read_text(ROOT/'templates/PROJECT-AGENTS.md').replace('{{BRAIN}}',brain).replace('{{REVIEWER}}',reviewer) # 3.1.1 (R13-04): the managed project contract follows the recorded primary platform, both cross directions
    write_bytes(repo/'AGENTS.md',shared.encode());write_bytes(repo/'CLAUDE.md',('@AGENTS.md\n\n'+read_text(ROOT/'templates/CLAUDE-ADDENDUM.md')).encode())
    for name in ['BRIEF','VOICE','CLAIMS','EVIDENCE','RIGHTS','TRACEABILITY']:
        text='# '+name+'\n\nNo approved facts or assets yet. Populate from user-provided evidence before publication.\n'
        write_bytes(repo/'docs/ai'/(name+'.md'),text.encode())
    setup={'schema':1,'version':version(),'mode':mode,'primary_platform':platform,'write_owner':None,'phase':'discovery','initialized_at':now(),'live_acceptance':'NOT_RUN'}
    write_json(state,setup);write_json(repo/'.ai/CURRENT-STATE.json',{'next':'propose and approve a phase bundle; an active promotion is recorded in .ai/local/PROMOTED.json','facts':[],'decisions':[],'completed':[]})
    # Local receipts and machine paths never committed.
    ignore='\n# Philip workflow machine-local outputs\n.ai/local/\n.agents/skills/\n.claude/skills/\n.codex/config.toml\n'
    # User-owned bytes are appended verbatim (their codec and line endings are not ours to decode or rewrite).
    p=repo/'.gitignore';original=p.read_bytes() if p.exists() else b'';write_bytes(p,original+ignore.encode())
    out={'status':'PROJECT_SCAFFOLD_CREATED','commit':'NOT_CREATED; review and commit locally','application_code':'NOT_TOUCHED'}
    w=sync_folder_warning(repo)
    if w:out['onedrive_warning']=w # 3.2.1
    return out

def draft_bundle(repo,platform=None,mode=None):
    """Discovery draft bound to the project's recorded mode/primary platform; explicit arguments override and never write back."""
    repo=Path(repo).resolve();require(git_root(repo)==repo,'run from repository root')
    state=repo/'.ai/SETUP-STATE.json';require(state.is_file(),'run init first: .ai/SETUP-STATE.json missing');setup=read_json(state)
    mode=mode or setup.get('mode');platform=platform or setup.get('primary_platform');_check_mode_platform(mode,platform)
    rs=plan()['route_strategy'];mid,eff={'claude':rs['claude_primary'],'codex':rs['codex_primary'],'cursor':rs['cursor_auto']}[platform].split('/') # 3.1.0: model AND effort come from the route strategy (a Cursor project starts on the Auto selector); the generated draft now matches the policy file
    return {'schema':1,'id':'project-discovery','repo':str(repo),'base_sha':head(repo),'mode':mode,'phase':'discovery','trust':'owned-private','data_policy':{'classification':'unreviewed','sensitive_data_reviewed':False,'approved_surfaces':[],'consent_evidence':''},'goal':'Confirm project purpose, constraints and acceptance before implementation','selections':[{'id':'capability-router','phase':'discovery','surface':'project','operation':'method'}],'agents':[{'id':'main','role':'control-tower','platform':platform,'permission':'read-only','model':mid,'effort':eff}],'acceptance':[{'id':'brief-review','type':'human-review','criterion':'Philip confirms scope and remaining decisions'}],'approved':False,'cost':{'api_paid':False,'auto_topup':False},'stop_conditions':['material scope change','unknown rights or secrets','permission denial']}

NOT_MATERIALISED={'project-tool-profile':'tool profile: a configuration status, not a skill; bind its commands in bundle acceptance and run workflow.py acceptance --execute',
 'platform-capability':'platform capability: enabled natively on the platform, not materialised by promote',
 'global-method':'global skill: installed by activate-core, not projected per project','global-control':'global skill: installed by bootstrap, not projected per project'}
def resident_note(r):return 'project-resident skill: lives at '+str(r.get('path_hint')).strip('/')+'/SKILL.md in the repository at the bundle base_sha; nothing staged or projected, the worker opens it at that path (3.2.0)'

def promote(home,repo,bundle,receipt,availability):
    from .gates import authorize,validate
    repo=Path(repo).resolve();authorize(bundle,receipt,availability,repo)
    # 3.1.1 (R13-02): promotion switches the active execution grant of this checkout; it waits for a running dispatcher and names unfinished worktrees of the bundle it supersedes.
    require(not (repo/'.ai/local/DISPATCH.lock').exists(),'active dispatcher lock present (.ai/local/DISPATCH.lock): wait for the running worker to finish or cancel it before promoting another bundle')
    ids=validate(bundle)['active_ids'];state=Path(home).resolve()/'.ai-dev-workflow';reg=registry()
    requested=[rid for rid in ids if reg[rid]['tier'] in PROJECT_TIERS and not project_resident(reg[rid])] # 3.2.0: a project-resident skill is already in the repository
    # Never silent: every active id that is not a projected project skill is recorded with its tier instead of being dropped.
    dropped=[{'id':rid,'tier':reg[rid]['tier'],'status':'NOT_MATERIALISED','note':resident_note(reg[rid]) if project_resident(reg[rid]) else NOT_MATERIALISED.get(reg[rid]['tier'],'not a project skill; promote materialises nothing for it')} for rid in ids if rid not in requested]
    for rid in requested:catalogue.usable(state,rid)
    m=Managed(repo/'.ai/local');result=[]
    previous=read_json(repo/'.ai/local/PROMOTED.json') if (repo/'.ai/local/PROMOTED.json').exists() else {}
    # Preflight every old directory before deleting any. Remove only our exact unchanged projection.
    for r in previous.get('records',[]):
        p=repo/'.claude/skills'/r['id'];require(p.exists() and tree_hash(p)==r['installed_hash'],'project skill changed; refuse phase promotion')
        link=repo/'.agents/skills'/r['id']
        require(not link.exists() or (link.is_symlink() and link.resolve()==p.resolve()) or tree_hash(link)==r['installed_hash'],'project Codex mirror changed')
    for rid in requested:plan_skill(m,state,rid,repo/'.claude/skills'/rid,repo/'.agents/skills'/rid) # validated before the demotion below deletes anything
    for r in previous.get('records',[]):
        if r['id'] in requested:continue
        p=repo/'.claude/skills'/r['id'];link=repo/'.agents/skills'/r['id']
        if link.is_symlink():link.unlink();m.links.pop(str(link.absolute()),None)
        elif link.exists():rmtree_force(link) # 3.2.1: a read-only file (Windows R attribute, copytree keeps mode bits) stopped a bare rmtree half-way on the first real dispatch
        rmtree_force(p)
        # 3.2.1: a deletion that silently leaves bytes behind (cloud-sync lock, R attribute) is not a demotion; refuse before the managed state is rewritten, so the old promotion record still describes the disk.
        left=[str(x) for x in (p,link) if x.is_symlink() or x.exists()]
        require(not left,'demotion of the previous projection left paths still present (read-only attribute or a sync client holding them?): '+', '.join(left)+'; clear them by hand, then re-promote')
        for k in list(m.data):
            if Path(k).is_relative_to(p) or Path(k).is_relative_to(link):del m.data[k]
    write_json(m.path,m.data);write_json(m.links_path,m.links)
    for rid in requested:
        dst=repo/'.claude/skills'/rid;result.append(copy_skill(m,state,rid,dst));expose_codex(m,dst,repo/'.agents/skills'/rid)
    owner=next((a['id'] for a in bundle['agents'] if a['permission']=='primary-writer'),None)
    superseded=None
    if previous and previous.get('bundle_digest') and previous.get('bundle_digest')!=digest(bundle):
        unfinished=[a['id'] for a in (previous.get('bundle') or {}).get('agents',[]) if a.get('permission')=='isolated-writer' and a.get('worktree') and Path(a['worktree']).exists()]
        superseded={'bundle_digest':previous['bundle_digest'],'phase':previous.get('phase'),'unfinished_worktrees':unfinished}
    # Machine-local active contract (git-ignored, atomic write): new sessions read it; tracked scaffold files and HEAD stay untouched.
    write_json(repo/'.ai/local/PROMOTED.json',{'schema':1,'bundle_digest':digest(bundle),'bundle':bundle,'phase':bundle['phase'],'mode':bundle['mode'],'base_sha':bundle['base_sha'],'write_owner':owner,'active_ids':ids,'records':result,'not_materialised':dropped,'reload_required':True,'promoted_at':now(),'supersedes':superseded})
    return {'status':'PROMOTED','records':result,'not_materialised':dropped,'reload_required':True,'supersedes':superseded}

def doctor(home):
    import platform
    home=Path(home).resolve();state=home/'.ai-dev-workflow'
    found={name:shutil.which(name) for name in ['git','claude','codex','agent','node']}
    env_keys=[k for k in ['ANTHROPIC_API_KEY','OPENAI_API_KEY','CLAUDE_CODE_USE_BEDROCK','CLAUDE_CODE_USE_VERTEX','CODEX_HOME'] if os.environ.get(k)]
    report={'os':platform.platform(),'python':platform.python_version(),'home':str(home),'binaries':found,'environment_keys_present':env_keys,'secret_values':'NEVER_RECORDED','models':'LIVE_VERIFY_REQUIRED','native_discovery':'NOT_RUN','account_plan':plan()['plans'],'mythos':'DISABLED','state_exists':state.exists()}
    w=sync_folder_warning(home)
    if w:report['onedrive_warning']=w # 3.2.1
    if state.exists():
        owned=Managed(state).data;report['managed_drift']=[k for k,v in owned.items() if not Path(k).is_file() or sha(k)!=v['sha256']]
        boot=state/'bootstrap.json';report['kit']=read_json(boot).get('kit','NOT_RECORDED') if boot.is_file() else 'NOT_RECORDED'
        # Observed result of the deployed copy's own checksum list; a failure is reported verbatim, never synthesised into a pass.
        try:report['kit_verification']=verify_package(state/'kit')['status']
        except (GateError,ValueError) as e:report['kit_verification']='BLOCKED: '+(str(e) or type(e).__name__)
    return report
