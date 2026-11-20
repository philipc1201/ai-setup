"""Previewed file changes, exact disk backups, drift checks and rollback.

This is an operator utility, not a sandbox or an authorization service.
Plans and receipts may contain private configuration; keep them local.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import stat
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path


class Conflict(ValueError):
    pass


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def json_bytes(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def absolute(path) -> Path:
    return Path(os.path.abspath(path))


def safe_path(path) -> Path:
    path = absolute(path)
    for item in [path, *path.parents]:
        try:
            info = item.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & 0x400:
            raise Conflict(f'Link/reparse path requires separate review: {item}')
    return path


def scoped(path, roots) -> Path:
    path = safe_path(path)
    if not any(path.is_relative_to(safe_path(root)) and path != absolute(root) for root in roots):
        raise Conflict(f'Outside the declared file scope: {path}')
    return path


def file_hash(path) -> str | None:
    path = safe_path(path)
    if not path.exists():
        return None
    if not path.is_file():
        raise Conflict(f'Expected a regular file: {path}')
    return sha(path.read_bytes())


def atomic_write(path, data: bytes) -> None:
    path = safe_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    name = path.parent / ('.workflow-' + uuid.uuid4().hex + '.tmp')
    try:
        with name.open('xb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        # Windows may briefly lock an existing file; never relax permissions.
        delays = (0.05, 0.1, 0.2)
        for attempt in range(len(delays) + 1):
            try:
                os.replace(name, path)
                break
            except OSError as exc:
                if getattr(exc, 'winerror', None) not in (5, 32, 33) or attempt == len(delays):
                    raise
                time.sleep(delays[attempt])
    finally:
        if os.path.exists(name):
            os.unlink(name)


def plan_digest(plan) -> str:
    return sha(json.dumps({k: v for k, v in plan.items() if k != 'digest'},
                          sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode('utf-8'))


def make_plan(changes: dict, roots: list, label: str) -> dict:
    roots = [str(safe_path(root)) for root in roots]
    operations = []
    seen = set()
    for name, data in changes.items():
        path = scoped(name, roots)
        key = os.path.normcase(str(path))
        if key in seen:
            raise Conflict(f'Duplicate target: {path}')
        seen.add(key)
        before = file_hash(path)
        after = sha(data) if data is not None else None
        if before == after:
            continue
        operations.append({'path': str(path), 'before_sha256': before,
                           'after_sha256': after,
                           'content_b64': base64.b64encode(data).decode('ascii') if data is not None else None})
    plan = {'schema': 1, 'label': label, 'roots': roots, 'operations': operations}
    plan['digest'] = plan_digest(plan)
    return plan


def validate_plan(plan, expected_digest):
    if plan.get('schema') != 1 or expected_digest != plan.get('digest') or plan_digest(plan) != expected_digest:
        raise Conflict('Preview digest mismatch; regenerate and inspect the plan')
    seen = set()
    for op in plan['operations']:
        path = scoped(op['path'], plan['roots'])
        if os.path.normcase(str(path)) in seen:
            raise Conflict('Duplicate target in plan')
        seen.add(os.path.normcase(str(path)))
        data = base64.b64decode(op['content_b64'], validate=True) if op['content_b64'] is not None else None
        if (sha(data) if data is not None else None) != op['after_sha256']:
            raise Conflict(f'Invalid output content: {path}')
        if file_hash(path) != op['before_sha256']:
            raise Conflict(f'Changed since preview: {path}')


def set_file(path, data):
    path = safe_path(path)
    if data is None:
        # Only a verified individual file, never a recursive directory removal.
        if path.exists():
            if not path.is_file():
                raise Conflict(f'Expected file: {path}')
            path.unlink()
    else:
        atomic_write(path, data)


def apply_plan(plan, backup_root, expected_digest):
    validate_plan(plan, expected_digest)
    if not plan['operations']:
        return {'status': 'NO_CHANGE', 'changed_files': 0}
    backup_root = safe_path(backup_root)
    backup_root.mkdir(parents=True, exist_ok=True)
    lock = backup_root / 'active.lock'
    try:
        guard = lock.open('x', encoding='utf-8')
    except FileExistsError as exc:
        raise Conflict(f'Another operation or unfinished lock exists: {lock}') from exc
    with guard:
        guard.write(str(os.getpid()))
    folder = backup_root / (datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ-') + uuid.uuid4().hex[:8])
    receipt_path = folder / 'receipt.json'
    receipt = {'schema': 1, 'status': 'PREPARED', 'plan_digest': expected_digest,
               'label': plan['label'], 'roots': plan['roots'], 'operations': []}
    completed = []
    try:
        validate_plan(plan, expected_digest)
        folder.mkdir()
        for i, op in enumerate(plan['operations']):
            entry = {k: v for k, v in op.items() if k != 'content_b64'}
            entry['backup'] = None
            if op['before_sha256'] is not None:
                content = Path(op['path']).read_bytes()
                if sha(content) != op['before_sha256']:
                    raise Conflict(f'Changed before backup: {op["path"]}')
                backup = folder / f'{i:04d}.bin'
                atomic_write(backup, content)
                entry['backup'] = str(backup)
            receipt['operations'].append(entry)
        atomic_write(receipt_path, json_bytes(receipt))
        for op in plan['operations']:
            path = Path(op['path'])
            if file_hash(path) != op['before_sha256']:
                raise Conflict(f'Changed during apply: {path}')
            data = base64.b64decode(op['content_b64']) if op['content_b64'] is not None else None
            set_file(path, data)
            completed.append(op['path'])
            if file_hash(path) != op['after_sha256']:
                raise Conflict(f'Write verification failed: {path}')
        receipt['status'] = 'APPLIED'
        atomic_write(receipt_path, json_bytes(receipt))
        return {'status': 'APPLIED', 'changed_files': len(completed), 'receipt': str(receipt_path)}
    except Exception:
        unresolved = []
        for op in reversed(receipt['operations']):
            if op['path'] not in completed:
                continue
            try:
                if file_hash(op['path']) != op['after_sha256']:
                    raise Conflict('Concurrent edit; retained for operator recovery')
                set_file(op['path'], Path(op['backup']).read_bytes() if op['backup'] else None)
            except Exception as exc:
                unresolved.append({'path': op['path'], 'error': str(exc)})
        receipt['status'] = 'RECOVERY_REQUIRED' if unresolved else 'ROLLED_BACK_AFTER_ERROR'
        receipt['unresolved'] = unresolved
        if folder.exists():
            atomic_write(receipt_path, json_bytes(receipt))
        raise
    finally:
        lock.unlink()


def rollback(receipt_path):
    receipt_path = safe_path(receipt_path)
    receipt = json.loads(receipt_path.read_text(encoding='utf-8'))
    if receipt['status'] != 'APPLIED':
        raise Conflict('Only an applied, unchanged transaction can be rolled back')
    changes = {}
    for op in receipt['operations']:
        path = scoped(op['path'], receipt['roots'])
        if file_hash(path) != op['after_sha256']:
            raise Conflict(f'Changed after installation; refusing rollback: {path}')
        data = None
        if op['backup']:
            backup = scoped(op['backup'], [receipt_path.parent])
            data = backup.read_bytes()
            if sha(data) != op['before_sha256']:
                raise Conflict(f'Corrupted backup: {backup}')
        changes[path] = data
    inverse = make_plan(changes, receipt['roots'], 'rollback ' + receipt['label'])
    result = apply_plan(inverse, receipt_path.parent.parent, inverse['digest'])
    receipt['status'] = 'ROLLED_BACK'
    atomic_write(receipt_path, json_bytes(receipt))
    return result
