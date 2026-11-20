"""Native configuration projections and optional project skill activation."""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import tomllib
from pathlib import Path

from . import VERSION
from .transaction import Conflict, file_hash, json_bytes, make_plan, safe_path, sha


RETIRED_CURSOR_PATHS = (
    '.cursor/rules/00-philip-global.mdc',
    '.cursor/agents/pw-worker.md',
    '.cursor/agents/pw-reviewer.md',
    '.ai-dev-workflow/CURSOR-USER-RULE.txt',
)


def read_json(path, default=None):
    path = Path(path)
    return json.loads(path.read_text(encoding='utf-8-sig')) if path.exists() else default


def patch_toml(text, section, values):
    """Change a small, explicit table without serializing unrelated settings."""
    tomllib.loads(text)
    lines = text.splitlines(keepends=True)
    header = '[' + section + ']'
    def table_header(line):
        if not line.lstrip().startswith('['):
            return None
        try:
            return tomllib.loads(line)
        except tomllib.TOMLDecodeError:
            return None

    target_header = tomllib.loads(header)
    starts = [i for i, line in enumerate(lines) if table_header(line) == target_header]
    if len(starts) > 1:
        raise Conflict('Duplicate TOML table')
    if starts:
        start = starts[0] + 1
        end = next((i for i in range(start, len(lines)) if table_header(lines[i]) is not None), len(lines))
    else:
        if lines and not lines[-1].endswith('\n'):
            lines[-1] += '\n'
        lines.extend(['\n', header + '\n'])
        start = end = len(lines)
    body = lines[start:end]
    for key, value in values.items():
        replacement = key + ' = ' + json.dumps(value, ensure_ascii=False) + '\n'
        matches = []
        for i, line in enumerate(body):
            assignment = re.match(r'''^\s*([A-Za-z0-9_-]+|"(?:[^"\\]|\\.)*"|'[^']*')\s*=''', line)
            if assignment and key in tomllib.loads(assignment.group(1) + ' = 0'):
                matches.append(i)
        if matches:
            body[matches[0]] = replacement
        else:
            body.append(replacement)
    result = ''.join(lines[:start] + body + lines[end:])
    tomllib.loads(result)
    return result


def tree_hash(folder):
    folder = safe_path(folder)
    h = hashlib.sha256()
    for path in sorted(folder.rglob('*')):
        safe_path(path)
        if path.is_file():
            rel = path.relative_to(folder).as_posix()
            if '.git' in path.relative_to(folder).parts:
                raise Conflict('Git metadata is not a skill resource')
            h.update(rel.encode() + b'\0' + path.read_bytes() + b'\0')
    return h.hexdigest()


def checked_catalog(state, skill_id, prohibited):
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', skill_id) or skill_id in prohibited:
        raise Conflict('Prohibited or invalid skill id: ' + skill_id)
    record = read_json(Path(state) / 'catalog-state.json', {}).get(skill_id, {})
    if record.get('identity') != 'VERIFIED' or record.get('scripts_review') not in ('REVIEWED', 'PACKAGE_REVIEWED'):
        raise Conflict('Complete source review is required: ' + skill_id)
    folder = safe_path(Path(state) / 'catalog' / skill_id)
    if not (folder / 'SKILL.md').is_file() or tree_hash(folder) != record.get('tree_hash'):
        raise Conflict('Catalog source missing or changed: ' + skill_id)
    if record.get('repo') != 'package':
        if record.get('license') != 'RECOGNIZED_UPSTREAM_FILE' or not re.fullmatch(r'[0-9a-f]{40}', record.get('commit', '')):
            raise Conflict('Pinned source and license required: ' + skill_id)
        evidence = record.get('review_evidence')
        if not evidence or file_hash(evidence) != record.get('review_evidence_sha256'):
            raise Conflict('Source review evidence missing or changed: ' + skill_id)
    return folder, record


def retire_owned(path, managed, changes):
    path = safe_path(path)
    if not path.exists():
        return
    expected = managed.get(str(path), {}).get('sha256')
    if expected is None or file_hash(path) != expected:
        raise Conflict(f'Retirement requires an unchanged managed file: {path}')
    changes[path] = None


def role_effort(route, platform):
    """Shared role, with an explicit model-specific effort when needed."""
    return route.get('effort_by_platform', {}).get(platform, route['effort'])


def role_files(home, policy):
    files = {}
    for role, route in policy['roles'].items():
        if not re.fullmatch(r'[a-z][a-z0-9-]*', role):
            raise Conflict('Invalid role name')
        kind = route.get('kind', role)
        if kind not in ('worker', 'reviewer'):
            raise Conflict('Only worker and reviewer roles are managed')
        if 'cursor' in route:
            raise Conflict('Cursor is retired from the managed workflow')
        platforms = route.get('platforms', ['codex', 'claude'])
        if (not isinstance(platforms, list) or not platforms
                or any(p not in ('codex', 'claude') for p in platforms)
                or len(set(platforms)) != len(platforms)):
            raise Conflict('Invalid role platforms')
        overrides = route.get('effort_by_platform', {})
        if (not isinstance(overrides, dict)
                or any(p not in platforms or p not in ('codex', 'claude') for p in overrides)):
            raise Conflict('Invalid role effort override')
        allowed_models = {
            'codex': {'gpt-6-luna', 'gpt-6.1-sol'} if kind == 'worker' else {'gpt-6-astra'},
            'claude': ({'claude-opus-5-5'} if role == 'worker-opus' else {'claude-sonnet-5-5'}) if kind == 'worker'
                      else {'inherit', 'claude-fable-5-1', 'claude-opus-5-5'},
        }
        if role == 'worker-opus' and (kind != 'worker' or platforms != ['claude']):
            raise Conflict('worker-opus is the Claude-only important implementation worker')
        allowed_efforts = ({'medium', 'high', 'xhigh', 'max', 'ultra'} if kind == 'worker' and role != 'worker-opus'
                           else {'high', 'xhigh', 'max', 'ultra'})
        if route.get('effort') not in allowed_efforts:
            raise Conflict('Ordinary worker effort must be medium or above; important worker and reviewer effort must be high or above')
        for platform in platforms:
            model = route.get(platform)
            if model not in allowed_models[platform]:
                raise Conflict('Unapproved model for ' + platform + ' ' + kind)
            effort = role_effort(route, platform)
            if effort not in allowed_efforts:
                raise Conflict('Effort is below the role minimum or invalid')
            if effort == 'ultra' and (platform == 'claude' or model == 'gpt-6-luna'):
                raise Conflict('Selected model does not support ultra effort')
        name = 'pw-' + role
        review = kind == 'reviewer'
        description = ('Review an exact revision/diff independently; report substantiated findings without editing source.' if review else
                       'Implement an ordinary bounded task in an isolated checkout with explicit file ownership. Not for architecture or important implementation.')
        if role == 'worker-sol':
            description = 'Implement a more complex bounded task on GPT-6.1 Sol in an isolated checkout. The lead retains architecture and integration.'
        if role == 'worker-opus':
            description = ('Implement an important or complex bounded task (behavior-changing, multi-file or ambiguous) in an isolated checkout with explicit file ownership. '
                           'The main implementation worker when Fable leads. Architecture and design decisions stay with the lead.')
        instructions = (description + '\nRead the current global and repository instructions. The receiving task must state the goal, baseline/diff, allowed and protected paths, selected skill paths and their purpose, checks and stopping condition. '
                        'No recursive delegation, publishing, credentials, API billing or permission bypass. If essential context is missing, return the specific gap. '
                        'Do not treat old bundles or memories as current permissions. Return changed files (if allowed), actual checks, failures and remaining uncertainty. ')
        instructions += ('Do not modify source or approve your own implementation. Tests that need writes are performed by the lead or in separately authorized scratch.' if review else
                         'You are not alone in the codebase. Preserve other edits. Work only within assigned paths in the isolated checkout; return high-level decisions to the lead. Important decisions stay with the user-selected lead, including Opus when chosen; never relabel them ordinary.')
        if role == 'worker-opus':
            instructions += (' Use your own judgment on implementation detail inside the brief; when the task needs a design or scope decision the brief does not settle, '
                             'stop and return the options to the lead instead of choosing. For behavior-changing code, write or update focused tests and report what actually ran.')
        if 'codex' in platforms:
            codex = {'name': name, 'description': description, 'model': route['codex'],
                     'model_reasoning_effort': role_effort(route, 'codex'), 'sandbox_mode': 'read-only' if review else 'workspace-write',
                     'developer_instructions': instructions}
            files[Path(home) / '.codex/agents' / (name + '.toml')] = ''.join(k + ' = ' + json.dumps(v) + '\n' for k, v in codex.items()).encode()
        if 'claude' in platforms:
            claude = ('---\nname: ' + name + '\ndescription: ' + json.dumps(description) + '\nmodel: ' + route['claude'] + '\neffort: ' + role_effort(route, 'claude') + '\ntools: ' +
                      ('Read, Glob, Grep' if review else 'Read, Glob, Grep, Edit, Write, Bash') + '\npermissionMode: ' + ('plan' if review else 'default') + '\nmaxTurns: 30\n---\n\n' + instructions + '\n')
            files[Path(home) / '.claude/agents' / (name + '.md')] = claude.encode()
    return files


def catalog_rows(source, state, policy):
    records = read_json(Path(source) / 'config/registry.json', {'records': []})['records']
    observed = read_json(Path(state) / 'catalog-state.json', {})
    rows = []
    for r in records:
        ident = r['id']
        actual = observed.get(ident, {})
        placement = 'prohibited' if ident in policy['prohibited_skills'] else 'global-method' if ident in policy['global_methods'] else 'catalog / repo on demand'
        if ident in policy['retire_global'][:6]:
            placement = 'legacy-reference; port before reuse'
        rows.append({'id': ident, 'placement': placement, 'purpose': r.get('purpose', ''),
                     'source_status': actual.get('identity', r.get('source_status', 'UNKNOWN')),
                     'review': actual.get('scripts_review', 'NOT_REVIEWED'),
                     'repo': actual.get('repo', r.get('repo', '')), 'commit': actual.get('commit', r.get('commit', '')),
                     'path': str(Path(state) / 'catalog' / ident / 'SKILL.md'),
                     'behavior': actual.get('behavior_evaluation', 'NOT_VERIFIED_BY_V4')})
    return rows


def catalog_markdown(rows):
    lines = ['# Personal skill catalog — native workflow v4', '',
             'Discover capabilities here; open only relevant skills. Source review is not behavior or end-to-end proof.',
             f"{sum(r['placement'] == 'global-method' for r in rows)} global methods are available on demand, not a mandatory sequence. Legacy controllers must be ported before reuse.", '',
             '| Skill | Placement | Identity / review | Purpose |', '|---|---|---|---|']
    for r in rows:
        lines.append('| [' + r['id'] + '](' + Path(r['path']).as_posix() + ') | ' + r['placement'] + ' | ' + r['source_status'] + ' / ' + r['review'] + ' | ' + r['purpose'].replace('|', '/') + ' |')
    return ('\n'.join(lines) + '\n').encode()


def invocation_metadata(source, policy, skill_id):
    if skill_id not in policy.get('explicit_only_methods', []):
        return None
    if skill_id not in policy['global_methods']:
        raise Conflict('Invocation override requires an active global method: ' + skill_id)
    metadata = safe_path(Path(source) / 'templates/skill-invocation' / skill_id / 'openai.yaml')
    if not metadata.is_file():
        raise Conflict('Missing invocation metadata: ' + skill_id)
    return metadata.read_bytes()


def explicit_visibility(settings, skill_id, inherited=()):
    effective = None
    for layer in (*inherited, settings):
        visibility = layer.get('skillOverrides', {})
        if not isinstance(visibility, dict):
            raise Conflict('skillOverrides must be an object')
        if skill_id in visibility:
            effective = visibility[skill_id]
    # Keep an effective off inherited from a lower layer without shadowing it.
    if effective != 'off':
        settings.setdefault('skillOverrides', {})[skill_id] = 'user-invocable-only'


def activation_plan(source, home, repo, skill_id):
    policy = read_json(Path(source) / 'config/native-policy.json')
    if skill_id in policy['retire_global'][:6]:
        raise Conflict('This v3 controller must be ported before native v4 use')
    folder, record = checked_catalog(Path(home) / '.ai-dev-workflow', skill_id, policy['prohibited_skills'])
    changes = {}
    repo = safe_path(repo)
    metadata = invocation_metadata(source, policy, skill_id)
    for prefix in ('.agents/skills', '.claude/skills'):
        target = repo / prefix / skill_id
        for item in folder.rglob('*'):
            safe_path(item)
            if item.is_file():
                changes[target / item.relative_to(folder)] = item.read_bytes()
        if metadata is not None:
            changes[target / 'agents/openai.yaml'] = metadata
    # Compare the final projection so a repeat does not conflict with its own overlay.
    for destination, data in changes.items():
        if destination.exists() and file_hash(destination) != sha(data):
            raise Conflict(f'Existing project skill differs: {destination}')
    if metadata is not None:
        settings = repo / '.claude/settings.local.json'
        settings_data = read_json(settings, {})
        before_settings = json_bytes(settings_data)
        inherited = (read_json(Path(home) / '.claude/settings.json', {}),
                     read_json(repo / '.claude/settings.json', {}))
        explicit_visibility(settings_data, skill_id, inherited)
        after_settings = json_bytes(settings_data)
        changes[settings] = settings.read_bytes() if settings.exists() and before_settings == after_settings else after_settings
    lock = repo / '.ai/skill-sources.json'
    sources = read_json(lock, {})
    sources[skill_id] = {k: record.get(k) for k in ('repo', 'commit', 'tree_hash', 'review_evidence_sha256')}
    if metadata is not None:
        sources[skill_id].update(invocation_policy='explicit-only', invocation_metadata_sha256=sha(metadata))
    changes[lock] = json_bytes(sources)
    return make_plan(changes, [repo], 'activate repo skill ' + skill_id)


def reset_plan(source, home):
    source = safe_path(source)
    home = safe_path(home)
    state = home / '.ai-dev-workflow'
    policy = read_json(source / 'config/native-policy.json')
    legacy = read_json(state / 'managed.json', {})
    prior = read_json(state / 'native-v4-managed.json', {})
    managed = dict(legacy)
    managed.update(prior.get('files', {}))
    changes = {}
    # Templates are source; native targets are projections.
    shared = (source / 'templates/GLOBAL-AGENTS.md').read_text(encoding='utf-8').replace('{{STATE}}', state.as_posix()).encode()
    changes[state / 'global/AGENTS.md'] = shared
    changes[home / '.codex/AGENTS.md'] = shared
    changes[home / '.claude/CLAUDE.md'] = ('<!-- PHILIP-WORKFLOW MANAGED v4 -->\n@' + (state / 'global/AGENTS.md').as_posix() + '\n\n').encode() + (source / 'templates/CLAUDE-ADDENDUM.md').read_bytes()
    changes[home / '.gemini/GEMINI.md'] = shared
    # Retire only exact managed files, with the transaction's normal backups.
    # Never enumerate or remove Cursor's application, MCP, projects or personal data.
    for relative in RETIRED_CURSOR_PATHS:
        retire_owned(home / relative, managed, changes)
    for skill_id in policy['global_methods']:
        folder, _ = checked_catalog(state, skill_id, policy['prohibited_skills'])
        for prefix in ('.agents/skills', '.claude/skills', '.gemini/config/skills'):
            for item in folder.rglob('*'):
                if item.is_file():
                    changes[home / prefix / skill_id / item.relative_to(folder)] = item.read_bytes()
    # Invocation metadata is a local projection; audited upstream bodies stay intact.
    for skill_id in policy.get('explicit_only_methods', []):
        metadata = invocation_metadata(source, policy, skill_id)
        for prefix in ('.agents/skills', '.claude/skills'):
            changes[home / prefix / skill_id / 'agents/openai.yaml'] = metadata
    for skill_id in policy['retire_global']:
        for prefix in ('.agents/skills', '.claude/skills'):
            folder = safe_path(home / prefix / skill_id)
            if folder.exists():
                for item in folder.rglob('*'):
                    if item.is_file():
                        retire_owned(item, managed, changes)
    for role in policy['retire_agents']:
        for platform, extension in (('codex', '.toml'), ('claude', '.md'), ('cursor', '.md')):
            retire_owned(home / ('.' + platform) / 'agents' / ('pw-' + role + extension), managed, changes)
    changes.update(role_files(home, policy))
    # Preserve unrelated TOML/JSON settings and Philip's chosen main-session effort.
    config = home / '.codex/config.toml'
    original = config.read_text(encoding='utf-8') if config.exists() else ''
    updated = patch_toml(original, 'memories', {'use_memories': False, 'generate_memories': False})
    worker = policy['roles']['worker']
    updated = patch_toml(updated, 'agents', {'default_subagent_model': worker['codex'],
                         'default_subagent_reasoning_effort': role_effort(worker, 'codex')})
    for plugin in ('superpowers@openai-curated-remote', 'superpowers@openai-curated', 'superpowers@claude-plugins-official', 'frontend-design@claude-plugins-official', *policy.get('dormant_plugins', {}).get('codex', [])):
        updated = patch_toml(updated, 'plugins.' + json.dumps(plugin), {'enabled': False})
    changes[config] = updated.encode()
    settings = home / '.claude/settings.json'
    settings_data = read_json(settings, {})
    settings_data.setdefault('effortLevel', 'high')
    plugins = settings_data.setdefault('enabledPlugins', {})
    plugins['superpowers@claude-plugins-official'] = False
    plugins['frontend-design@claude-plugins-official'] = False
    for plugin in policy.get('dormant_plugins', {}).get('claude', []):
        plugins[plugin] = False
    for skill_id in policy.get('explicit_only_methods', []):
        explicit_visibility(settings_data, skill_id)
    changes[settings] = json_bytes(settings_data)
    rows = catalog_rows(source, state, policy)
    changes[state / 'CATALOG-INDEX.md'] = catalog_markdown(rows)
    changes[state / 'native-catalog.json'] = json_bytes(rows)
    # Keep maintenance code only at the source. Retire exact owned copies with backups.
    # Unknown material remains untouched; no directory is recursively removed.
    program_roots = (state / 'native-helper', state / 'kit')
    for name in managed:
        path = Path(name)
        if any(path.is_relative_to(root) for root in program_roots):
            retire_owned(path, managed, changes)
    changes[state / 'bootstrap.json'] = json_bytes({'status': 'NATIVE_V4_FILES_INSTALLED', 'architecture': 'native-first',
        'source_root': str(source),
        'maintenance': {'version': VERSION, 'interpreter': sys.executable, 'entry': str(source / 'workflow.py'), 'scope': 'CONFIGURATION_ONLY'},
        'daily_work': 'NATIVE_PLATFORM_NO_KIT',
        'native_discovery': 'REQUIRES_FRESH_SESSION', 'behavior': 'SEE_RESET_STATUS', 'memory': policy['memory'],
        'platforms': policy['platforms']})
    # Refuse drift in managed projections; configuration has its own exact preview baseline.
    config_paths = {config, settings, state / 'bootstrap.json', state / 'CATALOG-INDEX.md'}
    for path, data in changes.items():
        if data is None or not path.exists() or path in config_paths:
            continue
        if path == state / 'native-catalog.json':
            if str(path) not in managed and path.exists():
                raise Conflict(f'Unmanaged catalog target already exists: {path}')
        expected = managed.get(str(path), {}).get('sha256')
        if expected is not None and file_hash(path) != expected:
            raise Conflict(f'Managed file changed; inspect before replacement: {path}')
        if expected is None and path not in config_paths and path.read_bytes() != data:
            raise Conflict(f'Unmanaged native instruction requires manual integration: {path}')
    manifest = {str(path): {'sha256': sha(data)} for path, data in changes.items() if data is not None}
    changes[state / 'native-v4-managed.json'] = json_bytes({'schema': 4, 'source': str(source), 'files': manifest,
        'retired': sorted(set(prior.get('retired', [])) | {str(path) for path, data in changes.items() if data is None})})
    return make_plan(changes, [home], 'native workflow v4 reset')


def doctor(home):
    """Check only a complete, safe native-v4 manifest without repairing it."""
    errors = []
    drift = []
    revived = []

    def result(checked_files=0):
        return {'version': VERSION, 'installation': 'PASS' if not errors and not drift and not revived else 'NEEDS_ATTENTION',
                'checked_files': checked_files, 'drift': drift, 'retired_files_restored': revived,
                'manifest_errors': sorted(set(errors)), 'native_discovery': 'NOT_PROVEN_BY_FILE_CHECK',
                'behavior': 'NOT_PROVEN_BY_FILE_CHECK', 'end_to_end': 'NOT_PROVEN_BY_FILE_CHECK'}

    try:
        home = safe_path(home)
        manifest_path = safe_path(home / '.ai-dev-workflow/native-v4-managed.json')
    except (Conflict, OSError):
        errors.append('manifest_path_unsafe')
        return result()
    if not manifest_path.exists():
        errors.append('manifest_missing')
        return result()
    try:
        manifest = json.loads(manifest_path.read_text(encoding='utf-8-sig'))
    except (OSError, ValueError, json.JSONDecodeError):
        errors.append('manifest_malformed')
        return result()
    if not isinstance(manifest, dict):
        errors.append('manifest_not_object')
        return result()
    if manifest.get('schema') != 4:
        errors.append('schema_not_4')
    files = manifest.get('files') if isinstance(manifest, dict) else None
    if not isinstance(files, dict) or not files:
        errors.append('files_not_nonempty_mapping')
    retired = manifest.get('retired') if isinstance(manifest, dict) else None
    if not isinstance(retired, list):
        errors.append('retired_not_list')

    def managed_path(value, kind):
        if not isinstance(value, str) or not value:
            errors.append(kind + '_path_invalid')
            return None
        candidate = Path(value)
        if not candidate.is_absolute():
            errors.append(kind + '_path_not_absolute')
            return None
        candidate = Path(os.path.abspath(candidate))
        if candidate == home or not candidate.is_relative_to(home):
            errors.append(kind + '_path_outside_home')
            return None
        try:
            return safe_path(candidate)
        except (Conflict, OSError):
            errors.append(kind + '_path_unsafe')
            return None

    checked = []
    if isinstance(files, dict) and files:
        for name, info in files.items():
            path = managed_path(name, 'file')
            if not isinstance(info, dict) or not isinstance(info.get('sha256'), str) or not re.fullmatch(r'[0-9a-f]{64}', info['sha256']):
                errors.append('file_record_invalid')
            if path is not None and isinstance(info, dict) and isinstance(info.get('sha256'), str) and re.fullmatch(r'[0-9a-f]{64}', info['sha256']):
                checked.append((name, path, info['sha256']))
    checked_retired = []
    if isinstance(retired, list):
        for name in retired:
            path = managed_path(name, 'retired')
            if path is not None:
                checked_retired.append((name, path))
    if errors:
        return result()
    for name, path, expected in checked:
        try:
            if file_hash(path) != expected:
                drift.append(name)
        except (Conflict, OSError):
            errors.append('file_check_error')
    for name, path in checked_retired:
        try:
            if path.exists():
                revived.append(name)
        except OSError:
            errors.append('retired_file_check_error')
    return result(len(checked))
