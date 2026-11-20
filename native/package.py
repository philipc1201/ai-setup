"""A content inventory, not proof of model behavior or skill quality."""
from pathlib import Path
from .transaction import Conflict, file_hash, sha


def manifest(files):
    return {'version': '4.0.0', 'scope': 'active-native-helper', 'files': [
        {'path': name.replace('\\', '/'), 'bytes': len(data), 'sha256': sha(data)}
        for name, data in sorted(files.items())]}


def verify(root, record):
    root = Path(root).resolve()
    failures = []
    for item in record['files']:
        path = root / item['path']
        if path.is_absolute() and not path.resolve().is_relative_to(root):
            raise Conflict('Manifest path outside package')
        if file_hash(path) != item['sha256']:
            failures.append(item['path'])
    return {'package': 'PASS' if not failures else 'FAIL', 'checked': len(record['files']), 'failures': failures}
