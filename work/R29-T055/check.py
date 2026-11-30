"""
R29-T055 check runner.

Runs deterministic execution and repeatability tests for get_cpu_temperature in
CPU temperature/temp.py (CPU temperature/test_cpu_temperature.py), records
inputs, expected vs actual results, and tool versions in
work/R29-T055/results.txt, and exits non-zero if any test fails.

Run from repository root:
    python3 work/R29-T055/check.py
"""

import io
import os
import platform
import sys
import unittest
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TEST_DIR = os.path.join(ROOT, "CPU temperature")
RESULTS = os.path.join(HERE, "results.txt")


def main():
    sys.path.insert(0, TEST_DIR)
    import test_cpu_temperature as mod

    suite = unittest.defaultTestLoader.loadTestsFromModule(mod)
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)

    # Record explicit fixture comparison table (fresh x2, after ordinary, missing)
    m1, _ = mod.load_module()
    r_fresh_1 = m1.get_cpu_temperature(
        sensors_fn=lambda: {"coretemp": [SimpleNamespace(current=0.0)]}
    )
    m2, _ = mod.load_module()
    r_fresh_2 = m2.get_cpu_temperature(
        sensors_fn=lambda: {"coretemp": [SimpleNamespace(current=0.0)]}
    )
    r_ordinary = m2.get_cpu_temperature(
        sensors_fn=lambda: {
            "coretemp": [SimpleNamespace(current=57.5), SimpleNamespace(current=61.0)]
        }
    )
    r_missing = m2.get_cpu_temperature(sensors_fn=lambda: {})
    r_after = m2.get_cpu_temperature(
        sensors_fn=lambda: {"coretemp": [SimpleNamespace(current=0.0)]}
    )

    table = [
        ("smallest_fresh_1 ({coretemp:[0.0]})", 0.0, r_fresh_1),
        ("smallest_fresh_2 ({coretemp:[0.0]})", 0.0, r_fresh_2),
        ("ordinary ({coretemp:[57.5, 61.0]})", 57.5, r_ordinary),
        ("missing_key ({})", "NA", r_missing),
        ("smallest_after_other ({coretemp:[0.0]})", 0.0, r_after),
    ]
    table_ok = all(exp == act for _, exp, act in table)
    ok = result.wasSuccessful() and result.testsRun > 0 and table_ok

    out = [
        "R29-T055 check results",
        "Command: python3 work/R29-T055/check.py",
        "Python: " + platform.python_version(),
        "unittest (standard library); psutil mocked / injected via sensors_fn",
        "Tests run: %d" % result.testsRun,
        "Failures: %d, Errors: %d" % (len(result.failures), len(result.errors)),
        "Status: " + ("PASS" if ok else "FAIL"),
        "",
        "Fixture | expected | actual",
    ] + [
        "%-40s | %r | %r" % (label, exp, act) for label, exp, act in table
    ] + ["", stream.getvalue()]

    text = "\n".join(out)
    with open(RESULTS, "w", encoding="utf-8") as f:
        f.write(text)
    print(text)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
