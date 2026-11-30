"""
R29-T029 check runner: tests + complexity experiment for EazyDiner.

1. Runs the focused tests in EazyDiner-Scraper/test_restaurants.py.
2. Measures getRestaurants() on n = 100, 1000, 10000 restaurants
   (n = number of `.restaurant` elements, line 47-48), 5 repeats each,
   fixed seed, fresh input every repeat.
   - Network (line 42) and HTML parsing (line 43) are faked, so only
     the loop (lines 48-71) and json.dumps (line 72) are measured.
   - Output is checked OUTSIDE the timed part.
   - Pass/fail uses only correctness and operation counts, never time.
3. Saves everything to work/R29-T029/results.txt.
Exits non-zero if any test or check fails.

Run from the repo root:
    python3 work/R29-T029/check.py
"""

import json
import os
import platform
import random
import statistics
import sys
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TEST_DIR = os.path.join(ROOT, "EazyDiner-Scraper")
RESULTS = os.path.join(HERE, "results.txt")
SIZES = (100, 1000, 10000)
REPEATS = 5
SEED = 29


def make_page(n, rng):
    return [{
        "res_name": "R%d-%d" % (i, rng.randint(0, 999)),
        "res_loc": "Area %d" % i,
        "critic": str(rng.randint(1, 5)),
        "res_cuisine": "A,B",
        "cost_for_two": "₹%d" % rng.randint(100, 5000),
    } for i in range(n)]


def run_tests():
    sys.path.insert(0, TEST_DIR)
    import test_restaurants
    suite = unittest.defaultTestLoader.loadTestsFromModule(test_restaurants)
    log = open(RESULTS + ".tmp", "w")
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    log.close()
    with open(RESULTS + ".tmp") as f:
        text = f.read()
    os.remove(RESULTS + ".tmp")
    return result, text, test_restaurants


def experiment(tr):
    rng = random.Random(SEED)
    rows, ok = [], True
    for n in SIZES:
        times = []
        for _ in range(REPEATS):
            page = make_page(n, rng)                 # fresh input
            mod, _, counter = tr.load_module(page)
            diner = mod.EazyDiner("Delhi NCR")
            start = time.perf_counter()
            out = diner.getRestaurants()
            times.append(time.perf_counter() - start)
            # correctness checks, outside the timed part
            data = json.loads(out)["restaurants"]
            good = (len(data) == n
                    and counter.find_calls == 5 * n
                    and data[0]["restaurant"] == page[0]["res_name"]
                    and data[-1]["cuisine"] == "A, B")
            ok = ok and good
        rows.append((n, 5 * n, counter.find_calls,
                     statistics.median(times), min(times), max(times)))
    return rows, ok


def main():
    result, log, tr = run_tests()
    rows, exp_ok = experiment(tr)
    ok = result.wasSuccessful() and result.testsRun > 0 and exp_ok
    lines = [
        "R29-T029 check results",
        "Command: python3 work/R29-T029/check.py",
        "Python: " + platform.python_version() + " on "
        + platform.platform(),
        "unittest (standard library); requests + bs4 faked",
        "Tests run: %d" % result.testsRun,
        "Failures: %d, Errors: %d" % (len(result.failures),
                                      len(result.errors)),
        "Experiment correctness: " + ("PASS" if exp_ok else "FAIL"),
        "Status: " + ("PASS" if ok else "FAIL"),
        "",
        "Complexity experiment (seed %d, %d repeats, fresh input each)"
        % (SEED, REPEATS),
        "n = number of .restaurant elements",
        "%8s %14s %14s %12s %12s %12s" % ("n", "expected find",
                                          "actual find", "median ms",
                                          "min ms", "max ms"),
    ]
    for n, exp, act, med, lo, hi in rows:
        lines.append("%8d %14d %14d %12.3f %12.3f %12.3f"
                     % (n, exp, act, med * 1e3, lo * 1e3, hi * 1e3))
    lines += ["", "Timings are observations only (no time limit).", "",
              log]
    text = "\n".join(lines)
    with open(RESULTS, "w") as f:
        f.write(text)
    print(text)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
