"""
Focused regression tests for automated_backup in Script.py.

What automated_backup does (source lines):
  - line 5: automated_backup(source_dir, destination_dir), returns None.
  - line 8-10: if source_dir does NOT exist -> print a message, return.
  - line 13: create destination_dir (exist_ok=True).
  - line 16-21: walk source_dir and copy each file with shutil.copy2.
  - line 23: print "Backup completed successfully!".
  - line 24-25: any other error is caught and printed.
  - The source folder is never changed.

Protected condition: line 8, `if not os.path.exists(source_dir):`.
A one-line mistake that drops `not` makes every real backup stop
early. test_ordinary_file_is_copied catches it (see work/R29-T030).

All files live in a temporary folder made by the test (controlled
external state). Expected outputs were written by hand before running.
"""

import importlib.util
import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                      "Script.py")

DONE = "Backup completed successfully!\n"                    # line 23


def load_module(path=None):
    """Load Script.py (or a copy of it). input() runs only under
    __main__ (line 28), so loading it has no side effects."""
    spec = importlib.util.spec_from_file_location("backup_script",
                                                  path or SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class AutomatedBackupTests(unittest.TestCase):

    def setUp(self):
        self.mod = load_module(SCRIPT)
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def _run(self, src, dst):
        buf = io.StringIO()
        with redirect_stdout(buf):
            result = self.mod.automated_backup(src, dst)
        return result, buf.getvalue()

    # Regression: the file must load at all (it used to fail with
    # IndentationError at line 34).
    def test_module_loads(self):
        self.assertTrue(callable(self.mod.automated_backup))

    # Smallest valid input: an empty source folder (line 8, 13).
    def test_smallest_empty_source(self):
        src = os.path.join(self.tmp, "src")
        dst = os.path.join(self.tmp, "dst")
        os.mkdir(src)
        result, out = self._run(src, dst)
        self.assertIsNone(result)
        self.assertEqual(out, DONE)
        self.assertTrue(os.path.isdir(dst))                 # line 13
        self.assertEqual(os.listdir(dst), [])

    # Ordinary input: one file "a.txt" with text "hello" (line 16-21).
    # This is the named assertion the mutant must fail.
    def test_ordinary_file_is_copied(self):
        src = os.path.join(self.tmp, "src")
        dst = os.path.join(self.tmp, "dst")
        os.mkdir(src)
        with open(os.path.join(src, "a.txt"), "w") as f:
            f.write("hello")
        result, out = self._run(src, dst)
        copied = os.path.join(dst, "a.txt")
        self.assertTrue(os.path.isfile(copied),
                        "a.txt was not copied (line 8 condition?)")
        with open(copied) as f:
            self.assertEqual(f.read(), "hello")
        self.assertEqual(out, DONE)
        self.assertIsNone(result)
        # source folder is not changed
        self.assertEqual(os.listdir(src), ["a.txt"])
        with open(os.path.join(src, "a.txt")) as f:
            self.assertEqual(f.read(), "hello")

    # Missing source: message, return, no destination made (line 8-10).
    def test_missing_source(self):
        src = os.path.join(self.tmp, "nope")
        dst = os.path.join(self.tmp, "dst")
        result, out = self._run(src, dst)
        self.assertIsNone(result)
        self.assertEqual(out, "Source directory '%s' does not exist.\n"
                         % src)
        self.assertFalse(os.path.exists(dst))


if __name__ == "__main__":
    unittest.main()
