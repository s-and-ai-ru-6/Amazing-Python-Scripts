"""
Focused tests for home() in Image_editing_script.py (failure path coverage).

What home() is (source lines):
  - line 26: `def home():` takes NO parameters.
  - lines 28-46: ten print() calls, nothing else.
  - there is no `return`, so the result is always None.
  - it reads/changes no global state (no im, width, height, pixels).

So home() has no own error branch. Its contract is "total":
  - the valid empty result is None (no return after line 46);
  - the only failures come from outside home():
      * calling it with an argument -> TypeError (signature, line 26);
      * stdout cannot be written -> print() at line 28 raises,
        and home() lets the error go up (no try/except in lines 26-46).

The script runs input(), Image.open() and main() at import time
(lines 589-605), so the loader below mocks those. Pillow is replaced
by a small stub because home() does not use it.

Expected outputs below were written by hand from lines 28-46,
before running the tests.
"""

import builtins
import importlib.util
import io
import os
import sys
import types
import unittest
from contextlib import redirect_stdout
from unittest import mock

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                      "Image_editing_script.py")

# Hand-written expected stdout of one home() call (lines 28-46).
EXPECTED_MENU = (
    " --> 1. Flip the image.\n"
    " --> 2. Rotate the image by 90 degrees.\n"
    " --> 3. Rotate the image by 180 degrees\n"
    " --> 4. Blur the image\n"
    " --> 5. Embossed image\n"
    " --> 6. Apply more filters\n"
    " --> 7. Contrast adjustments\n"
    " --> 8. Increase sharpness\n"
    " --> 9. quit\n"
    " \n"
)
EXPECTED_LINE_COUNT = 10


class _FakeImage:
    """Tiny 1x1 RGB image stand-in (only what lines 595-601 need)."""

    size = (1, 1)

    def convert(self, mode):
        return self

    def load(self):
        return {(0, 0): (0, 0, 0)}


def _fake_pil():
    pil = types.ModuleType("PIL")
    pil.Image = types.SimpleNamespace(open=lambda path: _FakeImage())
    pil.ImageFilter = types.SimpleNamespace()
    pil.ImageEnhance = types.SimpleNamespace()
    return pil


def load_script():
    """Import the script with all external I/O mocked.

    input() answers: image path, then "9" (quit) so main() ends with
    sys.exit() at line 557. We catch that SystemExit and keep the
    module, which already has home() defined.
    """
    spec = importlib.util.spec_from_file_location("image_editing_script",
                                                  SCRIPT)
    module = importlib.util.module_from_spec(spec)
    answers = iter(["fake_image.png", "9"])
    with mock.patch.dict(sys.modules, {"PIL": _fake_pil()}), \
            mock.patch.object(builtins, "input",
                              lambda prompt="": next(answers)), \
            redirect_stdout(io.StringIO()):
        try:
            spec.loader.exec_module(module)
        except SystemExit:
            pass
    return module


class HomeTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.mod = load_script()

    def _run_home(self, *args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            result = self.mod.home(*args)
        return result, buf.getvalue()

    def _state(self):
        return (self.mod.im, self.mod.width, self.mod.height,
                self.mod.pixels)

    # Smallest valid input: no arguments (line 26).
    def test_smallest_input_returns_none_and_prints_menu(self):
        result, out = self._run_home()
        self.assertIsNone(result)                 # no return after line 46
        self.assertEqual(out, EXPECTED_MENU)      # lines 28-46
        self.assertEqual(len(out.splitlines()), EXPECTED_LINE_COUNT)

    # Ordinary input: the way main() uses it (line 520), called again
    # in the loop. Each call gives the same output, nothing builds up.
    def test_ordinary_repeated_call_is_same(self):
        before = self._state()
        _, out1 = self._run_home()
        _, out2 = self._run_home()
        self.assertEqual(out1 + out2, EXPECTED_MENU * 2)
        self.assertEqual(self._state(), before)

    # Failure 1: wrong arguments. Line 26 has no parameters.
    def test_extra_argument_raises_typeerror_then_works(self):
        before = self._state()
        buf = io.StringIO()
        with redirect_stdout(buf):
            with self.assertRaises(TypeError):
                self.mod.home("extra")
        self.assertEqual(buf.getvalue(), "")      # nothing printed
        self.assertEqual(self._state(), before)   # caller state OK
        result, out = self._run_home()            # normal call after
        self.assertIsNone(result)
        self.assertEqual(out, EXPECTED_MENU)

    # Failure 2: output stream is closed. The first print (line 28)
    # raises ValueError and home() does not catch it (lines 26-46).
    def test_closed_stdout_error_propagates_then_works(self):
        before = self._state()
        closed = io.StringIO()
        closed.close()
        real_stdout = sys.stdout
        with redirect_stdout(closed):
            with self.assertRaises(ValueError) as ctx:
                self.mod.home()
        self.assertIn("closed file", str(ctx.exception))
        self.assertIs(sys.stdout, real_stdout)    # stdout restored
        self.assertEqual(self._state(), before)
        result, out = self._run_home()            # normal call after
        self.assertIsNone(result)
        self.assertEqual(out, EXPECTED_MENU)


if __name__ == "__main__":
    unittest.main()
