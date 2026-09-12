"""Schema and authorization checks. Receipts are tamper-evidence, not OS access control."""
from __future__ import annotations
import os,re
from pathlib import Path
from datetime import datetime,timezone
from .core import *

PHASES={'discovery','design','planning','implementation','review','release'}
MODES={'single-inline','single-primary-dispatch','cross-platform-triad'}
EFFORT_ORDER=['minimal','low','medium','high','xhigh','max','ultra'] # 3.1.15: platform effort names in ascending order; unknown names never pass the floor
EFFORT_FLOOR='high' # Philip 2026-09-11: every fixed-model route, dispatched or self, on any platform, runs at high or above; Cursor Auto has no effort control
def effort_floor_error(mid,effort,models=None):
    models=models or plan()['models'];m=models.get(mid,{})
    if m.get('kind')=='auto-selector':return None # Auto: the platform picks; nothing to raise
    if effort not in EFFORT_ORDER or EFFORT_ORDER.index(effort)<EFFORT_ORDER.index(EFFORT_FLOOR):
        return f"effort '{effort}' on {mid} is below the effort floor ({EFFORT_FLOOR}) Philip set on 2026-09-11 for every fixed-model route; raise it (xhigh/max where the model offers them) or use Cursor Auto"
    return None
def model_can_clear_floor(mid,models=None):
    models=models or plan()['models'];m=models.get(mid,{})
    return m.get('kind')=='auto-selector' or any(e in EFFORT_ORDER and EFFORT_ORDER.index(e)>=EFFORT_ORDER.index(EFFORT_FLOOR) for e in m.get('efforts',[]))
OPS={'method','read','build','design-lead','review','support','tool-profile'}
PERMS={'read-only','source-read-scratch-write','primary-writer','isolated-writer'}
DESIGN={'frontend-design','hallmark','impeccable','gpt-taste','high-end-visual-design','minimalist-ui','industrial-brutalist-ui'}
EXEC={'executing-plans','subagent-driven-development'}
RESEARCH={'research','deep-research'}

def nonempty(x):return isinstance(x,str) and bool(x.strip())
def list_of_strings(x):return isinstance(x,list) and all(nonempty(y) for y in x)

CAPABILITIES=('read','write','readonly-enforced')
OUTCOMES=('SUCCESS','TOOL_DENIED','MODEL_DECLINED','NO_WRITE_ATTEMPT','UNCHANGED_FILES','POSTCHECK_REJECTED','OPERATOR_OBSERVATION','UNVERIFIED','INTERRUPTED')
GRANT_TTL=7*86400
def _record_proof(item,source,outcome='SUCCESS'):
    return {'granted':True,'outcome':outcome,'at':item.get('verified_at'),'evidence_path':item.get('evidence_path'),'evidence_sha256':item.get('evidence_sha256'),'source':source}
def _outcome_grants(capability,outcome):
    """read and write are granted by a SUCCESS; readonly-enforced is granted by an actual platform refusal."""
    return outcome=='SUCCESS' if capability in ('read','write') else outcome=='TOOL_DENIED'
def _traced_proof(item,capability):
    """The proof of the probe that actually exercised `capability`, recovered from this record or its history, or None (3.1.3, Codex R15-01).
    A 3.1.1 record holds booleans plus a single `last_probe`, so its read and write grants can come from different probes while only the newest
    one owns the record's top-level evidence file. Walk the record and then its history newest-first: the first entry whose own probe was this
    capability decides. If that probe did not grant the capability, or no entry names it, nothing is migrated and the operator must re-probe."""
    chain=[(item,'this record own probe')]+[(h,'a probe kept in this record history') for h in (item.get('history') or []) if isinstance(h,dict)]
    for rec,where in chain:
        last=rec.get('last_probe')
        if not isinstance(last,dict) or last.get('capability')!=capability:continue
        if not _outcome_grants(capability,last.get('outcome')):return None
        return {'granted':True,'outcome':last.get('outcome'),'at':last.get('at') or rec.get('verified_at'),'evidence_path':rec.get('evidence_path'),'evidence_sha256':rec.get('evidence_sha256'),'source':'3.1.1 boolean grant traced to '+where}
    return None
def grant_record(item,capability):
    """The grant entry of one capability (3.1.2, Codex R14-01): a dict {granted, outcome, at, evidence_path, evidence_sha256, source} that keeps
    the proof of ITS OWN probe, or None. A 3.1.1 boolean is migrated only when its probe is identifiable in the record or its history (3.1.3,
    R15-01); a pre-3.1.1 coarse `tool_permissions_tested: true` is the separate joint read+write fixture and keeps that record's own proof and
    date. An auto-selector record never inherits the coarse flag."""
    g=item.get('grants')
    if isinstance(g,dict):
        e=g.get(capability)
        if isinstance(e,dict):return e
        # 3.1.3 (R15-01): a 3.1.1 boolean is migrated only when the probe behind it can be identified; the record's newest proof is never assumed
        # to be the proof of every capability the record lists.
        if e is True:return _traced_proof(item,capability)
        if e is False:return {'granted':False,'outcome':'UNVERIFIED','source':'3.1.1 boolean grant recorded as not granted'}
        return None
    if item.get('kind')=='auto-selector':return None
    # A pre-3.1.1 coarse record is the separate case: one fixture exercised read and write together (2026-09-06 Claude), so that record's own
    # evidence file and its own date really are the proof of both; they are carried over unchanged, never restamped onto a newer probe.
    if capability in ('read','write') and item.get('tool_permissions_tested') is True:return _record_proof(item,'legacy tool_permissions_tested: one fixture covered read and write, kept with its own evidence and date')
    return None
def _proof_error(entry):
    """None while the entry's own proof stands: its evidence file unchanged and its probe time inside the TTL."""
    p=entry.get('evidence_path')
    if not nonempty(p) or not Path(p).is_file() or Path(p).is_symlink():return 'evidence file is missing ('+str(p)+')'
    if entry.get('evidence_sha256')!=sha(Path(p)):return 'evidence changed since it was recorded (hash mismatch)'
    try:t=datetime.fromisoformat(str(entry.get('at')))
    except ValueError:return 'has no valid probe time'
    if t.tzinfo is None or not 0<=(datetime.now(timezone.utc)-t).total_seconds()<GRANT_TTL:return 'is older than 7 days (probed '+str(entry.get('at'))+') or in the future'
    return None
def grant_error(item,capability,key=''):
    """None when the capability is granted by a proof that still stands; otherwise the reason (3.1.2, R14-01). Each grant is checked against its
    own evidence file and probe time, so a later probe of another capability never renews it."""
    e=grant_record(item,capability)
    if not isinstance(e,dict) or e.get('granted') is not True:
        if capability=='read':return 'read capability not verified on '+key+'; record-binding --capability read --outcome SUCCESS with evidence before use'
        return capability+' capability not granted on '+key+' (last probe '+capability+'/'+str(e.get('outcome') if isinstance(e,dict) else None)+'); a writer needs record-binding --capability write --outcome SUCCESS'
    if not nonempty(e.get('evidence_path')):return capability+' capability grant on '+key+' has no identifiable probe evidence (source: '+str(e.get('source'))+'); re-probe that capability with record-binding --capability '+capability+' --outcome ...'
    err=_proof_error(e)
    return None if err is None else capability+' capability grant on '+key+' '+err+'; re-probe that capability with record-binding --capability '+capability+' --outcome ...'
def granted(item,capability):return grant_error(item,capability) is None
def cli_error(item,key=''):
    """The CLI check is its own dated proof (3.1.2, R14-03): `cli_check` is written by --cli-tested and carried forward unchanged by later capability
    probes; records written before 3.1.2 with cli_help_verified true are read against the record's own proof."""
    if item.get('cli_help_verified') is not True:return 'native CLI flags not verified on '+key+'; record-binding --cli-tested with evidence'
    c=item.get('cli_check');entry=c if isinstance(c,dict) else _record_proof(item,'pre-3.1.2 cli_help_verified mapped onto the record proof')
    err=_proof_error(entry);return None if err is None else 'CLI check on '+key+' '+err+'; re-run the CLI check with record-binding --cli-tested'
def needs_write(agent):return agent.get('permission') in {'primary-writer','isolated-writer'}

def cursor_route_error(role,mid,models=None,policy=None):
    """Cursor runs on its Auto selector only (Philip 2026-09-08, 3.1.0; supersedes the 3.0.7-3.0.12 two-line policy). The machine-readable
    policy is account-plan `cursor_policy`, shared by the adapter preflight (install.role_efforts), the bundle gate (validate) and fallback
    proposals (fallback). Returns None when (role, model) is an allowed Cursor route, otherwise the reason. Never an availability claim:
    the selector still needs a recorded auto-selector binding (record-binding --selector auto) before any bundle executes on Cursor.
    `role` is kept for the shared call shape; the Auto policy is not per role."""
    models=models if models is not None else plan()['models'];policy=policy if policy is not None else plan().get('cursor_policy')
    require(isinstance(policy,dict) and policy.get('selection')=='auto' and nonempty(policy.get('selector_model')),'account-plan.json: cursor_policy missing or malformed')
    m=models.get(mid)
    if not isinstance(m,dict):return mid+' is not in the account plan'
    blocked=policy.get('blocked_models') or {}
    if mid in blocked:return mid+' is blocked on Cursor: '+str(blocked[mid])
    sel=policy['selector_model']
    if mid!=sel:return 'Cursor runs Auto only (Philip 2026-09-08): fixed Cursor route '+mid+' is not a kit route; use '+sel
    if m.get('provider')!='cursor' or m.get('kind')!='auto-selector':return sel+' must be the cursor auto-selector entry of the account plan'
    return None

def codex_route_error(role,mid,work_class=None):
    """One policy for adapters, bundles and fallback proposals. This does not attest availability or classify task semantics."""
    policy=plan()['codex_policy']
    if role is not None and role not in set(roles()['roles'])|set(roles()['main_session_roles']):return 'unknown role; use a defined role and explicit work_class for high-level work'
    if mid in policy['blocked_models']:return mid+' is excluded by Philip (2026-09-10); Sol is not an allowed Codex route'
    if work_class not in {None,'ordinary','high'}:return 'work_class must be ordinary or high'
    high=role in policy['high_level_roles'] or work_class=='high'
    if high and mid!=policy['high_level_model']:return 'high-level work requires GPT-6 Astra; stop if Astra is unavailable'
    if mid not in policy['ordinary_models']+[policy['high_level_model']]:return mid+' is not an allowed Codex model'
    return None

def validate(bundle,execute=False,availability=None):
    require(isinstance(bundle,dict),'bundle object required')
    fields=['schema','id','repo','base_sha','mode','phase','trust','goal','selections','agents','acceptance','approved','cost','stop_conditions']
    require(all(k in bundle for k in fields),'missing required bundle fields')
    require(bundle['schema']==1,'unsupported schema')
    require(re.fullmatch(r'[a-z0-9][a-z0-9-]{2,79}',bundle['id']) is not None,'invalid bundle id')
    require(nonempty(bundle['repo']) and Path(bundle['repo']).is_absolute(),'absolute repo required')
    require(re.fullmatch('[a-f0-9]{40}',bundle['base_sha']) is not None,'exact 40-char SHA required')
    require(bundle['mode'] in MODES and bundle['phase'] in PHASES,'unknown mode or phase')
    require(bundle['trust'] in {'owned-private','trusted-client','untrusted'},'unknown trust class')
    require(nonempty(bundle['goal']) and type(bundle['approved']) is bool,'goal / approval invalid')
    require(list_of_strings(bundle['stop_conditions']) and bundle['stop_conditions'],'stop conditions required')
    require(isinstance(bundle['cost'],dict) and bundle['cost'].get('api_paid') is False and bundle['cost'].get('auto_topup') is False,'baseline is subscription-only, no API billing or auto top-up')
    reg=registry(); keys=set(); slot={};active_ids=set()
    require(isinstance(bundle['selections'],list),'selections list required')
    for s in bundle['selections']:
        require(isinstance(s,dict) and all(k in s for k in ['id','phase','surface','operation']),'malformed selection')
        rid=s['id'];require(rid in reg and reg[rid]['selected'],'unknown / excluded skill: '+str(rid))
        require(s['phase'] in PHASES and s['operation'] in OPS and nonempty(s['surface']),'bad selection scope')
        profile=reg[rid]['tier']=='project-tool-profile' # tier and operation imply each other; promote materialises no skill for a profile
        require(profile or s['operation']!='tool-profile','tool-profile operation is reserved for project-tool-profile records: '+rid)
        require(not profile or s['operation']=='tool-profile','project-tool-profile records must use operation tool-profile: '+rid)
        key=(rid,s['phase'],s['surface'],s['operation']);require(key not in keys,'duplicate active selection');keys.add(key)
        if s['phase']!=bundle['phase']:continue
        active_ids.add(rid)
        if rid in DESIGN:
            require(s['operation'] in {'design-lead','review','support'},'design tool needs explicit operation')
            if rid not in {'hallmark','impeccable'}:require(s['operation'] in {'design-lead','review'},'full engine cannot masquerade as style lens')
            if s['operation']=='support':require(s.get('verb') in {'study','audit','critique'},'mutating polish is not read-only support')
            if s['operation']=='design-lead':
                cell=(s['phase'],s['surface']); require(cell not in slot,'two design authorities on one surface/phase');slot[cell]=rid
        if rid in {'animate','review-animations','improve-animations'}:
            require(not (rid!='animate' and s['operation']=='build'),'motion review cannot be a build operation')
    require(len(active_ids & EXEC)<=1,'multiple execution leads in same phase')
    require(len(active_ids & RESEARCH)<=1,'multiple research leads in same phase')
    # Dependency-aware approval: hard dependencies cannot be silently enabled later, so every one must be approved in the same phase; all missing ones are named at once.
    for s in bundle['selections']:
        if s['phase']==bundle['phase']:
            missing=[dep for dep in reg[s['id']]['dependencies'] if dep not in active_ids]
            require(not missing,f"missing approved dependencies for {s['id']}: {', '.join(missing)}")
    known=set(roles()['roles'])|set(roles()['main_session_roles']);seen=set();writer=0;worktrees=[];branches=[];scopes=[];frontier=0
    require(isinstance(bundle['agents'],list) and bundle['agents'],'at least one active agent required')
    for a in bundle['agents']:
        require(isinstance(a,dict) and all(k in a for k in ['id','role','platform','permission','model','effort']),'agent required fields missing')
        require(nonempty(a['id']) and a['id'] not in seen,'duplicate agent id');seen.add(a['id'])
        require(a['role'] in known,'unknown agent role')
        require(a['platform'] in {'claude','codex','cursor'},'unknown platform')
        require(a['permission'] in PERMS,'missing/unknown permission')
        mid=a['model'];require(isinstance(mid,str) and 'mythos' not in mid.lower() and mid in plan()['models'],'unknown/disallowed model')
        require(a['effort'] in plan()['models'][mid]['efforts'],'unsupported model effort')
        if a['platform']!='cursor':reason=effort_floor_error(mid,a['effort']);require(reason is None,str(reason)) # 3.1.15: Claude/Codex fixed routes only; Cursor is Auto-only and its fixed backends are refused by cursor_route_error below
        provider=plan()['models'][mid]['provider']
        require(not(a['platform']=='claude' and provider!='anthropic'),'Claude route cannot use OpenAI/Cursor model')
        require(not(a['platform']=='codex' and provider!='openai'),'Codex route cannot use Claude/Cursor model')
        if a['platform']=='codex':
            reason=codex_route_error(a['role'],mid,a.get('work_class'));require(reason is None,'Codex route refused: '+str(reason))
        if a['platform']=='cursor':
            reason=cursor_route_error(a['role'],mid);require(reason is None,'Cursor route refused: '+str(reason)) # R7-02 (3.0.8): the Cursor policy is a gate, not a default; since 3.1.0 that policy is Auto only
        if plan()['models'][mid]['tier']=='frontier':frontier+=1
        if a['role'] in {'independent-reviewer','release-verifier','researcher','architecture-advisor','design-director','skill-curator'}:
            require(a['permission'] in {'read-only','source-read-scratch-write'},'review/advisor cannot write source')
        if a['permission']=='source-read-scratch-write':
            require(nonempty(a.get('scratch')) and Path(a['scratch']).is_absolute(),'approved scratch path required')
            require(not Path(a['scratch']).resolve().is_relative_to(Path(bundle['repo']).resolve()),'scratch must be outside primary checkout')
        if a['permission']=='primary-writer':
            require(a['role']=='integration-owner','only integration-owner can write primary source')
            require(bundle['phase']=='implementation','primary source writes only in implementation phase')
            writer+=1
        if a['permission']=='isolated-writer':
            require(a['role']=='isolated-code-worker','isolated writer role required')
            for field in ['worktree','branch','allowed_paths','protected_paths','fork_point_sha']:
                require(field in a,'worker contract missing '+field)
            w=Path(a['worktree']);require(w.is_absolute(),'absolute worktree required')
            require(not w.resolve().is_relative_to(Path(bundle['repo']).resolve()),'worker cannot use primary checkout/subdirectory')
            wk=str(w.resolve()).casefold();require(wk not in worktrees,'duplicate worktree');worktrees.append(wk)
            br=a['branch'];require(nonempty(br) and re.fullmatch(r'pw/[a-z0-9][a-z0-9/-]+',br),'worker branch must use pw/ namespace')
            require(br not in branches,'duplicate worker branch');branches.append(br)
            require(a['fork_point_sha']==bundle['base_sha'],'worker fork must equal approved baseline')
            require(list_of_strings(a['allowed_paths']) and a['allowed_paths'],'worker allowed paths required')
            require(list_of_strings(a['protected_paths']),'protected paths required')
            for protected in a['protected_paths']:relpath(protected,True)
            for p in a['allowed_paths']:
                relpath(p,True);require(not any(scopes_overlap(p,x) for x in PROTECTED),'worker scope overlaps governance')
                require(not any(scopes_overlap(p,x) for x in scopes),'workers overlap writable scope')
            scopes+=a['allowed_paths']
    require(writer<=1,'multiple primary writers')
    require(len(worktrees)<=plan()['limits']['worker_concurrency'],'too many writer workers')
    require(frontier<=1,'more than one frontier model per phase')
    require(isinstance(bundle['acceptance'],list) and bundle['acceptance'],'acceptance evidence contract required')
    checks=set()
    for c in bundle['acceptance']:
        require(isinstance(c,dict) and nonempty(c.get('id')) and c['id'] not in checks,'bad acceptance ID');checks.add(c['id'])
        require(c.get('type') in {'command','human-review'},'unsupported acceptance type')
        if c['type']=='command':require(list_of_strings(c.get('argv')) and c['argv'],'acceptance argv array required')
        else:require(nonempty(c.get('criterion')),'human acceptance criterion required')
    if execute:
        require(bundle['approved'] is True,'bundle not approved')
        require(bundle['trust']!='untrusted','untrusted repository execution is not supported; use separate audited environment')
        data=bundle.get('data_policy',{})
        require(data.get('classification') in {'public','internal','client-confidential'},'data classification unresolved/restricted; review before model use')
        require(data.get('sensitive_data_reviewed') is True and bool(data.get('consent_evidence')),'data-sharing review/consent required')
        require(all(a['platform'] in data.get('approved_surfaces',[]) for a in bundle['agents']),'data sharing not approved for a selected platform')
        # 3.2.0 (Philip 2026-09-11, Higgsfield): a hosted generation capability sends footage and prompts off the machine; client-confidential input needs his recorded say-so for this project.
        hosted=[rid for rid in sorted(active_ids) if reg[rid].get('hosted_generation') is True]
        if hosted and data.get('classification')=='client-confidential':
            consent=data.get('hosted_generation_consent') if isinstance(data.get('hosted_generation_consent'),dict) else {}
            missing=[rid for rid in hosted if not nonempty(consent.get(rid))]
            require(not missing,"client-confidential input may not reach a hosted generation service without Philip's say-so for this project: record data_policy.hosted_generation_consent for "+', '.join(missing))
        require(availability is not None,'live platform evidence required')
        require(availability.get('mythos_enabled') is False,'Mythos must be explicitly disabled')
        for a in bundle['agents']:
            item=availability.get('bindings',{}).get(a['platform']+':'+a['model'])
            require(isinstance(item,dict),'model availability unverified')
            # 3.0.9 (R8-02): a confirmed platform substitution revokes the binding until a matching live check is recorded again.
            require(item.get('status')!='SUBSTITUTED','model availability revoked: the latest live check observed '+str(item.get('observed_model'))+' instead of '+a['model']+' on '+a['platform']+'; re-verify with record-binding before use')
            require(item.get('status')=='AVAILABLE','model availability unverified')
            # 3.0.9 (R8-01): the consumer applies the observed-model rule too. Cursor bindings must carry it (older records need a fresh live check); any recorded observation must equal the requested model.
            observed_model=item.get('observed_model');kind=plan()['models'][a['model']].get('kind','fixed')
            if kind=='auto-selector':
                # 3.1.0: an auto selector (Cursor Auto) has no fixed backend. The binding must come from a real selector probe (record-binding --selector auto), never from a renamed
                # fixed-model record; the backend may be undisclosed or change per turn, so no requested/observed equality is demanded and no backend identity may be claimed here.
                require(item.get('kind')=='auto-selector' and item.get('selector')=='auto','auto-selector binding for '+a['model']+' lacks selector probe fields; re-verify with record-binding --selector auto')
                require(observed_model in (None,'auto','unknown'),'auto-selector binding must not claim a fixed backend ('+str(observed_model)+'); describe any visible backend in the evidence file')
            else:
                require(item.get('kind') in (None,'fixed'),'fixed-route binding for '+a['model']+' carries an auto-selector record; re-verify with record-binding')
                if a['platform']=='cursor':require(nonempty(observed_model),'Cursor binding for '+a['model']+' predates observed-model recording; re-verify with record-binding --observed-model')
                if observed_model is not None:require(observed_model==a['model'],'binding contradicts itself: requested '+a['model']+' but observed '+str(observed_model)+'; re-verify before use')
            require(a['effort'] in item.get('efforts',[]),'effort not observed on this surface')
            require(item.get('auth')=='subscription-login','subscription authentication required')
            # 3.1.1 (R13-01): the consumer checks the capability the agent actually needs; a selector or model binding by itself is not a permission grant.
            key=a['platform']+':'+a['model'];last=item.get('last_probe') or {}
            err=grant_error(item,'read',key);require(err is None,str(err)) # 3.1.2 (R14-01): each grant is checked against its own frozen proof and probe time
            if needs_write(a):
                err=grant_error(item,'write',key);require(err is None,str(err))
            require(nonempty(item.get('evidence_path')),'availability evidence path missing')
            proof=Path(item['evidence_path']);require(proof.is_file() and not proof.is_symlink(),'availability evidence file absent')
            require(item.get('evidence_sha256')==sha(proof),'availability evidence hash mismatch')
            try: observed=datetime.fromisoformat(item['verified_at'])
            except (KeyError,ValueError):raise GateError('invalid availability timestamp')
            require(observed.tzinfo is not None and 0<=(datetime.now(timezone.utc)-observed).total_seconds()<7*86400,'stale/future model evidence')
    return {'status':'AUTHORIZED_SCHEMA' if execute else 'VALID_DRAFT','active_ids':sorted(active_ids),'bundle_digest':digest(bundle)}

def approve(bundle,repo,receipt_dir,by,confirm,evidence):
    require(bundle.get('approved') is True,'proposed bundle must explicitly show approval requested/accepted')
    validate(bundle)
    require(Path(repo).resolve()==Path(bundle['repo']).resolve(),'repo binding mismatch')
    require(head(repo)==bundle['base_sha'],'baseline SHA changed')
    require(nonempty(by) and nonempty(evidence),'named human and consent evidence required')
    h=digest(bundle);require(confirm==h[:12],'type the displayed bundle hash prefix after human approval')
    receipt={'bundle_digest':h,'repo':str(Path(repo).resolve()),'base_sha':bundle['base_sha'],'approved_by':by,'consent_evidence':evidence,'approved_at':now()}
    dest=Path(receipt_dir)/(h+'.json');require(not dest.exists(),'approval already recorded');write_json(dest,receipt);return receipt

def authorize(bundle,receipt,availability,repo,require_active=False):
    validate(bundle,True,availability)
    if require_active:
        # 3.1.1 (R13-02): executing consumers (prepare, dispatch, acceptance) only serve the bundle that holds the active promotion of this checkout;
        # an older approved bundle stays approvable but cannot execute once another bundle has been promoted. Approval and promotion themselves do not use this.
        p=Path(repo).resolve()/'.ai/local/PROMOTED.json'
        if p.is_file():
            active=read_json(p)
            require(active.get('bundle_digest')==digest(bundle),'bundle superseded: the active promotion is '+str(active.get('bundle_digest'))[:12]+' (phase '+str(active.get('phase'))+'); promote the approved bundle before dispatch (re-promote this bundle before executing it)')
    require(receipt.get('bundle_digest')==digest(bundle),'bundle changed after approval')
    require(receipt.get('base_sha')==bundle['base_sha'] and receipt.get('repo')==str(Path(repo).resolve()),'approval context mismatch')
    require(nonempty(receipt.get('approved_by')) and nonempty(receipt.get('consent_evidence')),'receipt missing human consent')
    current=head(repo);require(current==bundle['base_sha'],'approved HEAD has drifted: HEAD is '+current+' but the approved base_sha is '+bundle['base_sha']+' (e.g. after merging a worker branch); re-bind base_sha and every worker fork_point_sha to HEAD, validate, and re-approve the bundle') # 3.2.2: say how to recover
    return True

def fallback(reason,approved_alternatives,platform=None,role=None,work_class=None):
    if reason in {'safety_refusal','policy_denial','residency','permission','auth','workspace_policy','safeguard'}:
        raise GateError('STOP_POLICY: do not switch provider/model to circumvent a restriction')
    require(reason in {'rollout_pending','rate_limit','service_unavailable'},'unclassified failure; stop and diagnose')
    require(list_of_strings(approved_alternatives) and approved_alternatives,'no preapproved alternative')
    require(all('mythos' not in x.lower() for x in approved_alternatives),'Mythos forbidden')
    for mid in approved_alternatives: # 3.1.15: an alternative that cannot run at high or above is not an alternative (Cursor alternatives are judged by the Auto-only policy instead)
        if platform=='cursor' or plan()['models'].get(mid,{}).get('provider')=='cursor':continue
        require(model_can_clear_floor(mid),f'{mid} offers no effort at or above the effort floor ({EFFORT_FLOOR}); it is below the effort floor for every route')
    for mid in approved_alternatives:
        if platform in {None,'codex'} and plan()['models'].get(mid,{}).get('provider')=='openai':
            why=codex_route_error(role,mid,work_class if work_class is not None else (None if role else 'high'));require(why is None,'Codex route refused: '+str(why))
    if platform is not None:
        # A proposal for a named platform must respect that platform's routes (3.0.8, R7-02): Cursor alternatives go through the same policy as adapters and bundles (Auto only since 3.1.0).
        require(platform in {'claude','codex','cursor'},'unknown platform')
        for x in approved_alternatives:
            require(x in plan()['models'],'alternative not in the account plan: '+x)
            provider=plan()['models'][x]['provider']
            require(not(platform=='claude' and provider!='anthropic') and not(platform=='codex' and provider!='openai'),'alternative crosses the platform provider: '+x)
            if platform=='cursor':
                why=cursor_route_error(role,x);require(why is None,'Cursor route refused: '+str(why)) # 3.1.0: only the Auto selector is a Cursor route
    out={'status':'FALLBACK_PROPOSAL','candidates':approved_alternatives,'reason':reason,'requires_availability_check':True}
    if platform is not None:out.update({'platform':platform,'role':role,'note':'a proposal only; platform-side substitution (admin/plan limits, or Cursor routing a Fable guardrail hit to Opus) is not a kit fallback: fixed routes record requested versus observed model and stop on mismatch; the Cursor Auto selector is verified as a selector, not as a backend'})
    return out
