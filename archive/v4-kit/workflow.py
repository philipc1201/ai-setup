#!/usr/bin/env python3
"""Source-only configuration maintenance. No model calls, network or daily task commands."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from native import VERSION
from native.deploy import activation_plan, doctor, read_json, reset_plan
from native.transaction import Conflict, apply_plan, atomic_write, json_bytes, rollback
from native.package import verify

ROOT = Path(__file__).resolve().parent


def save_preview(plan, output):
    if output.exists():
        raise Conflict('Preview output already exists; use a new filename')
    atomic_write(output, json_bytes(plan))
    return {'status': 'PREVIEW_ONLY', 'path': str(output.resolve()), 'digest': plan['digest'],
            'changes': [{'path': x['path'], 'action': 'archive' if x['after_sha256'] is None else 'replace' if x['before_sha256'] else 'create'} for x in plan['operations']]}


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8', errors='backslashreplace')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--home', type=Path, default=Path.home())
    parser.add_argument('--version', action='version', version=VERSION)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('preview', help='Preview native installation; does not alter runtime settings')
    p.add_argument('--out', type=Path, required=True)
    p = sub.add_parser('apply', help='Apply an inspected preview with exact backups')
    p.add_argument('plan', type=Path)
    p.add_argument('--digest', required=True)
    p = sub.add_parser('rollback', help='Restore exact previous bytes if no later edits exist')
    p.add_argument('receipt', type=Path)
    sub.add_parser('doctor', help='Verify deployed files; not a native behavior claim')
    sub.add_parser('verify-package', help='Check the active package content inventory')
    p = sub.add_parser('activate', help='Preview a reviewed skill in a specific project')
    p.add_argument('--repo', type=Path, required=True)
    p.add_argument('--id', required=True)
    p.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(argv)
    home = args.home.resolve()
    if args.command == 'preview':
        result = save_preview(reset_plan(ROOT, home), args.out)
    elif args.command == 'apply':
        result = apply_plan(read_json(args.plan), home / '.ai-dev-workflow/.local-backups', args.digest)
    elif args.command == 'rollback':
        result = rollback(args.receipt)
    elif args.command == 'doctor':
        result = doctor(home)
    elif args.command == 'verify-package':
        record = read_json(ROOT / 'PACKAGE-MANIFEST.json')
        if not record:
            raise Conflict('No package inventory is present')
        result = verify(ROOT, record)
    elif args.command == 'activate':
        result = save_preview(activation_plan(ROOT, home, args.repo, args.id), args.out)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if isinstance(result, dict) and result.get('package') == 'FAIL':
        return 2
    if args.command == 'doctor' and result.get('installation') != 'PASS':
        return 2
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (Conflict, OSError, ValueError) as exc:
        print(json.dumps({'status': 'REFUSED', 'reason': str(exc)}, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(2)
