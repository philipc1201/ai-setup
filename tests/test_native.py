import json
import shutil
import uuid
import unittest
from pathlib import Path

from native.transaction import Conflict, apply_plan, make_plan, rollback


class Fixture(unittest.TestCase):
    def setUp(self):
        self.fixture_root = Path(__file__).resolve().parent / '_test-artifacts'
        self.root = self.fixture_root / uuid.uuid4().hex
        self.root.mkdir(parents=True)
        self.addCleanup(self.cleanup)
        self.scope = self.root / 'scope'
        self.scope.mkdir()
        self.backups = self.root / 'backups'
        self.path = self.scope / 'AGENTS.md'
        self.path.write_bytes(b'original\r\n')

    def cleanup(self):
        target = self.root.resolve()
        assert target.is_relative_to(self.fixture_root.resolve()) and target != self.fixture_root.resolve()
        shutil.rmtree(target)

    def plan(self, changes):
        return make_plan(changes, [self.scope], 'test')


class TransactionTests(Fixture):
    def test_preview_is_read_only(self):
        before = sorted(str(p) for p in self.root.rglob('*'))
        plan = self.plan({self.path: b'new'})
        self.assertEqual(self.path.read_bytes(), b'original\r\n')
        self.assertEqual(before, sorted(str(p) for p in self.root.rglob('*')))
        self.assertEqual(len(plan['operations']), 1)

    def test_drift_prevents_every_write(self):
        second = self.scope / 'CLAUDE.md'
        plan = self.plan({second: b'create', self.path: b'new'})
        self.path.write_bytes(b'user edit')
        with self.assertRaises(Conflict):
            apply_plan(plan, self.backups, plan['digest'])
        self.assertFalse(second.exists())
        self.assertEqual(self.path.read_bytes(), b'user edit')

    def test_backup_exact_bytes_and_rollback_new_and_archived_files(self):
        added = self.scope / 'new.md'
        unknown = self.scope / 'personal.txt'
        unknown.write_bytes(b'keep')
        plan = self.plan({self.path: None, added: b'new'})
        result = apply_plan(plan, self.backups, plan['digest'])
        self.assertFalse(self.path.exists())
        self.assertEqual(added.read_bytes(), b'new')
        receipt = json.loads(Path(result['receipt']).read_text())
        old = next(x for x in receipt['operations'] if x['path'] == str(self.path))
        self.assertEqual(Path(old['backup']).read_bytes(), b'original\r\n')
        rollback(Path(result['receipt']))
        self.assertEqual(self.path.read_bytes(), b'original\r\n')
        self.assertFalse(added.exists())
        self.assertEqual(unknown.read_bytes(), b'keep')

    def test_same_content_is_noop(self):
        self.assertEqual(self.plan({self.path: b'original\r\n'})['operations'], [])

    def test_digest_mismatch_and_modified_plan_refused(self):
        plan = self.plan({self.path: b'new'})
        with self.assertRaises(Conflict):
            apply_plan(plan, self.backups, 'wrong')
        plan['operations'][0]['path'] = str(self.scope / 'different')
        with self.assertRaises(Conflict):
            apply_plan(plan, self.backups, plan['digest'])
        self.assertEqual(self.path.read_bytes(), b'original\r\n')

    def test_paths_outside_scope_refused(self):
        with self.assertRaises(Conflict):
            self.plan({self.root / 'outside.txt': b'no'})

    def test_rollback_does_not_overwrite_later_edits(self):
        plan = self.plan({self.path: b'new'})
        result = apply_plan(plan, self.backups, plan['digest'])
        self.path.write_bytes(b'later edit')
        with self.assertRaises(Conflict):
            rollback(Path(result['receipt']))
        self.assertEqual(self.path.read_bytes(), b'later edit')

    def test_symlink_or_junction_ancestor_refused(self):
        link = self.scope / 'link'
        try:
            link.symlink_to(self.root, target_is_directory=True)
        except OSError:
            self.skipTest('symlink creation unavailable on this host')
        with self.assertRaises(Conflict):
            self.plan({link / 'outside.txt': b'no'})

    def test_failure_restores_all_changed_files(self):
        from unittest.mock import patch
        from native import transaction
        second = self.scope / 'second.md'
        plan = self.plan({self.path: b'new', second: b'new'})
        original = transaction.atomic_write
        def fail_once(path, data):
            if Path(path) == second and data == b'new':
                raise OSError('injected write failure')
            return original(path, data)
        with patch.object(transaction, 'atomic_write', fail_once):
            with self.assertRaises(OSError):
                apply_plan(plan, self.backups, plan['digest'])
        self.assertEqual(self.path.read_bytes(), b'original\r\n')
        self.assertFalse(second.exists())





class AtomicReplaceTests(Fixture):
    @staticmethod
    def denied(code):
        error = PermissionError(13, 'synthetic replace refusal')
        error.winerror = code
        return error

    def test_transient_windows_replace_refusal_retries_same_write(self):
        from unittest.mock import patch
        from native import transaction
        real_replace = transaction.os.replace
        for code in (5, 32, 33):
            with self.subTest(winerror=code):
                self.path.write_bytes(b'original')
                attempts = []
                def replace_once(source, target):
                    attempts.append((source, target))
                    if len(attempts) == 1:
                        raise self.denied(code)
                    return real_replace(source, target)
                with patch.object(transaction.os, 'replace', side_effect=replace_once), patch('time.sleep'):
                    transaction.atomic_write(self.path, b'updated')
                self.assertEqual(self.path.read_bytes(), b'updated')
                self.assertEqual(len(attempts), 2)
                self.assertEqual(attempts[0], attempts[1])
                self.assertEqual(list(self.scope.glob('.workflow-*.tmp')), [])

    def test_persistent_windows_replace_refusal_is_bounded_and_preserves_original(self):
        from unittest.mock import patch
        from native import transaction
        error = self.denied(5)
        with patch.object(transaction.os, 'replace', side_effect=error) as operation, patch('time.sleep'):
            with self.assertRaises(PermissionError) as caught:
                transaction.atomic_write(self.path, b'never installed')
        self.assertIs(caught.exception, error)
        self.assertEqual(operation.call_count, 4)
        self.assertEqual(self.path.read_bytes(), b'original\r\n')
        self.assertEqual(list(self.scope.glob('.workflow-*.tmp')), [])

    def test_other_replace_errors_are_not_retried(self):
        from unittest.mock import patch
        from native import transaction
        error = self.denied(87)
        with patch.object(transaction.os, 'replace', side_effect=error) as operation, patch('time.sleep'):
            with self.assertRaises(PermissionError) as caught:
                transaction.atomic_write(self.path, b'never installed')
        self.assertIs(caught.exception, error)
        self.assertEqual(operation.call_count, 1)
        self.assertEqual(self.path.read_bytes(), b'original\r\n')


if __name__ == '__main__':
    unittest.main()
