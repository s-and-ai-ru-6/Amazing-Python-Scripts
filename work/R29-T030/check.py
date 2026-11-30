"""
R29-T030 check runner: regression tests + mutation check.

1. Runs Automated Script/test_script.py on the real Script.py.
   All tests must pass.
2. Makes a temporary copy of Script.py with ONE mutation on line 8:
       if not os.path.exists(source_dir):   ->   if os.path.exists(source_dir):
   and runs the same tests on it. The named test
   test_ordinary_file_is_copied must FAIL with an AssertionError.
   (The real Script.py is never changed.)
3. Saves everything to work/R29-T030/results.txt.
Exits non-zero if step 1 fails or the mutant is not caught.

Run from the repo root:
    python3 work/R29-T030/check.py
"""

import io
import os
import platform
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TEST_DIR = os.path.join(ROOT, "Automated Script")
REAL = os.path.join(TEST_DIR, "Script.py")
RESULTS = os.path.join(HERE, "results.txt")

ORIGINAL_LINE = "        if not os.path.exists(source_dir):"
MUTANT_LINE = "        if os.path.exists(source_dir):"
NAMED_TEST = "test_ordinary_file_is_copied"


def run_suite(ts, script_path):
    ts.SCRIPT = script_path
    suite = unittest.defaultTestLoader.loadTestsFromModule(ts)
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    return result, stream.getvalue()


def main():
    sys.path.insert(0, TEST_DIR)
    import test_script as ts

    # 1. original
    orig, orig_log = run_suite(ts, REAL)

    # 2. mutant in a temporary copy
    with open(REAL) as f:
        source = f.read()
    lines = source.splitlines()
    mutation_ok = lines[7] == ORIGINAL_LINE        # line 8 (index 7)
    tmp = tempfile.mkdtemp()
    try:
        mutant_path = os.path.join(tmp, "Script.py")
        lines[7] = MUTANT_LINE
        with open(mutant_path, "w") as f:
            f.write("\n".join(lines) + "\n")
        mut, mut_log = run_suite(ts, mutant_path)
    finally:
        shutil.rmtree(tmp)
        ts.SCRIPT = REAL

    failed_names = [t.id().split(".")[-1] for t, _ in mut.failures]
    named_fail_msg = [m for t, m in mut.failures
                      if t.id().endswith(NAMED_TEST)]
    mutant_caught = (NAMED_TEST in failed_names
                     and "AssertionError" in named_fail_msg[0])

    ok = (orig.wasSuccessful() and orig.testsRun > 0
          and mutation_ok and mutant_caught)
    out = [
        "R29-T030 check results",
        "Command: python3 work/R29-T030/check.py",
        "Python: " + platform.python_version(),
        "unittest (standard library), temp folders for file I/O",
        "",
        "ORIGINAL Script.py",
        "  Tests run: %d, Failures: %d, Errors: %d" % (
            orig.testsRun, len(orig.failures), len(orig.errors)),
        "",
        "MUTANT (line 8): %r -> %r" % (ORIGINAL_LINE.strip(),
                                        MUTANT_LINE.strip()),
        "  Line 8 found as expected: %s" % mutation_ok,
        "  Tests run: %d, Failures: %d, Errors: %d" % (
            mut.testsRun, len(mut.failures), len(mut.errors)),
        "  Failed tests: %s" % ", ".join(failed_names),
        "  Named test %s failed with AssertionError: %s" % (
            NAMED_TEST, mutant_caught),
        "",
        "Status: " + ("PASS" if ok else "FAIL"),
        "",
        "---- original log ----", orig_log,
        "---- mutant log ----", mut_log,
    ]
    text = "\n".join(out)
    with open(RESULTS, "w") as f:
        f.write(text)
    print("\n".join(out[:17]))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
