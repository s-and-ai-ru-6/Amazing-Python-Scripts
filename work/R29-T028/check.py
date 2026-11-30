"""
R29-T028 check runner.

Runs the focused tests for home() in
"Image editor python script/Image_editing_script.py",
saves the results to work/R29-T028/results.txt,
and exits non-zero if any test fails or no test runs.

Run from the repo root:
    python3 work/R29-T028/check.py
"""

import os
import platform
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TEST_DIR = os.path.join(ROOT, "Image editor python script")
RESULTS = os.path.join(HERE, "results.txt")


def main():
    sys.path.insert(0, TEST_DIR)
    suite = unittest.defaultTestLoader.loadTestsFromName("test_home")
    stream_path = RESULTS + ".tmp"
    with open(stream_path, "w") as stream:
        result = unittest.TextTestRunner(stream=stream,
                                         verbosity=2).run(suite)
    with open(stream_path) as f:
        log = f.read()
    os.remove(stream_path)

    ok = result.wasSuccessful() and result.testsRun > 0
    lines = [
        "R29-T028 check results",
        "Command: python3 work/R29-T028/check.py",
        "Python: " + platform.python_version(),
        "unittest (standard library); Pillow stubbed, not needed",
        "Tests run: %d" % result.testsRun,
        "Failures: %d, Errors: %d" % (len(result.failures),
                                      len(result.errors)),
        "Status: " + ("PASS" if ok else "FAIL"),
        "",
        log,
    ]
    text = "\n".join(lines)
    with open(RESULTS, "w") as f:
        f.write(text)
    print(text)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
