"""
Mutation-resistant regression tests for showCal in Calendar GUI/Calendar_gui.py.

Source contract and preconditions (line numbers in Calendar_gui.py):
  - line 2: imports tkinter symbols (`Tk`, `Label`, `Entry`, `Button`, `LEFT`).
  - line 6: `showCal()` takes no arguments and returns None.
  - line 8-12: creates `box = Tk()`, sets title `"Calendar For The Year"` and
    geometry `"550x600"`.
  - line 14: reads module-global `year_field.get()` and parses `int(...)`
    (raises ValueError if not an integer string).
  - line 22: computes `cal_data = calendar.calendar(find_year)`.
  - line 23-25: builds `Label(box, text=cal_data, font="consolas 10 bold", justify=LEFT)`
    and grids it at `row=2, column=1, padx=20`.
  - line 27: enters `box.mainloop()`.

Protected condition:
  - line 22 (`cal_data = calendar.calendar(find_year)`): an off-by-one mutant
    (`find_year + 1`) shifts the year header, weekdays, and February leap day.
    `test_smallest_valid_year_1_renders_exact_calendar` and
    `test_ordinary_leap_year_2024_renders_exact_calendar` assert literal
    independently calculated calendar output.

Expected values were written literally before running.
"""

import importlib.util
import os
import sys
import types
import unittest
from unittest import mock

SCRIPT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "Calendar_gui.py"
)

EXPECTED_CAL_1 = (
    "                                   1\n\n"
    "      January                   February                   March\n"
    "Mo Tu We Th Fr Sa Su      Mo Tu We Th Fr Sa Su      Mo Tu We Th Fr Sa Su\n"
    " 1  2  3  4  5  6  7                1  2  3  4                1  2  3  4\n"
    " 8  9 10 11 12 13 14       5  6  7  8  9 10 11       5  6  7  8  9 10 11\n"
    "15 16 17 18 19 20 21      12 13 14 15 16 17 18      12 13 14 15 16 17 18\n"
    "22 23 24 25 26 27 28      19 20 21 22 23 24 25      19 20 21 22 23 24 25\n"
    "29 30 31                  26 27 28                  26 27 28 29 30 31\n\n"
    "       April                      May                       June\n"
    "Mo Tu We Th Fr Sa Su      Mo Tu We Th Fr Sa Su      Mo Tu We Th Fr Sa Su\n"
    "                   1          1  2  3  4  5  6                   1  2  3\n"
    " 2  3  4  5  6  7  8       7  8  9 10 11 12 13       4  5  6  7  8  9 10\n"
    " 9 10 11 12 13 14 15      14 15 16 17 18 19 20      11 12 13 14 15 16 17\n"
    "16 17 18 19 20 21 22      21 22 23 24 25 26 27      18 19 20 21 22 23 24\n"
    "23 24 25 26 27 28 29      28 29 30 31               25 26 27 28 29 30\n"
    "30\n\n"
    "        July                     August                  September\n"
    "Mo Tu We Th Fr Sa Su      Mo Tu We Th Fr Sa Su      Mo Tu We Th Fr Sa Su\n"
    "                   1             1  2  3  4  5                      1  2\n"
    " 2  3  4  5  6  7  8       6  7  8  9 10 11 12       3  4  5  6  7  8  9\n"
    " 9 10 11 12 13 14 15      13 14 15 16 17 18 19      10 11 12 13 14 15 16\n"
    "16 17 18 19 20 21 22      20 21 22 23 24 25 26      17 18 19 20 21 22 23\n"
    "23 24 25 26 27 28 29      27 28 29 30 31            24 25 26 27 28 29 30\n"
    "30 31\n\n"
    "      October                   November                  December\n"
    "Mo Tu We Th Fr Sa Su      Mo Tu We Th Fr Sa Su      Mo Tu We Th Fr Sa Su\n"
    " 1  2  3  4  5  6  7                1  2  3  4                      1  2\n"
    " 8  9 10 11 12 13 14       5  6  7  8  9 10 11       3  4  5  6  7  8  9\n"
    "15 16 17 18 19 20 21      12 13 14 15 16 17 18      10 11 12 13 14 15 16\n"
    "22 23 24 25 26 27 28      19 20 21 22 23 24 25      17 18 19 20 21 22 23\n"
    "29 30 31                  26 27 28 29 30            24 25 26 27 28 29 30\n"
    "                                                    31\n"
)

EXPECTED_CAL_2024 = (
    "                                  2024\n\n"
    "      January                   February                   March\n"
    "Mo Tu We Th Fr Sa Su      Mo Tu We Th Fr Sa Su      Mo Tu We Th Fr Sa Su\n"
    " 1  2  3  4  5  6  7                1  2  3  4                   1  2  3\n"
    " 8  9 10 11 12 13 14       5  6  7  8  9 10 11       4  5  6  7  8  9 10\n"
    "15 16 17 18 19 20 21      12 13 14 15 16 17 18      11 12 13 14 15 16 17\n"
    "22 23 24 25 26 27 28      19 20 21 22 23 24 25      18 19 20 21 22 23 24\n"
    "29 30 31                  26 27 28 29               25 26 27 28 29 30 31\n\n"
    "       April                      May                       June\n"
    "Mo Tu We Th Fr Sa Su      Mo Tu We Th Fr Sa Su      Mo Tu We Th Fr Sa Su\n"
    " 1  2  3  4  5  6  7             1  2  3  4  5                      1  2\n"
    " 8  9 10 11 12 13 14       6  7  8  9 10 11 12       3  4  5  6  7  8  9\n"
    "15 16 17 18 19 20 21      13 14 15 16 17 18 19      10 11 12 13 14 15 16\n"
    "22 23 24 25 26 27 28      20 21 22 23 24 25 26      17 18 19 20 21 22 23\n"
    "29 30                     27 28 29 30 31            24 25 26 27 28 29 30\n\n"
    "        July                     August                  September\n"
    "Mo Tu We Th Fr Sa Su      Mo Tu We Th Fr Sa Su      Mo Tu We Th Fr Sa Su\n"
    " 1  2  3  4  5  6  7                1  2  3  4                         1\n"
    " 8  9 10 11 12 13 14       5  6  7  8  9 10 11       2  3  4  5  6  7  8\n"
    "15 16 17 18 19 20 21      12 13 14 15 16 17 18       9 10 11 12 13 14 15\n"
    "22 23 24 25 26 27 28      19 20 21 22 23 24 25      16 17 18 19 20 21 22\n"
    "29 30 31                  26 27 28 29 30 31         23 24 25 26 27 28 29\n"
    "                                                    30\n\n"
    "      October                   November                  December\n"
    "Mo Tu We Th Fr Sa Su      Mo Tu We Th Fr Sa Su      Mo Tu We Th Fr Sa Su\n"
    "    1  2  3  4  5  6                   1  2  3                         1\n"
    " 7  8  9 10 11 12 13       4  5  6  7  8  9 10       2  3  4  5  6  7  8\n"
    "14 15 16 17 18 19 20      11 12 13 14 15 16 17       9 10 11 12 13 14 15\n"
    "21 22 23 24 25 26 27      18 19 20 21 22 23 24      16 17 18 19 20 21 22\n"
    "28 29 30 31               25 26 27 28 29 30         23 24 25 26 27 28 29\n"
    "                                                    30 31\n"
)


class _FakeWidget:
    def __init__(self, log, kind, *args, **kwargs):
        self._log = log
        self._kind = kind
        self.args = args
        self.kwargs = kwargs
        self.calls = []
        norm_args = tuple(
            a._kind if isinstance(a, _FakeWidget) else a for a in args
        )
        log.append((kind, norm_args, kwargs))

    def title(self, value):
        self.calls.append(("title", value))

    def geometry(self, value):
        self.calls.append(("geometry", value))

    def config(self, **kwargs):
        self.calls.append(("config", kwargs))

    def grid(self, **kwargs):
        self.calls.append(("grid", kwargs))

    def mainloop(self):
        self.calls.append(("mainloop",))


def load_module(script_path=None):
    """Import Calendar_gui.py with tkinter replaced by recording fakes."""
    log = []
    widgets = []

    def make_factory(kind):
        def _factory(*args, **kwargs):
            w = _FakeWidget(log, kind, *args, **kwargs)
            widgets.append(w)
            return w
        return _factory

    fake_tk = types.ModuleType("tkinter")
    fake_tk.Tk = make_factory("Tk")
    fake_tk.Label = make_factory("Label")
    fake_tk.Entry = make_factory("Entry")
    fake_tk.Button = make_factory("Button")
    fake_tk.LEFT = "left"
    fake_tk.__all__ = ["Tk", "Label", "Entry", "Button", "LEFT"]

    spec = importlib.util.spec_from_file_location(
        "calendar_gui_under_test", script_path or SCRIPT
    )
    module = importlib.util.module_from_spec(spec)
    with mock.patch.dict(sys.modules, {"tkinter": fake_tk}):
        spec.loader.exec_module(module)
    return module, log, widgets


class ShowCalTests(unittest.TestCase):
    SCRIPT_PATH = SCRIPT

    def _run_showcal(self, raw_year):
        mod, log, widgets = load_module(self.SCRIPT_PATH)
        year_box = mock.Mock()
        year_box.get.return_value = raw_year
        mod.year_field = year_box
        ret = mod.showCal()
        return ret, year_box, log, widgets

    def test_smallest_valid_year_1_renders_exact_calendar(self):
        # Precondition: line 14 parses int("1") == 1; line 22 formats year 1
        ret, year_box, log, widgets = self._run_showcal("1")
        self.assertIsNone(ret)
        year_box.get.assert_called_once_with()
        self.assertEqual(year_box.get.return_value, "1")
        labels = [entry for entry in log if entry[0] == "Label"]
        self.assertEqual(len(labels), 2)
        self.assertEqual(labels[0][2]["text"], "CALENDAR")
        self.assertEqual(labels[1][2]["text"], EXPECTED_CAL_1)
        self.assertEqual(labels[1][2]["justify"], "left")
        box = [w for w in widgets if w._kind == "Tk"][0]
        self.assertIn(("title", "Calendar For The Year"), box.calls)
        self.assertIn(("geometry", "550x600"), box.calls)
        self.assertIn(("config", {"background": "white"}), box.calls)
        self.assertIn(("mainloop",), box.calls)

    def test_ordinary_leap_year_2024_renders_exact_calendar(self):
        # Precondition: line 14 parses int("2024"); line 22 formats leap year 2024
        ret, _, log, _ = self._run_showcal("2024")
        self.assertIsNone(ret)
        labels = [entry for entry in log if entry[0] == "Label"]
        self.assertEqual(labels[1][2]["text"], EXPECTED_CAL_2024)

    def test_repeated_equivalent_calls_under_controlled_state(self):
        _, _, log1, _ = self._run_showcal("2024")
        _, _, log2, _ = self._run_showcal("2024")
        self.assertEqual(log1, log2)

    def test_invalid_non_integer_year_raises_value_error(self):
        # Precondition: line 14 executes int(year_field.get())
        with self.assertRaises(ValueError):
            self._run_showcal("abc")


if __name__ == "__main__":
    unittest.main(verbosity=2)
