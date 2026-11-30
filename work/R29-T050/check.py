"""
R29-T050 check runner.

Runs regression tests for showCal in Calendar GUI/Calendar_gui.py
(Calendar GUI/test_calendar_gui.py) against both the original file and a
temporary one-line mutant (line 22: `find_year` -> `find_year + 1`), saves
evidence to work/R29-T050/results.txt, and exits non-zero if original fails
or mutant passes.

Run from repository root:
    python3 work/R29-T050/check.py
"""

import io
import os
import platform
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TEST_DIR = os.path.join(ROOT, "Calendar GUI")
SOURCE = os.path.join(TEST_DIR, "Calendar_gui.py")
RESULTS = os.path.join(HERE, "results.txt")


def run_suite(script_path):
    import test_calendar_gui as mod

    prev = mod.ShowCalTests.SCRIPT_PATH
    mod.ShowCalTests.SCRIPT_PATH = script_path
    try:
        suite = unittest.defaultTestLoader.loadTestsFromModule(mod)
        stream = io.StringIO()
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
        return result, stream.getvalue()
    finally:
        mod.ShowCalTests.SCRIPT_PATH = prev


def main():
    sys.path.insert(0, TEST_DIR)
    orig_res, orig_log = run_suite(SOURCE)
    orig_ok = orig_res.wasSuccessful() and orig_res.testsRun > 0

    with open(SOURCE, "r", encoding="utf-8") as f:
        src_text = f.read()

    old_line = "cal_data = calendar.calendar(find_year)"
    mut_line = "cal_data = calendar.calendar(find_year + 1)"
    assert old_line in src_text, "Protected line 22 not found"
    mut_text = src_text.replace(old_line, mut_line, 1)

    with tempfile.TemporaryDirectory() as tmpdir:
        mut_path = os.path.join(tmpdir, "Calendar_gui.py")
        with open(mut_path, "w", encoding="utf-8") as f:
            f.write(mut_text)
        mut_res, mut_log = run_suite(mut_path)

    failed_names = [test.id().split(".")[-1] for test, _ in mut_res.failures]
    named_caught = (
        "test_ordinary_leap_year_2024_renders_exact_calendar" in failed_names
        and "test_smallest_valid_year_1_renders_exact_calendar" in failed_names
    )
    ok = orig_ok and (not mut_res.wasSuccessful()) and named_caught

    out = [
        "R29-T050 check results",
        "Command: python3 work/R29-T050/check.py",
        "Python: " + platform.python_version(),
        "unittest (standard library); tkinter replaced by fake recording widgets",
        "",
        "ORIGINAL Calendar_gui.py",
        "  Tests run: %d, Failures: %d, Errors: %d" % (
            orig_res.testsRun, len(orig_res.failures), len(orig_res.errors)
        ),
        "",
        "MUTANT (line 22): %r -> %r" % (old_line, mut_line),
        "  Tests run: %d, Failures: %d, Errors: %d" % (
            mut_res.testsRun, len(mut_res.failures), len(mut_res.errors)
        ),
        "  Failed tests: " + ", ".join(failed_names),
        "  Protected named regressions caught mutant: %s" % named_caught,
        "",
        "Status: " + ("PASS" if ok else "FAIL"),
        "",
        "---- original log ----",
        orig_log,
        "---- mutant log ----",
        mut_log,
    ]
    text = "\n".join(out)
    with open(RESULTS, "w", encoding="utf-8") as f:
        f.write(text)
    print("\n".join(out[:15]))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
