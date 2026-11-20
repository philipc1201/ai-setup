"""Re-run the Codex audit counter-examples A01-A09 against the FIXED kit and judge each against the expected post-fix behaviour.
Mirrors C:/Users/phili/.codex/visualizations/2026/09/05/01a06fd5-b819-7351-9882-058609e1a0a5/workflow-audit/reproduce_findings.py
(same fixtures, same isolation: temp roots, fixture gitconfig, no user home).
Usage: <venv python> reverify_A01_A09.py [kit_root] [out_json]
Defaults: kit_root = parents[2] of this file (when placed under <kit>/evidence/reverification/), out_json = results.json next to it.
Exit 0 only if every expectation holds. Never touches the real user home."""
from pathlib import Path
import os, sys, tempfile, json, subprocess, shutil
HERE = Path(__file__).resolve()
KIT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parents[2]
OUT = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else HERE.parent / 'results.json'
SCRATCH = Path(tempfile.mkdtemp(prefix='reverify-'))
sys.path.insert(0, str(KIT))
os.environ.update({'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': str(SCRATCH / 'fixture-gitconfig'), 'GIT_TERMINAL_PROMPT': '0', 'PYTHONDONTWRITEBYTECODE': '1'})
(SCRATCH / 'fixture-gitconfig').write_text('', encoding='utf-8')
tempfile.tempdir = str(SCRATCH)
from engine.core import *
from engine import gates, install, catalogue, workers
from tests.test_control import make_repo, bundle, worker, availability

RESULTS = []


def cli(*args, cwd=None, utf8=True):
    argv = [sys.executable] + (['-X', 'utf8'] if utf8 else ['-X', 'utf8=0']) + [str(KIT / 'workflow.py'), *args]
    env = {k: v for k, v in os.environ.items() if k not in {'PYTHONUTF8', 'PYTHONIOENCODING'}}
    r = subprocess.run(argv, cwd=str(cwd or KIT), capture_output=True, env=env)
    return r.returncode, r.stdout.decode('utf-8', 'replace'), r.stderr.decode('utf-8', 'replace')


def approval(root, repo, b, sub='receipts'):
    return gates.approve(b, repo, root / sub, 'Fixture reviewer', digest(b)[:12], 'Synthetic test approval only')


def governed_repo(root, mode, platform):
    repo = make_repo(root); install.init_project(repo, root, mode, platform); git(repo, 'add', '.'); git(repo, 'commit', '-m', 'fixture governance'); return repo


def expect(checks, **detail):
    return {'expectations': checks, 'all_met': all(v for _, v in checks), **detail}


def a01(root):
    repo = governed_repo(root, 'cross-platform-triad', 'cursor')
    # documented OLD destination (untracked, not ignored) must now be refused
    rc_old, _, err_old = cli('draft', '--repo', str(repo), '--out', str(repo / '.ai/discovery-bundle.json'), cwd=repo)
    old_exists = (repo / '.ai/discovery-bundle.json').exists()
    # new documented destination, no --platform: must follow SETUP-STATE
    rc_new, _, err_new = cli('draft', '--repo', str(repo), '--out', str(repo / '.ai/local/discovery-bundle.json'), cwd=repo)
    b = read_json(repo / '.ai/local/discovery-bundle.json') if rc_new == 0 else {}
    plat = (b.get('agents') or [{}])[0].get('platform')
    return expect([('old untracked destination refused (exit 2, BLOCKED, file absent)', rc_old == 2 and 'BLOCKED' in err_old and not old_exists),
                   ('ignored destination accepted (exit 0)', rc_new == 0),
                   ('draft mode follows SETUP-STATE (cross-platform-triad)', b.get('mode') == 'cross-platform-triad'),
                   ('draft platform follows SETUP-STATE (cursor)', plat == 'cursor'),
                   ('primary checkout stays clean', clean(repo))],
                  old_path={'rc': rc_old, 'stderr': err_old.strip()[:300]}, new_path={'rc': rc_new, 'stderr': err_new.strip()[:300], 'mode': b.get('mode'), 'platform': plat})


def a02(root):
    repo = governed_repo(root, 'single-primary-dispatch', 'codex')
    b = bundle(repo); b['agents'].append(worker(root, repo)); write_json(repo / '.ai/local/implementation-bundle.json', b)
    v = availability(root, b['agents']); receipt = approval(root, repo, b)
    authorized = gates.authorize(b, receipt, v, repo)
    try:
        a = workers.prepare(repo, b, receipt, v, 'one'); prepared = head(Path(a['worktree'])) == b['base_sha']; msg = 'PREPARED'
    except GateError as e:
        prepared = False; msg = str(e)
    # the clean gate itself is kept: an untracked bundle at the old path still dirties the primary
    write_json(repo / '.ai/implementation-bundle.json', b); still_blocked = not clean(repo)
    return expect([('bundle under ignored .ai/local: approve/authorize/prepare succeed', authorized and prepared),
                   ('worktree at approved baseline', prepared),
                   ('clean gate retained for untracked files (old path still dirties primary)', still_blocked)], prepare_result=msg)


def a03(root):
    install.bootstrap(root, True); repo = governed_repo(root, 'single-primary-dispatch', 'codex')
    b = bundle(repo); b['agents'].append(worker(root, repo)); rid = 'social-visual-production'
    b['selections'] = [{'id': rid, 'phase': 'implementation', 'surface': 'social', 'operation': 'build'}] + [{'id': d, 'phase': 'implementation', 'surface': 'social', 'operation': 'method'} for d in registry()[rid]['dependencies']]
    v = availability(root, b['agents']); receipt = approval(root, repo, b)
    current_before = (repo / '.ai/CURRENT-STATE.json').read_bytes()
    try:
        workers.prepare(repo, b, receipt, v, 'one'); pre = 'PREPARED_WITHOUT_PROMOTION'
    except GateError as e:
        pre = str(e)
    # the existing worker id: the refusal must come from the promotion guard, and leave neither a worktree nor a branch behind
    no_worktree_left = not (root / 'worker-one').exists() and git(repo, 'show-ref', '--verify', 'refs/heads/pw/one', check=False).returncode != 0
    promoted = install.promote(root, repo, b, receipt, v); p = read_json(repo / '.ai/local/PROMOTED.json')
    a = workers.prepare(repo, b, receipt, v, 'one'); wt = Path(a['worktree'])
    installed = {r['id']: r['installed_hash'] for r in p['records']}
    proj_path = repo / '.ai/local/worker-runs/one.projection.json'
    proj = read_json(proj_path) if proj_path.exists() else {}
    return expect([('prepare before promotion refused by the promotion guard, leaving no worktree or branch', 'promote the approved bundle before dispatch' in pre and no_worktree_left),
                   ('PROMOTED.json records phase/write_owner/base_sha/bundle', p.get('phase') == 'implementation' and p.get('write_owner') == 'main' and p.get('base_sha') == b['base_sha'] and digest(p.get('bundle', {})) == p.get('bundle_digest')),
                   ('promote returns dict status PROMOTED', isinstance(promoted, dict) and promoted.get('status') == 'PROMOTED'),
                   ('worker worktree has the promoted skill in both discovery dirs', (wt / '.claude/skills' / rid / 'SKILL.md').is_file() and (wt / '.agents/skills' / rid / 'SKILL.md').is_file()),
                   ('projected copies hash-match the parent installed_hash', tree_hash(wt / '.claude/skills' / rid) == installed.get(rid) and tree_hash(wt / '.agents/skills' / rid) == installed.get(rid)),
                   ('projection record written', bool(proj) and proj.get('bundle_digest') == digest(b)),
                   ('projection_check reports intact', workers.projection_check(repo, 'one', wt)['status'] == 'PROJECTION_INTACT'),
                   ('tracked CURRENT-STATE untouched and receipt still valid', (repo / '.ai/CURRENT-STATE.json').read_bytes() == current_before and clean(repo) and gates.authorize(b, receipt, v, repo)),
                   ('worker worktree clean after projection (inputs are git-ignored)', clean(wt))],
                  pre_promotion_prepare=pre, promoted_keys=sorted(p))


def a04(root):
    repo = make_repo(root); baseline = head(repo)
    p = repo / '.ai/local/unauthorized.txt'; p.parent.mkdir(parents=True); p.write_text('Synthetic unauthorized governance output', encoding='utf-8')
    r1 = workers.inspect(repo, baseline, ['src/**'], [])
    # compliant ignored build output with bracket names must not raise or be flagged
    (repo / '.gitignore').write_text('.ai/local/\n.next/\n', encoding='utf-8'); git(repo, 'add', '.gitignore'); git(repo, 'commit', '-m', 'ignore build output'); baseline2 = head(repo)
    d = repo / '.next/server/app/[slug]'; d.mkdir(parents=True); (d / 'page.js').write_text('x', encoding='utf-8')
    (repo / '.ai/local/unauthorized.txt').unlink(); os.rmdir(repo / '.ai/local'); os.rmdir(repo / '.ai')  # an ignored protected directory, even empty, is (correctly) a hit; remove it so only the build output remains
    r2 = workers.inspect(repo, baseline2, ['src/**'], [])
    return expect([('ignored file under protected .ai/** is a SCOPE_VIOLATION', r1['status'] == 'SCOPE_VIOLATION' and any('.ai/local' in x['path'] for x in r1['violations'])),
                   ('ignored framework build output outside protected roots passes without exception', r2['status'] == 'DIFF_SCOPE_PASS')],
                  first=r1['status'], second=r2['status'], ignored_protected=r1.get('ignored_protected'))


def a05(root):
    repo = make_repo(root); folder = repo / 'skills/brainstorming'; folder.mkdir(parents=True)
    (folder / 'SKILL.md').write_text('---\nname: brainstorming\ndescription: Audit fixture\n---\nRead references/constraints.md and helper.cmd\n', encoding='utf-8')
    (folder / 'references').mkdir(); (folder / 'references/constraints.md').write_text('Fixture extra instructions', encoding='utf-8'); (folder / 'helper.cmd').write_text('@echo fixture\n', encoding='utf-8')
    (repo / 'LICENSE').write_text('MIT License\nSynthetic fixture', encoding='utf-8'); git(repo, 'add', '.'); git(repo, 'commit', '-m', 'fixture skill')
    rec = dict(registry()['brainstorming']); rec.update(commit=head(repo), path_hint='skills/brainstorming')
    row = catalogue.stage_from_checkout(root / 'state', rec, repo)
    proof = root / 'curator.json'; write_json(proof, {'id': 'brainstorming', 'tree_hash': row['tree_hash'], 'decision': 'approve', 'reviewer': 'Fixture', 'dependencies_reviewed': True, 'read_files': ['SKILL.md']})
    try:
        catalogue.review_scripts(root / 'state', 'brainstorming', 'Fixture', str(proof)); partial = 'ACCEPTED'
    except GateError as e:
        partial = str(e)
    write_json(proof, {'id': 'brainstorming', 'tree_hash': row['tree_hash'], 'decision': 'approve', 'reviewer': 'Fixture', 'dependencies_reviewed': True, 'read_files': row['review_signals']})
    catalogue.review_scripts(root / 'state', 'brainstorming', 'Fixture', str(proof))
    try:
        catalogue.usable(root / 'state', 'brainstorming'); pin = 'USABLE_DESPITE_PIN_MISMATCH'
    except GateError as e:
        pin = str(e)
    return expect([('review_signals lists helper.cmd and references/constraints.md', 'helper.cmd' in row['review_signals'] and 'references/constraints.md' in row['review_signals']),
                   ('SKILL.md-only report refused, naming missing files', partial != 'ACCEPTED' and 'helper.cmd' in partial),
                   ('full-manifest report accepted', read_json(root / 'state/catalog-state.json')['brainstorming']['scripts_review'] == 'REVIEWED'),
                   ('usable() refuses registry pin drift', 'registry pin' in pin)],
                  review_signals=row['review_signals'], partial_report=partial[:200], pin_result=pin[:200])


def a06(root):
    install.bootstrap(root, True); repo = make_repo(root); b = bundle(repo)
    b['selections'] = [{'id': 'security-scanner-profile', 'phase': 'implementation', 'surface': 'project', 'operation': 'build'}]
    try:
        gates.validate(b); wrong_op = 'ACCEPTED'
    except GateError as e:
        wrong_op = str(e)
    b['selections'][0]['operation'] = 'tool-profile'; v = availability(root, b['agents']); receipt = approval(root, repo, b)
    result = install.promote(root, repo, b, receipt, v); p = read_json(repo / '.ai/local/PROMOTED.json')
    nm = {x['id']: x for x in result.get('not_materialised', [])} if isinstance(result, dict) else {}
    return expect([('profile with a non tool-profile operation is invalid', wrong_op != 'ACCEPTED'),
                   ('promotion is not silent: profile reported NOT_MATERIALISED', nm.get('security-scanner-profile', {}).get('status') == 'NOT_MATERIALISED'),
                   ('PROMOTED.json carries not_materialised', any(x.get('id') == 'security-scanner-profile' for x in p.get('not_materialised', []))),
                   ('no PASS wording in promotion output', 'PASS' not in json.dumps(result))], promotion_result=result)


def a07(root):
    repo = make_repo(root); b = bundle(repo)
    b['selections'] = [{'id': 'web-quality-audit', 'phase': 'implementation', 'surface': 'web', 'operation': 'review'}]
    try:
        gates.validate(b); msg = 'VALID'
    except GateError as e:
        msg = str(e)
    leaves = registry()['web-quality-audit']['dependencies']
    b['selections'] = [{'id': 'accessibility', 'phase': 'implementation', 'surface': 'web', 'operation': 'review'}]
    leaf_only = gates.validate(b)['status']
    return expect([('registry dependencies unchanged (owner decision: hard dependency kept)', leaves == ['performance', 'core-web-vitals', 'accessibility', 'seo', 'best-practices']),
                   ('router alone blocked with ALL missing ids named in one message', msg != 'VALID' and all(l in msg for l in leaves)),
                   ('explicit leaf without router stays valid', leaf_only == 'VALID_DRAFT')], message=msg)


def a08(root):
    old = root / '.codex/AGENTS.md'; old.parent.mkdir(); old.write_text('Existing user instructions', encoding='utf-8')
    preview = install.bootstrap(root, False)
    try:
        result = install.bootstrap(root, True)
    except GateError as e:
        result = str(e)
    files = [p for p in root.rglob('*') if p.is_file()]
    conflicts = preview.get('conflicts', [])
    return expect([('preview lists the unmanaged conflict', any(c.get('status') == 'unmanaged-exists' and c.get('path', '').endswith('AGENTS.md') for c in conflicts)),
                   ('preview lists the full plan (more than 3 paths)', len(preview.get('will_write', [])) > 3),
                   ('apply refuses before writing anything', isinstance(result, str) and 'nothing written' in result and len(files) == 1),
                   ('existing Codex file preserved', old.read_text(encoding='utf-8') == 'Existing user instructions'),
                   ('no half-installed Claude global', not (root / '.claude/CLAUDE.md').exists())],
                  preview_keys=sorted(preview), will_write=len(preview.get('will_write', [])), conflicts=conflicts, files_after=len(files))


def a09(root):
    report = install.bootstrap(root, True); kit = root / '.ai-dev-workflow/kit'
    try:
        ver = verify_package(kit)['status']
    except GateError as e:
        ver = 'BLOCKED: ' + str(e)
    d = install.doctor(root)
    return expect([('deployed kit verifies with its own SHA256SUMS subset', ver == 'PACKAGE_BYTES_VERIFIED'),
                   ('bootstrap records interpreter and version', report.get('kit', {}).get('interpreter') == sys.executable and bool(report.get('kit', {}).get('version'))),
                   ('doctor reports kit_verification', d.get('kit_verification') == 'PACKAGE_BYTES_VERIFIED')], verify=ver, kit=report.get('kit'))


CASES = [('A01-draft-mode-and-cleanliness', a01), ('A02-approved-bundle-blocks-worker', a02), ('A03-state-and-worker-skill-projection', a03),
         ('A04-ignored-protected-file-not-detected', a04), ('A05-source-pin-and-review-coverage', a05), ('A06-tool-profile-promotion-noop', a06),
         ('A07-web-quality-forces-all-leaves', a07), ('A08-preview-partial-install', a08), ('A09-installed-verifier-missing', a09)]
ok = True
for name, fn in CASES:
    with tempfile.TemporaryDirectory(prefix='case-') as d:
        try:
            row = {'case': name, **fn(Path(d))}
        except Exception as e:
            row = {'case': name, 'all_met': False, 'unexpected_exception': type(e).__name__ + ': ' + str(e)}
    ok = ok and row.get('all_met', False); RESULTS.append(row)
    print(('PASS ' if row.get('all_met') else 'FAIL ') + name, flush=True)
    for label, met in row.get('expectations', []):
        print(('   ok  ' if met else '   NOT ') + label)
    if 'unexpected_exception' in row:
        print('   ' + row['unexpected_exception'])
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes((json.dumps({'kit': str(KIT), 'interpreter': sys.executable, 'all_cases_met': ok, 'cases': RESULTS}, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))
shutil.rmtree(SCRATCH, ignore_errors=True)
print('RESULT:', 'ALL_EXPECTATIONS_MET' if ok else 'SOME_EXPECTATIONS_NOT_MET', '->', OUT)
sys.exit(0 if ok else 1)
