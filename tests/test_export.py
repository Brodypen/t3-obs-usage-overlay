"""Run from the repo root with python3 -B -m unittest discover -s tests."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import export


SESSION = {"kind": "session", "usedPercent": 0, "resetsAt": "2030-01-01T00:00:00Z"}
WEEKLY = {"kind": "weekly", "usedPercent": 100, "resetsAt": "2030-01-01T01:00:00+01:00"}


class ExportTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="overlay fixture ")
        self.addCleanup(directory.cleanup)
        self.home = Path(directory.name)
        self.cache = self.home / ".t3" / "caches"
        self.cache.mkdir(parents=True)
        self.provider = self.cache / "codex.json"
        self.target = self.home / "usage.js"

    def write(self, *windows, checked="2029-01-01T00:00:00.123Z"):
        self.provider.write_text(json.dumps({
            "checkedAt": checked,
            "unrelated": "private metadata",
            "usageLimits": {"windows": windows},
        }))

    def test_malformed_windows_are_independent(self):
        self.write(SESSION, None, [], {}, dict(SESSION, resetsAt="invalid"), WEEKLY)
        self.assertEqual(export.read(self.provider), {
            "checked": 1861920000, "session": [0, 1893456000], "weekly": [100, 1893456000],
        })

    def test_invalid_percentages_are_omitted(self):
        for value in (True, False, "17", None, -1, 101, 10**400, float("nan"), float("inf")):
            with self.subTest(value=value):
                self.write(dict(SESSION, usedPercent=value), WEEKLY)
                self.assertNotIn("session", export.read(self.provider))

    def test_no_invented_check_time(self):
        self.write(dict(SESSION, usedPercent=9.36), checked="bad")
        self.assertEqual(export.read(self.provider), {"session": [9.4, 1893456000]})

    def test_missing_or_corrupt_provider(self):
        self.assertEqual(export.read(self.provider), {})
        for raw in (b"{", b"\xff", b"null", b"[]", b'{"usageLimits":{"windows":null}}'):
            self.provider.write_bytes(raw)
            self.assertEqual(export.read(self.provider), {})

    def test_output_order_privacy_and_unchanged_file(self):
        self.write(SESSION)
        export.export(self.cache, self.target)
        self.assertEqual(self.target.read_text(),
                         'window.usage = [{}, {"session": [0, 1893456000], "checked": 1861920000}];\n')
        with patch.object(os, "replace") as replace:
            export.export(self.cache, self.target)
            replace.assert_not_called()

    def test_failed_replace_keeps_original_and_cleans_up(self):
        self.target.write_text("original")
        with patch.object(os, "replace", side_effect=PermissionError), self.assertRaises(PermissionError):
            export.export(self.cache, self.target)
        self.assertEqual(self.target.read_text(), "original")
        self.assertEqual(list(self.home.glob(".usage-*")), [])

    def test_concurrent_cli_runs_with_isolated_home(self):
        self.write(SESSION, WEEKLY)
        script = self.home / "export.py"
        shutil.copyfile(export.__file__, script)
        runs = [subprocess.Popen([sys.executable, str(script)], env=dict(os.environ, HOME=str(self.home)))
                for _ in range(5)]
        self.assertEqual([p.wait(timeout=10) for p in runs], [0] * 5)
        self.assertIn('"weekly": [100, 1893456000]', self.target.read_text())
        self.assertEqual(list(self.home.glob(".usage-*")), [])
