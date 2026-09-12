"""Trusted-repo dispatch. Worktrees + native restrictions + postchecks, NOT a hostile-code sandbox."""
from __future__ import annotations
import os,signal,subprocess,time,shutil
from pathlib import Path
from .core import *
from .gates import authorize,validate,grant_error,cli_error

BILLING_KEYS=['ANTHROPIC_API_KEY','OPENAI_API_KEY','CLAUDE_CODE_USE_BEDROCK','CLAUDE_CODE_USE_VERTEX','CLAUDE_CODE_USE_FOUNDRY','CODEX_API_KEY','ANTHROPIC_BASE_URL','OPENAI_BASE_URL']
PROJECTION_DIRS=['.claude/skills','.agents/skills'] # native skill discovery roots inside a worktree (Claude; Codex/agents)

def native_argv(agent,executable):
    writer=agent['permission']=='isolated-writer'
    if agent['platform']=='codex':
        return [executable,'-a','never','exec','--sandbox','workspace-write' if writer else 'read-only','-C',str(agent['worktree']),'-m',agent['model'],'-c','model_reasoning_effort="'+agent['effort']+'"','-c','sandbox_workspace_write.network_access=false','--json','-']
    if agent['platform']=='claude':
        tools='Read,Glob,Grep,Edit,Write' if writer else 'Read,Glob,Grep'
        # Headless -p cannot answer permission prompts, so ask-each-time ('default'/'manual') silently denies every Edit/Write.
        # acceptEdits auto-approves file edits inside cwd (the approved worktree) only; no bypass mode and no --allowedTools.
        return [executable,'-p','--model',agent['model'],'--effort',agent['effort'],'--permission-mode','acceptEdits' if writer else 'plan','--tools',tools,'--max-turns','20','--output-format','json']
    raise GateError('Cursor dispatch is IDE-native; no invented Cursor CLI execution adapter')

TIMEOUT_CAP=3600
def check_timeout(timeout):
    # 3.2.1: one bound, checked at the dispatch/acceptance entry before any lock, worktree, branch or log directory exists (process() keeps it as a last line of defence).
    require(type(timeout) in {int,float} and 0<timeout<=TIMEOUT_CAP,f'timeout must be a number of seconds between 1 and {TIMEOUT_CAP} (got {timeout!r}); nothing was created')

def process(argv,cwd,prompt,timeout,env=None,cancel_path=None):
    check_timeout(timeout);argv=resolve_argv0(argv,cwd) # 3.2.2: a relative argv[0] is resolved against the command cwd, never the parent's
    kwargs={'start_new_session':True} if os.name!='nt' else {'creationflags':subprocess.CREATE_NEW_PROCESS_GROUP}
    # Files avoid pipe deadlock when a worker generates more than OS pipe capacity.
    import tempfile
    with tempfile.TemporaryFile() as stdout,tempfile.TemporaryFile() as stderr,tempfile.TemporaryFile() as stdin:
        stdin.write(prompt.encode());stdin.seek(0)
        try:p=subprocess.Popen(argv,cwd=cwd,stdin=stdin,stdout=stdout,stderr=stderr,env=env,**kwargs)
        except FileNotFoundError as e:raise GateError(f'executable not found: {argv[0]} (cwd {Path(cwd).resolve()}): {e}') # 3.2.2
        start=time.monotonic();status=None
        while p.poll() is None:
            if cancel_path and Path(cancel_path).exists():status='CANCELLED';break
            if time.monotonic()-start>timeout:status='TIMEOUT';break
            time.sleep(.03)
        if status:
            if os.name=='nt':subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],capture_output=True,timeout=10)
            else:
                try:os.killpg(p.pid,signal.SIGTERM)
                except ProcessLookupError:pass
            try:p.wait(timeout=3)
            except subprocess.TimeoutExpired:
                if os.name!='nt':
                    try:os.killpg(p.pid,signal.SIGKILL)
                    except ProcessLookupError:pass
                else:p.kill()
                p.wait()
        stdout.seek(0);stderr.seek(0)
        return {'status':status or ('EXIT_ZERO' if p.returncode==0 else 'WORKER_FAILED'),'exit_code':p.returncode,'stdout':stdout.read(2_000_000).decode(errors='replace'),'stderr':stderr.read(100_000).decode(errors='replace'),'duration_seconds':round(time.monotonic()-start,3)}

def changed(repo,baseline):
    data=git(repo,'diff','--name-only','-z',baseline).stdout
    paths=[x for x in data.split('\0') if x]
    paths += [x for x in git(repo,'ls-files','--others','--exclude-standard','-z').stdout.split('\0') if x]
    return sorted(set(paths))

def ignorecase(repo):
    # Git records core.ignorecase=true for a checkout on a case-insensitive filesystem (Windows, macOS default): path comparisons must fold there.
    out=git(repo,'config','--get','core.ignorecase',check=False).stdout.strip().lower()
    return out=='true' if out else os.name=='nt'

def fold(s,ic):return s.casefold() if ic else s

def ignored_protected(repo,protected,projected=()):
    # changed() honours --exclude-standard, yet init_project ignores .ai/local/, .claude/skills/, .agents/skills/ and .codex/config.toml,
    # all inside PROTECTED. Enumerate ignored paths at directory granularity and match by static prefix only: git output may carry
    # '[slug]' names or nested repositories ('dir/') that relpath() rejects, and a collapsed directory is never traversed (junctions
    # included). Entries under a projected prefix are parent inputs verified by projection_check. On a case-insensitive checkout the
    # comparison is case-folded ('.CLAUDE/' is '.claude/'). .git/** is never listed by ls-files and stays unenforced here.
    ic=ignorecase(repo);prefixes=[fold(x.split('*',1)[0].rstrip('/'),ic) for x in [*PROTECTED,*protected]];skip=[fold(x.rstrip('/'),ic) for x in projected]
    queue=[x for x in git(repo,'ls-files','--others','--ignored','--exclude-standard','--directory','-z').stdout.split('\0') if x];seen=set();hits=[]
    while queue:
        e=queue.pop(0);s=fold(e.rstrip('/'),ic)
        if e in seen or any(s==p or s.startswith(p+'/') for p in skip):continue
        seen.add(e)
        if e.endswith('/') and any(p.startswith(s+'/') for p in skip):
            # An ignored directory holding a projected input: look one level down, never through the projected tree itself.
            queue+=[e.rstrip('/')+'/'+c.name+('/' if c.is_dir() else '') for c in sorted(Path(repo,e.rstrip('/')).iterdir())];continue
        # An ignored directory that swallows a narrower protected glob counts as a hit (fail-closed).
        if any(p=='' or s==p or s.startswith(p+'/') or (e.endswith('/') and p.startswith(s+'/')) for p in prefixes):hits.append(e)
    return hits

def inspect(repo,baseline,allowed,protected,projected=()):
    ic=ignorecase(repo);files=changed(repo,baseline);violations=[]
    for f in files:
        if not allowed_change(f,allowed,protected,ic):violations.append({'path':f,'reason':'outside assigned scope or protected'})
        p=Path(repo)/f
        if p.is_symlink():violations.append({'path':f,'reason':'symlink created'})
    hidden=ignored_protected(repo,protected,projected)
    for e in hidden:
        violations.append({'path':e,'reason':'git-ignored path under protected pattern'});p=Path(repo)/e.rstrip('/')
        if p.is_symlink():violations.append({'path':e,'reason':'symlink created'})
        elif is_link(p):violations.append({'path':e,'reason':'junction created'})
    return {'status':'SCOPE_VIOLATION' if violations else 'DIFF_SCOPE_PASS','files':files,'violations':violations,'ignored_protected':hidden,'head':head(repo),'baseline':baseline}

def projection_path(repo,worker_id):return Path(repo)/'.ai/local/worker-runs'/(worker_id+'.projection.json')
def projected_paths(repo,worker_id):
    p=projection_path(repo,worker_id);return [x for r in read_json(p)['records'] for x in r['paths']] if p.is_file() else []

def projection_preflight(repo,bundle):
    # Runs before any worktree/branch exists, so a missing, stale or drifted promotion leaves no half-prepared worker behind.
    reg=registry();ids=[rid for rid in validate(bundle)['active_ids'] if reg[rid]['tier'] in PROJECT_TIERS and not project_resident(reg[rid])] # 3.2.0: same set promote projects
    if not ids:return []
    p=Path(repo)/'.ai/local/PROMOTED.json';promoted=read_json(p) if p.is_file() else {} # legacy 3.0.0 shape (bundle_digest/records) suffices
    records=promoted.get('records') or []
    require(promoted.get('bundle_digest')==digest(bundle) and sorted(r['id'] for r in records)==ids,'promote the approved bundle before dispatch')
    for r in records:
        src=Path(repo)/'.claude/skills'/r['id']
        require(src.is_dir() and tree_hash(src)==r['installed_hash'],'promoted project skill changed since promotion; re-promote before dispatch: '+r['id'])
    return [{'id':r['id'],'tree_hash':r['installed_hash']} for r in records]

def project_skills(repo,wt,verified):
    # Real copies of the parent's hash-verified promoted skills (never links), re-hashed after the copy.
    records=[]
    for v in verified:
        src=Path(repo)/'.claude/skills'/v['id'];paths=[]
        for d in PROJECTION_DIRS:
            dst=Path(wt)/d/v['id']
            if not dst.exists():shutil.copytree(src,dst,symlinks=False)
            require(tree_hash(dst)==v['tree_hash'],'projected input differs from the promoted skill: '+d+'/'+v['id']);paths.append(d+'/'+v['id'])
        records.append({'id':v['id'],'tree_hash':v['tree_hash'],'paths':paths})
    # Projected inputs must stay invisible to Git: they can never enter the worker branch or be misread as worker output.
    require(not records or clean(wt),'projected inputs must be git-ignored in the worker worktree')
    return records

def projection_check(repo,worker_id,wt):
    p=projection_path(repo,worker_id)
    if not p.is_file():return {'status':'NO_PROJECTION','violations':[]}
    violations=[]
    for r in read_json(p)['records']:
        for rel in r['paths']:
            d=Path(wt)/rel
            try:ok=d.is_dir() and not is_link(d) and tree_hash(d)==r['tree_hash']
            except GateError:ok=False # symlink or .git content inside the projected tree
            if not ok:violations.append({'path':rel,'reason':'projected input modified, replaced or removed'})
    return {'status':'PROJECTION_TAMPERED' if violations else 'PROJECTION_INTACT','violations':violations}

def permission_denials(stdout):
    # Best-effort read of the native JSON result (one document, or one object per line); the saved transcript stays authoritative.
    found=None
    for chunk in [stdout,*stdout.splitlines()]:
        try:obj=json.loads(chunk)
        except ValueError:continue
        for item in (obj if isinstance(obj,list) else [obj]):
            if isinstance(item,dict) and isinstance(item.get('permission_denials'),list):found=item['permission_denials']
    return found if found is not None else 'NOT_PARSED'

def inspect_worker(repo,bundle,worker_id):
    """Standalone audit entry (workflow.py inspect-worker): scope check, projection integrity and projection-record consistency together,
    so a modified, missing or foreign projected input can never surface as a plain DIFF_SCOPE_PASS."""
    repo=Path(repo).resolve();a=next((x for x in bundle['agents'] if x['id']==worker_id),None);require(a and a['permission']=='isolated-writer','named isolated writer required')
    p=projection_path(repo,worker_id);record=read_json(p) if p.is_file() else None;problems=[]
    if record and (record.get('bundle_digest')!=digest(bundle) or record.get('worker_id')!=worker_id or Path(record.get('worktree','')).resolve()!=Path(a['worktree']).resolve()):
        problems.append({'path':str(p),'reason':'projection record belongs to another bundle, worker or worktree'})
    paths=[] if problems else [x for r in (record or {}).get('records',[]) for x in r['paths']] # a mismatched record exempts nothing
    scope=inspect(a['worktree'],a['fork_point_sha'],a['allowed_paths'],a['protected_paths'],projected=paths)
    projection=projection_check(repo,worker_id,a['worktree']);violations=scope.get('violations',[])+problems+projection['violations']
    return dict(scope,violations=violations,projection=projection,status='SCOPE_VIOLATION' if violations else 'DIFF_SCOPE_PASS')

GLOBAL_TIERS={'global-method','global-control'} # installed once per home by bootstrap/activate-core, never projected into a worktree
GLOBAL_SKILL_DIR={'claude':'.claude/skills','codex':'.agents/skills'} # the native discovery root each worker platform actually reads
def method_inputs(bundle,a,home=None):
    # 3.1.9 (Codex re-review of 3.1.8, B2): only project tiers are projected (project_skills), so an active global skill used to reach the worker
    # as an id and an operation with no path at all, which the shared contract's dispatch rule forbids. Installation is reported here; the
    # preview never refuses on it, --execute does (3.1.11, Codex review of 3.1.9): 'open each at its path' cannot be honoured for an absent file.
    home=Path(home).resolve() if home else Path.home();reg=registry();root=GLOBAL_SKILL_DIR.get(a['platform'],'.agents/skills');out=[] # resolved: a relative home must not leak a relative path into the prompt
    for s in bundle['selections']:
        if s['phase']==bundle['phase'] and reg[s['id']]['tier'] in GLOBAL_TIERS:
            p=home/root/s['id']/'SKILL.md';out.append({'id':s['id'],'operation':s['operation'],'path':str(p),'installed':p.is_file()})
        elif s['phase']==bundle['phase'] and project_resident(reg[s['id']]):
            # 3.2.0: the skill is tracked in the repository itself; the worktree forks from base_sha, so the path is the worker's own copy. Presence is read from base_sha, never from HEAD or the working tree.
            rel=str(reg[s['id']]['path_hint']).strip('/')+'/SKILL.md';present=git(bundle['repo'],'cat-file','-e',bundle['base_sha']+':'+rel,check=False).returncode==0
            out.append({'id':s['id'],'operation':s['operation'],'path':str(Path(a['worktree'])/rel),'installed':present,'source':'project-resident'})
    return out

def worker_prompt(bundle,a,projected,methods):
    # The projected_inputs paths stay worktree-relative on purpose: inspect() and projection_check() audit them as such.
    active=[s for s in bundle['selections'] if s['phase']==bundle['phase']]
    return ('Follow the approved contract only. No recursive delegation, network, commits, push, merge, deployment, secrets access, or governance changes. '
            'Entries under projected_inputs are approved read-only method inputs for this phase: read them, never modify them. '
            'Entries under method_inputs are the global skills and project-resident skills this phase selected: open each at its path and apply it in the role named by operation. '
            'Return a diff and findings. Parent will run acceptance commands.\n'
            +json.dumps({'goal':bundle['goal'],'phase':bundle['phase'],'bundle_digest':digest(bundle),'active_selections':active,'worker':a,'projected_inputs':projected,'method_inputs':methods,'acceptance':bundle['acceptance']},ensure_ascii=False))

def prepare(repo,bundle,receipt,availability,worker_id):
    repo=Path(repo).resolve();authorize(bundle,receipt,availability,repo,require_active=True) # 3.1.1 (R13-02): only the actively promoted bundle prepares workers
    a=next((a for a in bundle['agents'] if a['id']==worker_id),None)
    require(a and a['permission']=='isolated-writer','named isolated writer required')
    require(clean(repo),'primary checkout must be clean before dispatch')
    wt=Path(a['worktree']);require(not wt.exists(),'worktree destination exists')
    require(git(repo,'check-ref-format','--branch',a['branch'],check=False).returncode==0,'invalid branch')
    require(git(repo,'show-ref','--verify','refs/heads/'+a['branch'],check=False).returncode!=0,'branch already exists')
    verified=projection_preflight(repo,bundle)
    git(repo,'worktree','add','-b',a['branch'],str(wt),a['fork_point_sha'])
    require(head(wt)==a['fork_point_sha'],'actual worktree base mismatch')
    records=project_skills(repo,wt,verified);p=projection_path(repo,worker_id)
    if records:write_json(p,{'schema':1,'worker_id':worker_id,'bundle_digest':digest(bundle),'worktree':str(wt),'records':records,'created_at':now()})
    elif p.exists():p.unlink() # stale record from an earlier contract of this worker id
    return dict(a,projected_inputs=records) # the approved agent record is never mutated: digest and receipt stay valid

def dispatch(repo,bundle,receipt,availability,worker_id,execute=False,timeout=900,home=None):
    repo=Path(repo).resolve();authorize(bundle,receipt,availability,repo,require_active=True) # 3.1.1 (R13-02)
    a=next((a for a in bundle['agents'] if a['id']==worker_id),None)
    require(a and a['permission']=='isolated-writer','isolated worker required')
    require(a['platform'] in {'claude','codex'},'Cursor runs in IDE with independently prepared contract')
    check_timeout(timeout) # 3.2.1: the cap used to be checked in process(), after prepare() had created the worktree and branch
    present=[x for x in BILLING_KEYS if os.environ.get(x)]
    # 3.2.1: name the variables (never their values). The Claude Code desktop app injects ANTHROPIC_BASE_URL into its own session shell; the gate still refuses - a human decides, the kit does not scrub silently.
    require(not present,'API/provider environment detected: '+', '.join(present)+' (values not shown); confirm subscription-only auth in a clean shell. If the only variable is ANTHROPIC_BASE_URL inside the Claude Code desktop harness shell, run the dispatch with `env -u ANTHROPIC_BASE_URL` (documented in 03-PROJECT.md); never export an API key to get past this')
    require(not os.environ.get('CODEX_HOME') or Path(os.environ['CODEX_HOME']).resolve()==Path.home()/'.codex','nondefault CODEX_HOME needs explicit separate deployment')
    binding=availability['bindings'][a['platform']+':'+a['model']]
    bkey=a['platform']+':'+a['model'];err=cli_error(binding,bkey);require(err is None,'native CLI flags and restrictions must have actual live evidence: '+str(err)) # 3.1.2 (R14-03): the CLI proof is dated and carried forward, never silently dropped
    err=grant_error(binding,'write',bkey);require(err is None,str(err)) # 3.1.1/3.1.2 (R13-01, R14-01)
    # Honest preview: the same preconditions --execute enforces, checked before anything is created.
    require(clean(repo),'primary checkout must be clean before dispatch');verified=projection_preflight(repo,bundle)
    methods=method_inputs(bundle,a,home)
    if not execute:return {'status':'PREVIEW_NO_MODEL_CALL','worker':a,'argv':native_argv(a,a['platform']),'projected_inputs':verified,'method_inputs':methods,'requires_run_flag':True}
    absent=[m['path'] for m in methods if m.get('source')=='project-resident' and not m['installed']]
    require(not absent,'project-resident skill absent at base_sha '+bundle['base_sha']+', so the worker could not open it: '+', '.join(absent)) # 3.2.0
    missing=[m['id'] for m in methods if not m['installed']]
    require(not missing,'active global skill not installed for the '+a['platform']+' worker, so "open each at its path" could not be honoured: '+', '.join(m['path'] for m in methods if not m['installed'])) # 3.1.11: refused before any worktree exists; 3.1.12: full paths in the message
    executable=shutil.which(a['platform']);require(executable,'CLI not installed')
    logs=repo/'.ai/local/worker-runs';logs.mkdir(parents=True,exist_ok=True)
    with lock(repo/'.ai/local/DISPATCH.lock'):
        require(clean(repo),'primary source checkout is dirty')
        # Obvious local secret files are blocked; this is deliberately not a full DLP claim.
        candidates=git(repo,'ls-files','--cached','--others','--exclude-standard').stdout.splitlines()
        require(not any(Path(f).name in {'.env','.env.local','id_rsa','credentials.json'} or f.endswith(('.pem','.key')) for f in candidates),'sensitive file inventory requires explicit redacted environment')
        baseline=head(repo);before_status=git(repo,'status','--porcelain').stdout
        agent=prepare(repo,bundle,receipt,availability,worker_id);projected=agent['projected_inputs']
        prompt=worker_prompt(bundle,a,projected,methods)
        result=process(native_argv(agent,executable),agent['worktree'],prompt,timeout,cancel_path=logs/(worker_id+'.cancel'))
        audit=inspect(agent['worktree'],agent['fork_point_sha'],agent['allowed_paths'],agent['protected_paths'],[p for r in projected for p in r['paths']])
        projection=projection_check(repo,worker_id,agent['worktree']);denials=permission_denials(result['stdout'])
        primary_ok=head(repo)==baseline and git(repo,'status','--porcelain').stdout==before_status
        blocked=not primary_ok or audit['violations'] or result['status']!='EXIT_ZERO' or projection['status']=='PROJECTION_TAMPERED' or isinstance(denials,list) and denials
        report={'worker_id':worker_id,'bundle_digest':digest(bundle),'run_status':result['status'],'exit_code':result['exit_code'],'scope':audit,'projection':projection,'method_inputs':methods,'permission_denials':denials,'primary_unchanged':primary_ok,'acceptance':'NOT_RUN; parent must execute approved commands','status':'BLOCKED' if blocked else 'AWAITING_PARENT_REVIEW','created_at':now()}
        write_json(logs/(worker_id+'.json'),report)
        # Native output can contain project material. Save locally, never add to Git automatically.
        write_bytes(logs/(worker_id+'.stdout.txt'),result['stdout'].encode());write_bytes(logs/(worker_id+'.stderr.txt'),result['stderr'].encode())
        return report

def acceptance(repo,bundle,receipt,availability,target=None,execute=False,timeout=300):
    repo=Path(repo).resolve();authorize(bundle,receipt,availability,repo,require_active=True) # 3.1.1 (R13-02): acceptance runs only for the active promotion
    cwd=repo
    if target:
        a=next((a for a in bundle['agents'] if a['id']==target and a['permission']=='isolated-writer'),None)
        require(a is not None,'unknown isolated worker');cwd=Path(a['worktree']);require(cwd.is_dir(),'worker directory absent')
        require(git(cwd,'merge-base',bundle['base_sha'],'HEAD').stdout.strip()==bundle['base_sha'],'worker history not based on approved SHA')
    specs=bundle['acceptance']
    if not execute:return {'status':'PREVIEW','cwd':str(cwd),'commands':specs}
    check_timeout(timeout) # 3.2.1: before any command runs or any report is written
    results=[]
    for spec in specs:
        if spec['type']=='human-review':results.append({'id':spec['id'],'status':'HUMAN_REVIEW_REQUIRED','criterion':spec['criterion']});continue
        r=process(spec['argv'],cwd,'',timeout)
        results.append({'id':spec['id'],'status':r['status'],'exit_code':r['exit_code'],'stdout':r['stdout'],'stderr':r['stderr']})
    violations=inspect(cwd,bundle['base_sha'],a['allowed_paths'],a['protected_paths'],projected_paths(repo,target)) if target else None
    # NO_PROJECTION is allowed (global-only phase, or a worker prepared before 3.0.1); a tampered projection blocks.
    projection=projection_check(repo,target,cwd) if target else None
    status='BLOCKED' if any(r['status'] not in {'EXIT_ZERO','HUMAN_REVIEW_REQUIRED'} for r in results) or violations and violations['violations'] or projection and projection['status']=='PROJECTION_TAMPERED' else 'HUMAN_REVIEW_REQUIRED' if any(r['status']=='HUMAN_REVIEW_REQUIRED' for r in results) else 'COMMANDS_PASSED'
    report={'status':status,'bundle_digest':digest(bundle),'checked_head':head(cwd),'cwd':str(cwd),'created_at':now(),'results':results,'scope':violations,'projection':projection,'release':'NOT_AUTOMATICALLY_APPROVED'}
    write_json(repo/'.ai/local/acceptance'/((target or 'primary')+'.json'),report);return report
