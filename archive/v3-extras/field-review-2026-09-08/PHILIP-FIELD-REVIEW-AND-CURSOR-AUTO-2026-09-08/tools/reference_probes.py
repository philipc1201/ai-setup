#!/usr/bin/env python3
"""Bounded regression probes for the attached 3.2.0 reference kit.

Only imports that kit and uses disposable fixtures; never opens the real HOME,
launches paid models, downloads sources, or modifies the supplied kit. The two
licence files are labelled test fixtures, NOT licence evidence for real skills.
"""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
import sys
import tempfile
from pathlib import Path


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument('--system', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(args.system.resolve()))
    from wfcore.core import Fault, authorize, issue_receipt, inside_scope, sha
    from wfcore.install import stage_local, accept_source, promote, folder_hash, refresh_custom

    rows = []
    def add(id: str, expected: str, observed: str, matches: bool, **details):
        rows.append(dict(id=id, expected=expected, observed=observed, matches_expected=matches, **details))

    def bundle():
        return {'schema':1,'id':'test-only','repo_id':'fixture','head':'a'*40,
          'mode':'single-primary-dispatch','trust':'owned','intent':'implement',
          'approved':False,'phase':'build','skills':[],
          'roles':[{'id':'owner','kind':'integrator','surface':'claude','permission':'source-write',
                    'model':'sonnet','effort':'medium','source_owner':True}],
          'workers':[],'checks':[['python','-V']], 'allowed_paths':['src/**','tests/**'],
          'protected_paths':['AGENTS.md','CLAUDE.md','.ai/**','.github/**']}
    def avail(evidence='UNIT TEST ONLY; no real platform was observed'):
        return {'claude':{'sonnet':{'status':'verified','auth':'subscription','evidence':evidence,
                 'verified_at':dt.datetime.now(dt.timezone.utc).isoformat()}}}
    def accepted(b, a):
        try: authorize(b, issue_receipt(b, {}, 'Fixture', 'TEST ONLY; not Philip approval'), {}, a); return True
        except Fault: return False

    with tempfile.TemporaryDirectory(prefix='pw-review-probe-') as td:
        root=Path(td); home=root/'fixture-home'; home.mkdir(); repo=root/'fixture-repo'; repo.mkdir()
        source=root/'source'; source.mkdir()
        (source/'SKILL.md').write_text('---\nname: fixture-skill\n---\nFixture only.\n', encoding='utf-8')
        (source/'LICENSE.txt').write_text('TEST FIXTURE ONLY — not a real third-party licence.\n', encoding='utf-8')
        (source/'old-resource.txt').write_text('old resource\n', encoding='utf-8')
        entry={'id':'fixture-skill','upstream_name':'fixture-skill','status':'custom','source_version':'fixture-v1'}
        staged=stage_local(home,source,entry)
        target=home/'.ai-dev-workflow/catalog/fixture-skill'
        accept_source(home,'fixture-skill',staged['folder_sha256'],'Test fixture','LICENSE.txt','TEST ONLY')
        cache=target/'__pycache__'; cache.mkdir()
        marker=cache/'unreviewed-marker.txt'; marker.write_text('INERT UNREVIEWED FILE\n', encoding='utf-8')
        unchanged=folder_hash(target)==staged['folder_sha256']
        promote(home,['fixture-skill'],repo,True)
        copied=[(repo/r/'fixture-skill/__pycache__/unreviewed-marker.txt').exists() for r in ('.claude/skills','.agents/skills')]
        add('P01','Unreviewed extra file rejected or excluded from BOTH hash and copies',
            'Receipt hash unchanged; inert extra file copied to both active mirrors' if unchanged and all(copied) else 'Rejected or excluded',
            not (unchanged and all(copied)), hash_unchanged=unchanged, copied_to_mirrors=copied,
            scope='Direct staging/accept_source/promote public library functions with a disposable fixture')
        # Remove inert fixture before next case. Source refresh is explicit and re-reviewed.
        marker.unlink(); cache.rmdir()
        old_hash=folder_hash(target)
        (source/'old-resource.txt').unlink()
        entry['source_version']='fixture-v2'
        refresh_custom(home,source,entry,old_hash,True)
        accept_source(home,'fixture-skill',folder_hash(target),'Test fixture','LICENSE.txt','TEST ONLY v2')
        promote(home,['fixture-skill'],repo,True)
        stale=[(repo/r/'fixture-skill/old-resource.txt').exists() for r in ('.claude/skills','.agents/skills')]
        add('P02','Deleted managed skill resource removed after reviewed version refresh',
            'Old resource remains in both active mirrors' if all(stale) else 'Removed',not any(stale),
            source_resource_exists=(target/'old-resource.txt').exists(),active_stale_files=stale)

        case=inside_scope('.CLAUDE/settings.json','.claude/**')
        add('P03','Windows case-insensitive protected scope recognizes .CLAUDE',
            str(case),case,scope='Pure scope predicate on Linux; NOT a Windows native exploit test')

        b=bundle(); a=avail()
        ok=accepted(b,a)
        add('P04','Execution consumer requires an actual integrity-bound evidence artefact',
            'Accepted free-text evidence without file/hash' if ok else 'Rejected',not ok,
            scope='authorize library function; no native model invocation')

        proof=root/'proof.txt';proof.write_text('Synthetic fixed-model evidence\n',encoding='utf-8')
        a=avail(str(proof));a['claude']['sonnet'].update(evidence_sha256=sha(proof),selection_mode='fixed',
            supported_efforts=['medium'],observed_model='different-model',effective_model='different-model')
        ok=accepted(b,a)
        add('P05','Fixed-route consumer rejects a known requested/served identity mismatch',
            'Accepted mismatched served model' if ok else 'Rejected',not ok)

        a=avail(str(proof));a['claude']['sonnet']['evidence_sha256']=sha(proof)
        proof.write_text('Changed after binding\n',encoding='utf-8')
        ok=accepted(b,a)
        add('C01','Changed hash-bound evidence is rejected','Rejected' if not ok else 'Accepted',not ok)

        r=issue_receipt(b,{},'Fixture','TEST ONLY'); b['allowed_paths'].append('extra/**')
        try: authorize(b,r,{},avail());ok=True
        except Fault:ok=False
        add('C02','Changing approved scope invalidates receipt','Rejected' if not ok else 'Accepted',not ok)

        b=bundle();b.update(mode='cross-platform-triad',phase='implementation',frontier_approved=True,data_policy_approved=True)
        b['routing']={'schema':1,'profile':'cross-claude','brain':'brain','implementer':'owner','reviewer':'review'}
        b['roles']=[
            {'id':'brain','kind':'planner','surface':'claude','model':'claude-fable-5-1','effort':'medium','permission':'read-only','source_owner':False},
            {'id':'owner','kind':'integrator','surface':'cursor','model':'auto','effort':'provider-managed','permission':'source-write','source_owner':True},
            {'id':'review','kind':'reviewer','surface':'codex','model':'gpt-6-astra','effort':'high','permission':'read-only','source_owner':False}]
        b['cursor_auto']={'approved':True,'allow_unknown_effective_model':True,'data_policy_approved':True,'no_paid_overage':True}
        a={}
        proof.write_text('Synthetic selector evidence; NO real Cursor tested\n',encoding='utf-8')
        for role in b['roles']:
            a.setdefault(role['surface'],{})[role['model']]={'status':'verified','auth':'subscription',
                'evidence':str(proof),'evidence_sha256':sha(proof),'verified_at':dt.datetime.now(dt.timezone.utc).isoformat(),
                'selection_mode':'auto' if role['model']=='auto' else 'fixed','effective_model':None,
                'supported_efforts':[role['effort']]}
        ok=accepted(b,a)
        add('C03','Approved Cursor Auto may leave backend identity undisclosed', 'Accepted' if ok else 'Rejected',ok,
            scope='Synthetic schema/authorization fixture, NOT live Auto or permissions test')

    result={'target':'attached PHILIP-AI-WORKFLOW-3.2.0 reference; NOT local ai-setup2 branch',
        'environment':sys.platform,'python':sys.version.split()[0],
        'run_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),
        'total':len(rows),'unmet_expectations':sum(not r['matches_expected'] for r in rows),
        'controls_matching':sum(r['matches_expected'] for r in rows),'cases':rows,
        'limitations':['No Windows filesystem test','No live model/CLI/payment test',
          'No host files or source tree were modified','These are focused probes, not a full-system failure rate']}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))
    # Exit reports probe completion, not target quality. Read unmet_expectations.
    return 0

if __name__=='__main__':
    raise SystemExit(main())
