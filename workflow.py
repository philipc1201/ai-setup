#!/usr/bin/env python3
"""Philip's local workflow control CLI. Preview defaults, no model calls at import."""
from __future__ import annotations
import argparse,json,sys,subprocess
from pathlib import Path
from engine.core import GateError,read_json,write_json,digest,ROOT,now,sha,require,verify_package,write_package_manifest
from engine import install,catalogue,gates,workers,media,profiles

def main():
    # JSON is printed with ensure_ascii=False; piped stdio must not fall back to the locale codec (cp1252 on Windows).
    for s in (sys.stdout,sys.stderr):
        if hasattr(s,'reconfigure'):s.reconfigure(encoding='utf-8',errors='backslashreplace')
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--home',type=Path,default=Path.home())
    sub=p.add_subparsers(dest='cmd',required=True)
    a=sub.add_parser('bootstrap');a.add_argument('--apply',action='store_true')
    sub.add_parser('doctor');sub.add_parser('rollback');sub.add_parser('index');sub.add_parser('verify-package')
    a=sub.add_parser('fetch');a.add_argument('--ids',nargs='+');a.add_argument('--group',choices=['core','catalogue']);a.add_argument('--network-approved',action='store_true')
    a=sub.add_parser('review-source');a.add_argument('id');a.add_argument('--by',required=True);a.add_argument('--evidence',required=True)
    sub.add_parser('activate-core')
    a=sub.add_parser('init');a.add_argument('--repo',type=Path,required=True);a.add_argument('--mode',default='single-primary-dispatch');a.add_argument('--platform',default='claude')
    a=sub.add_parser('profile');a.add_argument('--repo',type=Path,required=True);a.add_argument('--kind',choices=['website','social','general'],required=True)
    a=sub.add_parser('acceptance');a.add_argument('bundle',type=Path);a.add_argument('--receipt',type=Path,required=True);a.add_argument('--availability',type=Path,required=True);a.add_argument('--worker');a.add_argument('--execute',action='store_true');a.add_argument('--timeout',type=int,default=300,help='seconds per command, 1..3600 (3.2.1)')
    a=sub.add_parser('draft');a.add_argument('--repo',type=Path,required=True);a.add_argument('--platform',choices=['claude','codex','cursor']);a.add_argument('--mode',choices=sorted(gates.MODES));a.add_argument('--out',type=Path,required=True)
    a=sub.add_parser('validate');a.add_argument('bundle',type=Path)
    a=sub.add_parser('approve');a.add_argument('bundle',type=Path);a.add_argument('--by',required=True);a.add_argument('--consent-evidence',required=True);a.add_argument('--confirm',required=True)
    for command in ['promote','dispatch']:
        a=sub.add_parser(command);a.add_argument('bundle',type=Path);a.add_argument('--receipt',type=Path,required=True);a.add_argument('--availability',type=Path,required=True)
        if command=='dispatch':a.add_argument('--worker',required=True);a.add_argument('--execute',action='store_true');a.add_argument('--timeout',type=int,default=900,help='seconds, 1..3600 (checked before any worktree is created; 3.2.1)')
    a=sub.add_parser('inspect-worker');a.add_argument('bundle',type=Path);a.add_argument('--worker',required=True)
    a=sub.add_parser('record-binding');a.add_argument('--platform',choices=['claude','codex','cursor'],required=True);a.add_argument('--model',required=True);a.add_argument('--efforts',nargs='+',required=True);a.add_argument('--evidence',type=Path,required=True);a.add_argument('--cli-tested',action='store_true');a.add_argument('--permissions-tested',action='store_true',help='legacy coarse flag (pre-3.1.1); grants now come from --capability/--outcome and an auto-selector record never inherits this flag');a.add_argument('--subscription-login-confirmed',action='store_true');a.add_argument('--observed-model',help='fixed routes: the model that actually executed during the live check (required for a fixed Cursor route, must equal --model); auto-selector routes: leave out, or auto/unknown');a.add_argument('--selector',choices=['auto'],help='auto-selector models only (Cursor Auto, 3.1.0): the surface was probed with its Auto selector; never a renamed fixed-model record');a.add_argument('--capability',choices=['read','write','readonly-enforced'],help='3.1.1: which capability this probe exercised; goes with --outcome. read/write grant on SUCCESS and revoke on any other outcome; readonly-enforced is granted when a readonly subagent write attempt was TOOL_DENIED');a.add_argument('--outcome',choices=['SUCCESS','TOOL_DENIED','MODEL_DECLINED','NO_WRITE_ATTEMPT','UNCHANGED_FILES','POSTCHECK_REJECTED','OPERATOR_OBSERVATION','UNVERIFIED','INTERRUPTED'],help='3.1.1: what actually happened in the probe named by --capability')
    a=sub.add_parser('fallback');a.add_argument('--reason',required=True);a.add_argument('--approved-alternatives',nargs='+',default=[]);a.add_argument('--platform',choices=['claude','codex','cursor']);a.add_argument('--role');a.add_argument('--work-class',choices=['ordinary','high'])
    a=sub.add_parser('render');a.add_argument('--root',type=Path,required=True);a.add_argument('--manifest',type=Path,required=True);a.add_argument('--rights',type=Path,required=True);a.add_argument('--claims',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--browser')
    a=sub.add_parser('copy-check');a.add_argument('before',type=Path);a.add_argument('after',type=Path);a.add_argument('--contract',type=Path,required=True)
    sub.add_parser('test');a=sub.add_parser('package-manifest');a.add_argument('--version')
    args=p.parse_args();home=args.home.resolve();state=home/'.ai-dev-workflow';cmd=args.cmd
    if cmd=='bootstrap':result=install.bootstrap(home,args.apply)
    elif cmd=='verify-package':result=verify_package()
    elif cmd=='doctor':result=install.doctor(home)
    elif cmd=='rollback':result=install.Managed(state).rollback()
    elif cmd=='index':result={'index':catalogue.index(state)}
    elif cmd=='fetch':
        from engine.core import registry
        require(bool(args.ids)^bool(args.group),'choose --ids or --group, not both')
        ids=args.ids or [x for x,r in registry().items() if r['tier']==('global-method' if args.group=='core' else 'project-catalog') and r['selected']]
        result=catalogue.fetch(state,ids,args.network_approved)
    elif cmd=='review-source':result=catalogue.review_scripts(state,args.id,args.by,args.evidence) or {'status':'REVIEW_RECORDED'}
    elif cmd=='activate-core':result=install.activate_core(home)
    elif cmd=='init':result=install.init_project(args.repo,home,args.mode,args.platform)
    elif cmd=='profile':result=profiles.build_profile(args.repo,args.kind)
    elif cmd=='acceptance':
        b=read_json(args.bundle);result=workers.acceptance(b['repo'],b,read_json(args.receipt),read_json(args.availability),args.worker,args.execute,args.timeout)
    elif cmd=='draft':
        from engine.core import git,git_root
        result=install.draft_bundle(args.repo,args.platform,args.mode);out=args.out.resolve()
        # An untracked bundle inside the checkout dirties it and blocks dispatch; git gets the resolved absolute path (a relative one would be read against the repo, not the cwd).
        if out.is_relative_to(git_root(args.repo)):require(git(args.repo,'check-ignore','-q',str(out),check=False).returncode==0,'bundle destination must be git-ignored (e.g. <repo>/.ai/local/) or outside the repository; an untracked bundle makes the primary checkout dirty and blocks dispatch')
        require(not out.exists(),'draft destination exists');write_json(out,result)
    elif cmd=='validate':result=gates.validate(read_json(args.bundle))
    elif cmd=='approve':
        b=read_json(args.bundle);result=gates.approve(b,b['repo'],Path(b['repo'])/'.ai/local/approvals',args.by,args.confirm,args.consent_evidence)
    elif cmd in {'promote','dispatch'}:
        b=read_json(args.bundle);r=read_json(args.receipt);v=read_json(args.availability)
        result=install.promote(home,b['repo'],b,r,v) if cmd=='promote' else workers.dispatch(b['repo'],b,r,v,args.worker,args.execute,args.timeout,home)
    elif cmd=='inspect-worker':
        b=read_json(args.bundle);gates.validate(b);result=workers.inspect_worker(b['repo'],b,args.worker) # scope + projection hashes + record consistency
    elif cmd=='record-binding':
        from engine.core import plan
        require(args.subscription_login_confirmed,'confirm subscription authentication; no API keys')
        require(args.model in plan()['models'] and 'mythos' not in args.model.lower(),'unsupported/disallowed model')
        require(set(args.efforts)<=set(plan()['models'][args.model]['efforts']),'unknown effort')
        require(args.evidence.is_file(),'save actual native model/help/test evidence first')
        # 3.0.8 (R7-01): platforms can substitute models (Cursor admin/plan limits, legacy Max Mode, a Fable guardrail hit routed to Opus). A binding is only AVAILABLE when the observed model equals the requested one; Cursor must state it explicitly.
        kind=plan()['models'][args.model].get('kind','fixed')
        if kind=='auto-selector':
            # 3.1.0: Cursor Auto is verified as a selector, not as a backend (Philip 2026-09-08). The record needs a real selector probe and must not claim a fixed backend.
            require(args.selector=='auto','auto-selector bindings need --selector auto (a real Auto probe on the surface); a fixed-model record cannot be renamed into Auto evidence') # command error: nothing recorded, nothing revoked
            require(args.observed_model in (None,'auto','unknown'),'an auto selector has no fixed backend: leave --observed-model out (or auto/unknown) and describe any visible backend in the evidence file')
            observed=args.observed_model or 'auto'
        else:
            require(args.selector is None,'--selector applies to auto-selector models only')
            require(args.platform!='cursor' or bool(args.observed_model),'Cursor bindings must state --observed-model (the model that actually executed): Cursor can substitute models') # a command error: nothing recorded, nothing revoked
            observed=args.observed_model or args.model
        dest=state/'availability.json';v=read_json(dest) if dest.exists() else {'mythos_enabled':False,'bindings':{}}
        key=args.platform+':'+args.model;previous=v['bindings'].get(key)
        # 3.1.1 (R13-01): permissions are recorded per probed capability with the real outcome; a failure revokes that grant and keeps history. Missing/unpaired arguments are input errors that write nothing.
        require((args.capability is None)==(args.outcome is None),'--capability and --outcome go together: name what was probed and what actually happened')
        from engine.gates import grant_record
        live=previous if isinstance(previous,dict) and previous.get('status')=='AVAILABLE' else None
        # 3.1.2 (R14-01): every grant keeps the proof of ITS OWN probe (outcome, time, frozen evidence file + hash). Earlier grants are carried forward
        # verbatim; 3.1.1 booleans and pre-3.1.1 legacy flags are migrated onto the previous record's own evidence file and date, never onto this probe.
        grants={}
        if live:
            for cap in ('read','write','readonly-enforced'):
                e=grant_record(live,cap)
                if isinstance(e,dict):grants[cap]=e
        probe=None;denied=None
        if args.capability:
            ok=(args.outcome=='SUCCESS') if args.capability in ('read','write') else (args.outcome=='TOOL_DENIED')
            was=isinstance(grants.get(args.capability),dict) and grants[args.capability].get('granted') is True
            probe={'capability':args.capability,'outcome':args.outcome,'at':now()}
            grants[args.capability]={'granted':ok,'outcome':args.outcome,'at':probe['at'],'evidence_path':str(args.evidence.resolve()),'evidence_sha256':sha(args.evidence),'source':'record-binding probe','context':{'platform':args.platform,'model':args.model,'efforts':args.efforts,'selector':args.selector}}
            if not ok:denied=(args.capability,args.outcome,was)
        # 3.1.2 (R14-03): the CLI check is its own dated proof; a later capability probe carries it forward unchanged instead of silently clearing it.
        if args.cli_tested:cli_check={'at':now(),'evidence_path':str(args.evidence.resolve()),'evidence_sha256':sha(args.evidence),'source':'record-binding --cli-tested'};cli_ok=True
        elif live and live.get('cli_help_verified') is True:
            c=live.get('cli_check');cli_check=c if isinstance(c,dict) else {'at':live.get('verified_at'),'evidence_path':live.get('evidence_path'),'evidence_sha256':live.get('evidence_sha256'),'source':'pre-3.1.2 record proof carried forward'};cli_ok=True
        else:cli_check=None;cli_ok=False
        def with_history(record):
            # 3.0.9 (R8-02): every rewrite of a binding keeps the record it replaces (evidence paths included, capped at ten), so a revocation and its recovery stay auditable.
            history=[{k:x for k,x in previous.items() if k!='history'}]+list(previous.get('history') or []) if isinstance(previous,dict) else []
            record['history']=history[:10];return record
        if kind!='auto-selector' and observed!=args.model:
            # 3.0.9 (R8-02): a confirmed substitution revokes this platform/model binding (other bindings untouched); only a later matching live check restores AVAILABLE.
            v['bindings'][key]=with_history({'status':'SUBSTITUTED','requested_model':args.model,'observed_model':observed,'reason':'platform substituted the model during the live check','verified_at':now(),'evidence_path':str(args.evidence.resolve()),'evidence_sha256':sha(args.evidence),'auth':'subscription-login'})
            write_json(dest,v)
            raise GateError('platform substituted the model (requested '+args.model+', observed '+observed+'): not AVAILABLE; binding '+key+' is now SUBSTITUTED (previous record kept in history), and authorize/promote/dispatch refuse it until a matching live check is recorded')
        record={'status':'AVAILABLE','kind':kind,'efforts':args.efforts,'auth':'subscription-login','verified_at':now(),'evidence_path':str(args.evidence.resolve()),'evidence_sha256':sha(args.evidence),'cli_help_verified':cli_ok,'tool_permissions_tested':bool(args.permissions_tested or (live and live.get('tool_permissions_tested') is True)),'observed_model':observed}
        if cli_check:record['cli_check']=cli_check
        if kind=='auto-selector':record['selector']='auto'
        if grants or probe:record['grants']=grants
        if probe:record['last_probe']=probe
        v['bindings'][key]=with_history(record)
        write_json(dest,v)
        if denied:raise GateError('capability '+denied[0]+' not granted on '+key+' (outcome '+denied[1]+')'+('; the previous grant is revoked' if denied[2] else '')+'; recorded with history, consumers refuse the corresponding use until a SUCCESS probe is recorded')
        result={'status':'ATTESTATION_RECORDED','path':str(dest),'grants':{k:v.get('granted') for k,v in grants.items()},'cli_help_verified':cli_ok,'note':'This records the operator evidence; it is not a provider entitlement API.'}
    elif cmd=='fallback':result=gates.fallback(args.reason,args.approved_alternatives,args.platform,args.role,args.work_class)
    elif cmd=='render':result=media.render(args.root,args.manifest,args.rights,args.claims,args.out,args.browser)
    elif cmd=='copy-check':
        ct=read_json(args.contract);result=media.copy_check(args.before.read_text(encoding='utf-8-sig'),args.after.read_text(encoding='utf-8-sig'),ct['entities'],ct['qualifiers'])
    elif cmd=='package-manifest':result=write_package_manifest(ROOT,args.version) # release step on the source tree, run by the release process
    elif cmd=='test':
        import unittest
        suite=unittest.defaultTestLoader.discover(str(ROOT/'tests'));outcome=unittest.TextTestRunner(verbosity=2).run(suite)
        if outcome.skipped:print('INCOMPLETE: skipped tests are NOT acceptance evidence.',file=sys.stderr)
        return 0 if outcome.wasSuccessful() and not outcome.skipped else 3
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 1 if isinstance(result,dict) and result.get('status') in {'BLOCKED','SCOPE_VIOLATION'} else 0

if __name__=='__main__':
    try:raise SystemExit(main())
    except (GateError,ValueError,KeyError,TypeError,FileNotFoundError,StopIteration) as e:
        print(json.dumps({'status':'BLOCKED','error':str(e) or type(e).__name__},ensure_ascii=False),file=sys.stderr);raise SystemExit(2)
