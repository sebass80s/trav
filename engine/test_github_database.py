"""Use real SQLite imports and a local stand-in for the GitHub CLI."""
import json
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import github_database as storage
import test_historical_pipeline as fixtures


class Tests(unittest.TestCase):
    def setUp(self):
        case = fixtures.Tests()
        case.setUp()
        self.addCleanup(case.doCleanups)
        self.assertEqual(case.execute()["state"], "complete")
        self.db = case.db
        self.out = case.root / "restore.sqlite"
        self.info = dict(id=storage.REPO_ID, full_name=storage.REPO, visibility="private", private=True)
        self.assets = {}
        mock = patch.object(storage, "gh", side_effect=self.cli)
        self.calls = mock.start()
        self.addCleanup(mock.stop)

    def cli(self, *args):
        if args[0] == "api":
            self.assertEqual(args[1:], ("--hostname", "github.com", "repos/sebass80s/trav"))
            return json.dumps(self.info)
        self.assertEqual(args[args.index("--repo")+1], "github.com/sebass80s/trav")
        tag = args[2]
        if args[:2] == ("release", "create"):
            self.assertEqual(args[args.index("--target")+1], "codex/historical-data-pipeline")
            self.assertIn("--latest=false", args)
            self.assertNotIn(tag, self.assets)
            self.assets[tag] = Path(args[3]).read_bytes()
        else:
            self.assertEqual(args[:2], ("release", "download"))
            self.assertEqual(args[args.index("--pattern")+1], storage.ASSET)
            Path(args[args.index("--output")+1]).write_bytes(self.assets[tag])

    def test_roundtrip(self):
        tag = storage.save(self.db)
        storage.restore(tag, self.out)
        self.assertEqual(self.out.stat().st_mode & 0o777, 0o600)
        self.assertEqual(tag, storage.TAG + storage.sha256(self.out))
        with closing(sqlite3.connect(self.db)) as original, closing(sqlite3.connect(self.out)) as restored:
            self.assertEqual(list(original.iterdump()), list(restored.iterdump()))
        with self.assertRaises(FileExistsError):
            storage.restore(tag, self.out)

    def test_nonprivate_and_unknown_repositories(self):
        good = self.info
        for changes in (dict(visibility="public"), dict(visibility="internal"),
                        dict(private=False), dict(id=1), dict(full_name="another/trav")):
            self.info = dict(good, **changes)
            with self.assertRaises(PermissionError):
                storage.save(self.db)
            with self.assertRaises(PermissionError):
                storage.restore(storage.TAG + "a"*64, self.out)
        self.assertTrue(all(c.args[0] == "api" for c in self.calls.call_args_list))

    def test_visibility_changes_during_snapshot(self):
        self.calls.side_effect = [json.dumps(self.info), json.dumps(dict(self.info, private=False))]
        with self.assertRaises(PermissionError):
            storage.save(self.db)
        self.assertEqual(self.calls.call_count, 2)

    def test_invalid_download_never_installed(self):
        tag = storage.save(self.db)
        self.assets[tag] = b"corrupt"
        with self.assertRaisesRegex(ValueError, "checksum"):
            storage.restore(tag, self.out)
        self.assertFalse(self.out.exists())

    def test_incomplete_or_corrupt_import(self):
        original = self.db.read_bytes()
        for sql in ("UPDATE batch SET state='incomplete'", "DELETE FROM races",
                    "UPDATE programs SET payload=x'11'", "CREATE TABLE unrelated(a)"):
            self.db.write_bytes(original)
            with closing(sqlite3.connect(self.db)) as db:
                db.execute(sql)
                db.commit()
            with self.assertRaises(ValueError):
                storage.save(self.db)
        self.assertEqual(self.assets, {})

    def test_snapshot_includes_committed_wal(self):
        with closing(sqlite3.connect(self.db)) as writer:
            writer.execute("PRAGMA journal_mode=WAL")
            writer.execute("UPDATE programs SET imported_at='2025-01-02T10:00:00Z'")
            writer.commit()
            tag = storage.save(self.db)
        storage.restore(tag, self.out)
        with closing(sqlite3.connect(self.out)) as restored:
            self.assertEqual(restored.execute("SELECT imported_at FROM programs").fetchone(),
                             ("2025-01-02T10:00:00Z",))

    def test_no_git_restore(self):
        (self.out.parent / ".git").mkdir()
        with self.assertRaises(ValueError):
            storage.restore(storage.TAG + "a"*64, self.out)
        self.calls.assert_not_called()
