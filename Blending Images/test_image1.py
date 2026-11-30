"""
Reference-comparison tests for image1 in blending_Image.py.

What image1 does (source lines):
  - line 10: image1() takes no arguments and returns None.
  - line 11: photo1 = askopenfilename()      (GUI file picker, faked)
  - line 12-13: global img1 = cv2.imread(photo1)   (reads as BGR,
    3 channels, uint8; OpenCV default)
  - line 14: img1 = cv2.resize(img1, (500, 500))
  - It never changes the file on disk.

Independent reference (oracle): for a ONE-COLOUR image of any size,
the resized image must be 500 x 500 x 3, uint8, and every pixel must
be that same colour. This is true for any sensible resize, so the
oracle does not call image1 or cv2.resize. A one-pixel grey image is
read as 3 equal channels (cv2.imread default).

The tkinter window (line 5-7, 39-53) is replaced by a fake, so no
window opens. Only real OpenCV is used for reading and resizing.

Expected values were written by hand before running.
"""

import importlib.util
import os
import sys
import tempfile
import types
import unittest
from unittest import mock

import cv2
import numpy as np

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                      "blending_Image.py")
OUT_SHAPE = (500, 500, 3)                                # line 14

# 24 small valid inputs: (height, width, BGR colour)
CASES = [
    (1, 1, (10, 20, 30)),        # smallest valid input
    (1, 1, (0, 0, 0)),
    (1, 1, (255, 255, 255)),
    (1, 2, (1, 2, 3)),
    (2, 1, (200, 100, 50)),
    (2, 2, (0, 128, 255)),
    (3, 5, (7, 77, 177)),
    (5, 3, (255, 0, 0)),
    (7, 7, (0, 255, 0)),
    (10, 1, (0, 0, 255)),
    (1, 10, (90, 90, 90)),
    (16, 9, (12, 34, 56)),
    (9, 16, (65, 43, 21)),
    (32, 32, (128, 128, 128)),
    (100, 100, (99, 0, 99)),
    (250, 250, (40, 50, 60)),
    (499, 500, (5, 6, 7)),       # just below 500 high
    (500, 499, (8, 9, 10)),      # just below 500 wide
    (500, 500, (11, 12, 13)),    # already the target size
    (501, 500, (14, 15, 16)),    # just above 500 high
    (500, 501, (17, 18, 19)),    # just above 500 wide
    (480, 640, (220, 180, 140)),  # ordinary photo size
    (720, 1280, (30, 60, 90)),
    (1000, 3, (250, 1, 125)),
]


class _Fake:
    """Accepts any call and any attribute; stands in for tkinter."""

    def __init__(self, *a, **k):
        pass

    def __call__(self, *a, **k):
        return _Fake()

    def __getattr__(self, name):
        return _Fake()


def load_module():
    tk = types.ModuleType("tkinter")
    for name in ("Tk", "Label", "Text", "Button"):
        setattr(tk, name, _Fake)
    fd = types.ModuleType("tkinter.filedialog")
    fd.askopenfilename = lambda: ""
    fd.__all__ = ["askopenfilename"]
    tk.filedialog = fd
    spec = importlib.util.spec_from_file_location("blending_image", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    with mock.patch.dict(sys.modules, {"tkinter": tk,
                                       "tkinter.filedialog": fd}), \
            mock.patch.object(cv2, "destroyAllWindows"):
        spec.loader.exec_module(module)
    return module


def oracle(h, w, colour):
    """Expected 500x500 result for a one-colour h x w image.
    Built with numpy only, not with image1 or cv2.resize."""
    return np.full(OUT_SHAPE, colour, dtype=np.uint8)


class Image1Tests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.mod = load_module()

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def _write(self, img, name="in.png"):
        path = os.path.join(self.tmp, name)
        self.assertTrue(cv2.imwrite(path, img))      # PNG: lossless
        return path

    def _run_image1(self, path):
        with mock.patch.object(self.mod, "askopenfilename",
                               return_value=path):
            return self.mod.image1()

    # Smallest valid input: 1x1 pixel, BGR (10, 20, 30).
    def test_smallest_one_pixel(self):
        path = self._write(np.full((1, 1, 3), (10, 20, 30), np.uint8))
        self.assertIsNone(self._run_image1(path))     # line 10
        img = self.mod.img1                           # line 12-14
        self.assertEqual(img.shape, (500, 500, 3))
        self.assertEqual(img.dtype, np.uint8)
        self.assertEqual(img[0, 0].tolist(), [10, 20, 30])
        self.assertEqual(img[499, 499].tolist(), [10, 20, 30])
        self.assertTrue(np.array_equal(img, oracle(1, 1, (10, 20, 30))))

    # Ordinary input: a 480x640 photo-sized image, two colours
    # (left half blue-ish, right half red-ish). Expected by hand:
    # far left column stays left colour, far right column stays right.
    def test_ordinary_two_halves(self):
        src = np.zeros((480, 640, 3), np.uint8)
        src[:, :320] = (200, 0, 0)
        src[:, 320:] = (0, 0, 200)
        path = self._write(src)
        self._run_image1(path)
        img = self.mod.img1
        self.assertEqual(img.shape, (500, 500, 3))
        self.assertEqual(img[250, 0].tolist(), [200, 0, 0])
        self.assertEqual(img[250, 499].tolist(), [0, 0, 200])

    # Reference comparison over 24 small valid inputs.
    def test_matches_reference_for_24_inputs(self):
        self.assertGreaterEqual(len(CASES), 20)
        for h, w, colour in CASES:
            with self.subTest(h=h, w=w, colour=colour):
                path = self._write(np.full((h, w, 3), colour, np.uint8))
                self._run_image1(path)
                self.assertTrue(np.array_equal(self.mod.img1,
                                               oracle(h, w, colour)))

    # Grey 1x1 image is read as 3 equal channels (cv2.imread default).
    def test_grey_image_becomes_3_channels(self):
        path = self._write(np.full((1, 1), 77, np.uint8))
        self._run_image1(path)
        self.assertTrue(np.array_equal(self.mod.img1,
                                       oracle(1, 1, (77, 77, 77))))

    # The input file is not changed (no input mutation).
    def test_file_on_disk_is_not_changed(self):
        path = self._write(np.full((3, 5, 3), (1, 2, 3), np.uint8))
        with open(path, "rb") as f:
            before = f.read()
        self._run_image1(path)
        with open(path, "rb") as f:
            self.assertEqual(f.read(), before)

    # Observed (documented, not fixed): if the picker is cancelled it
    # returns "" -> imread gives None (line 13) -> resize fails (line 14)
    # and img1 is left as None. A later valid call works again.
    def test_cancelled_picker_current_behaviour(self):
        with self.assertRaises(cv2.error):
            self._run_image1("")
        self.assertIsNone(self.mod.img1)
        path = self._write(np.full((1, 1, 3), (10, 20, 30), np.uint8))
        self._run_image1(path)
        self.assertEqual(self.mod.img1.shape, (500, 500, 3))


if __name__ == "__main__":
    unittest.main()
