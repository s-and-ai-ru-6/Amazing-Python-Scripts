"""
Focused tests for EazyDiner in restaurants.py.

What EazyDiner does (source lines):
  - line 17-18: EazyDiner(location) only stores `location`.
  - line 37-40: URL = base + location with " " -> "-", "," removed,
    lower case.
  - line 42: one network call, requests.get(url)   (external I/O)
  - line 43: HTML parsed by BeautifulSoup          (external library)
  - line 45: restaurant_data = {"restaurants": []} (empty start value)
  - line 47-71: one loop over every `.restaurant` element; for each one
    5 find() calls and 1 append.
  - line 72-73: returns json.dumps(restaurant_data), a str.

Network and BeautifulSoup are replaced by small fakes, so the tests
need no internet and no extra packages. The fake page is a list of
dicts; each dict is one `.restaurant` element.

Expected outputs below were written by hand before running the tests.
"""

import importlib.util
import os
import sys
import types
import unittest
from unittest import mock

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                      "restaurants.py")

# ---- smallest valid input: a page with no restaurants (line 45) ----
EMPTY_PAGE = []
EXPECTED_EMPTY = '{"restaurants": []}'

# ---- ordinary input: one restaurant ----
ONE_PAGE = [{
    "res_name": "  Cafe Lota  ",            # stripped at line 49
    "res_loc": "Pragati Maidan, Delhi",
    "critic": "4.5",
    "res_cuisine": "North Indian,Cafe",     # "," -> ", " at line 53-54
    "cost_for_two": "₹1,200 ",         # non-ASCII dropped, line 59
}]
EXPECTED_ONE = (
    '{"restaurants": [{"restaurant": "Cafe Lota", '
    '"location": "Pragati Maidan, Delhi", "rating": "4.5", '
    '"cuisine": "North Indian, Cafe", "price": "Rs. 1,200 for two"}]}'
)


class Counter:
    """Counts the algorithm operations inside the loop (lines 48-71)."""

    def __init__(self):
        self.find_calls = 0


class _FakeTag:
    def __init__(self, text):
        self._text = text

    def getText(self):
        return self._text


class _FakeRestaurant:
    def __init__(self, fields, counter):
        self._fields = fields
        self._counter = counter

    def find(self, tag, class_=None):
        self._counter.find_calls += 1
        return _FakeTag(self._fields[class_])


class _FakeSoup:
    def __init__(self, page, counter):
        self._page = page
        self._counter = counter

    def select(self, selector):
        assert selector == ".restaurant"
        return [_FakeRestaurant(f, self._counter) for f in self._page]


def load_module(page, counter=None):
    """Load restaurants.py with fake requests and bs4.

    Returns (module, fake_get, counter). fake_get records the URL.
    """
    counter = counter or Counter()
    fake_get = mock.Mock(return_value=types.SimpleNamespace(text=page))
    fake_requests = types.ModuleType("requests")
    fake_requests.get = fake_get
    fake_bs4 = types.ModuleType("bs4")
    fake_bs4.BeautifulSoup = lambda text, parser: _FakeSoup(text, counter)
    spec = importlib.util.spec_from_file_location("restaurants", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    with mock.patch.dict(sys.modules, {"requests": fake_requests,
                                       "bs4": fake_bs4}):
        spec.loader.exec_module(module)
    return module, fake_get, counter


class EazyDinerTests(unittest.TestCase):

    def test_smallest_input_empty_page(self):
        mod, fake_get, counter = load_module(EMPTY_PAGE)
        result = mod.EazyDiner("Delhi NCR").getRestaurants()
        self.assertEqual(result, EXPECTED_EMPTY)          # line 45, 72
        self.assertEqual(counter.find_calls, 0)           # loop not run
        fake_get.assert_called_once_with(                 # line 37-40
            "https://www.eazydiner.com/restaurants?location=delhi-ncr")

    def test_ordinary_input_one_restaurant(self):
        mod, _, counter = load_module(ONE_PAGE)
        result = mod.EazyDiner("Delhi NCR").getRestaurants()
        self.assertIsInstance(result, str)                # line 72
        self.assertEqual(result, EXPECTED_ONE)
        self.assertEqual(counter.find_calls, 5)           # line 49-62

    def test_location_is_not_changed(self):
        mod, _, _ = load_module(EMPTY_PAGE)
        diner = mod.EazyDiner("Delhi, NCR")
        diner.getRestaurants()
        self.assertEqual(diner.location, "Delhi, NCR")    # line 18 kept

    # Regression for the complexity claim: work grows by exactly
    # 5 find() calls per restaurant (n = number of .restaurant items).
    def test_find_calls_are_5_per_restaurant(self):
        page = ONE_PAGE * 3
        mod, _, counter = load_module(page)
        result = mod.EazyDiner("Delhi NCR").getRestaurants()
        self.assertEqual(counter.find_calls, 15)
        self.assertEqual(result.count('"restaurant": "Cafe Lota"'), 3)


if __name__ == "__main__":
    unittest.main()
