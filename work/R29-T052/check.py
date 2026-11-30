"""
R29-T052 check runner.

Runs boundary tests for MazeSolver in AI-based AI Maze Solver/maze.py
(AI-based AI Maze Solver/test_maze_solver.py), writes evidence to
work/R29-T052/results.txt, and exits non-zero if any test fails or
zero tests run.

Run from repository root:
    python3 work/R29-T052/check.py
"""

import io
import os
import platform
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TEST_DIR = os.path.join(ROOT, "AI-based AI Maze Solver")
RESULTS = os.path.join(HERE, "results.txt")


def main():
    sys.path.insert(0, TEST_DIR)
    suite = unittest.defaultTestLoader.loadTestsFromName("test_maze_solver")
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    ok = result.wasSuccessful() and result.testsRun > 0
    lines = [
        "R29-T052 check results",
        "Command: python3 work/R29-T052/check.py",
        "Python: " + platform.python_version(),
        "unittest (standard library); no external dependencies mocked",
        "Tests run: %d" % result.testsRun,
        "Failures: %d, Errors: %d" % (len(result.failures), len(result.errors)),
        "Status: " + ("PASS" if ok else "FAIL"),
        "",
        stream.getvalue(),
    ]
    text = "\n".join(lines)
    with open(RESULTS, "w") as f:
        f.write(text)
    print(text)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
