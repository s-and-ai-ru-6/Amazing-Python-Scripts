"""
R29-T033 check runner.

1. Runs the reference-comparison tests for image1
   ("Blending Images/test_image1.py").
2. Writes a table of every input with expected vs actual result.
3. Saves everything to work/R29-T033/results.txt.
Exits non-zero if any test fails, no test runs, or a row mismatches.

Needs OpenCV and numpy (documented dependency). Run from the repo root
with a Python that has them, for example:
    ~/snai/.venv/bin/python work/R29-T033/check.py
"""

import io
import os
import platform
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TEST_DIR = os.path.join(ROOT, "Blending Images")
RESULTS = os.path.join(HERE, "results.txt")


def main():
    try:
        import cv2
        import numpy as np
    except ImportError as e:
        print("Missing package: %s" % e)
        print("Install with: pip install opencv-python numpy")
        return 1

    sys.path.insert(0, TEST_DIR)
    import test_image1 as t

    suite = unittest.defaultTestLoader.loadTestsFromModule(t)
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)

    # expected vs actual table (outside the unit tests)
    mod = t.load_module()
    rows, table_ok = [], True
    with tempfile.TemporaryDirectory() as tmp:
        for h, w, colour in t.CASES:
            path = os.path.join(tmp, "in.png")
            cv2.imwrite(path, np.full((h, w, 3), colour, np.uint8))
            with mock.patch.object(mod, "askopenfilename",
                                   return_value=path):
                mod.image1()
            img = mod.img1
            colours = np.unique(img.reshape(-1, 3), axis=0).tolist()
            same = np.array_equal(img, t.oracle(h, w, colour))
            table_ok = table_ok and same
            rows.append("%5dx%-5d %-16s expected 500x500x3 all %-16s "
                        "actual %s %s -> %s"
                        % (h, w, str(colour), str(colour),
                           "x".join(map(str, img.shape)), colours,
                           "OK" if same else "MISMATCH"))

    ok = result.wasSuccessful() and result.testsRun > 0 and table_ok
    text = "\n".join([
        "R29-T033 check results",
        "Command: ~/snai/.venv/bin/python work/R29-T033/check.py",
        "Python: " + platform.python_version(),
        "OpenCV: %s, numpy: %s" % (cv2.__version__, np.__version__),
        "unittest (standard library); tkinter and file picker faked",
        "Tests run: %d" % result.testsRun,
        "Failures: %d, Errors: %d" % (len(result.failures),
                                      len(result.errors)),
        "Reference table: %d inputs, %s" % (
            len(rows), "all OK" if table_ok else "MISMATCH"),
        "Status: " + ("PASS" if ok else "FAIL"),
        "",
        "Input (h x w, BGR colour) | expected | actual",
    ] + rows + ["", stream.getvalue()])
    with open(RESULTS, "w") as f:
        f.write(text)
    print(text)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
