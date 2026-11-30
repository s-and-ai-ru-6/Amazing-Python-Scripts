"""
R29-T032 check runner.

Runs the boundary tests for Card in Blackjack/blackjack.py
(Blackjack/test_card.py), saves the results to
work/R29-T032/results.txt, and exits non-zero if any test fails or
no test runs.

Run from the repo root:
    python3 work/R29-T032/check.py
"""

import io
import os
import platform
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TEST_DIR = os.path.join(ROOT, "Blackjack")
RESULTS = os.path.join(HERE, "results.txt")


def main():
    sys.path.insert(0, TEST_DIR)
    suite = unittest.defaultTestLoader.loadTestsFromName("test_card")
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    ok = result.wasSuccessful() and result.testsRun > 0
    text = "\n".join([
        "R29-T032 check results",
        "Command: python3 work/R29-T032/check.py",
        "Python: " + platform.python_version(),
        "unittest (standard library); input() and random mocked",
        "Tests run: %d" % result.testsRun,
        "Failures: %d, Errors: %d" % (len(result.failures),
                                      len(result.errors)),
        "Status: " + ("PASS" if ok else "FAIL"),
        "",
        stream.getvalue(),
    ])
    with open(RESULTS, "w") as f:
        f.write(text)
    print(text)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
