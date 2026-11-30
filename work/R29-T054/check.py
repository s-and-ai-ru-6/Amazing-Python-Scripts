"""
R29-T054 check runner.

Runs invariant/property tests for Number-Guess-Game/numberguess.py
(Number-Guess-Game/test_numberguess_invariants.py), verifies that breaking
the invariant in a temporary copy causes the suite to fail, writes evidence to
work/R29-T054/results.txt, and exits non-zero if any check fails.

Run from repository root:
    python3 work/R29-T054/check.py
"""

import io
import os
import platform
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TEST_DIR = os.path.join(ROOT, "Number-Guess-Game")
SOURCE = os.path.join(TEST_DIR, "numberguess.py")
RESULTS = os.path.join(HERE, "results.txt")


def run_suite(script_path):
    import test_numberguess_invariants as mod

    prev = mod.NumberGuessInvariantTests.SCRIPT_PATH
    mod.NumberGuessInvariantTests.SCRIPT_PATH = script_path
    try:
        suite = unittest.defaultTestLoader.loadTestsFromModule(mod)
        stream = io.StringIO()
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
        return result, stream.getvalue()
    finally:
        mod.NumberGuessInvariantTests.SCRIPT_PATH = prev


def main():
    sys.path.insert(0, TEST_DIR)
    orig_res, orig_log = run_suite(SOURCE)
    orig_ok = orig_res.wasSuccessful() and orig_res.testsRun > 0

    with open(SOURCE, "r", encoding="utf-8") as f:
        src_text = f.read()

    # Deliberately break the guess-count invariant in a temporary copy (line 19).
    broken_text = src_text.replace("guesses += 1", "guesses += 2", 1)
    assert broken_text != src_text, "Failed to inject invariant break"

    with tempfile.TemporaryDirectory() as tmpdir:
        broken_path = os.path.join(tmpdir, "numberguess.py")
        with open(broken_path, "w", encoding="utf-8") as f:
            f.write(broken_text)
        broken_res, broken_log = run_suite(broken_path)

    broken_failed = not broken_res.wasSuccessful()
    ok = orig_ok and broken_failed

    out = [
        "R29-T054 check results",
        "Command: python3 work/R29-T054/check.py",
        "Python: " + platform.python_version(),
        "unittest (standard library); builtins.input, builtins.quit, random.seed controlled",
        "",
        "ORIGINAL numberguess.py",
        "  Tests run: %d, Failures: %d, Errors: %d (120 seeded property trials)" % (
            orig_res.testsRun, len(orig_res.failures), len(orig_res.errors)
        ),
        "",
        "BROKEN-INVARIANT TEMP COPY (line 19: 'guesses += 1' -> 'guesses += 2')",
        "  Tests run: %d, Failures: %d, Errors: %d (expected failure: %s)" % (
            broken_res.testsRun, len(broken_res.failures), len(broken_res.errors), broken_failed
        ),
        "",
        "Status: " + ("PASS" if ok else "FAIL"),
        "",
        "---- original log ----",
        orig_log,
        "---- broken-invariant log ----",
        broken_log,
    ]
    text = "\n".join(out)
    with open(RESULTS, "w", encoding="utf-8") as f:
        f.write(text)
    print("\n".join(out[:14]))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
