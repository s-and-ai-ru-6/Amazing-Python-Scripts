"""
R29-T053 check runner.

Runs independent reference-comparison tests for Auto-Fill-Google-Forms
(Auto-Fill-Google-Forms/test_autofill_reference.py), writes inputs,
expected vs actual comparisons, and tool versions to
work/R29-T053/results.txt, and exits non-zero if any check fails.

Run from repository root:
    python3 work/R29-T053/check.py
"""

import io
import os
import platform
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TEST_DIR = os.path.join(ROOT, "Auto-Fill-Google-Forms")
RESULTS = os.path.join(HERE, "results.txt")


def main():
    sys.path.insert(0, TEST_DIR)
    import test_autofill_reference as ref

    suite = unittest.defaultTestLoader.loadTestsFromModule(ref)
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)

    rows = []
    table_ok = True
    for label, csv_text, expected in ref.REFERENCE_TABLE:
        actual_records, events, _ = ref.run_autofill_with_csv(csv_text)
        match = (
            actual_records == expected
            and events == ref.expected_events(expected)
        )
        if not match:
            table_ok = False
        rows.append(
            "%-30s | expected=%d rows | actual=%d rows | %s"
            % (label, len(expected), len(actual_records), "OK" if match else "MISMATCH")
        )

    ok = result.wasSuccessful() and result.testsRun > 0 and table_ok
    out = [
        "R29-T053 check results",
        "Command: python3 work/R29-T053/check.py",
        "Python: " + platform.python_version(),
        "unittest (standard library); selenium.webdriver.Firefox and time.sleep mocked",
        "Tests run: %d" % result.testsRun,
        "Failures: %d, Errors: %d" % (len(result.failures), len(result.errors)),
        "Reference table: %d inputs, %s" % (
            len(rows), "all OK" if table_ok else "MISMATCH"
        ),
        "Status: " + ("PASS" if ok else "FAIL"),
        "",
        "Case | expected | actual | match",
    ] + rows + ["", stream.getvalue()]

    text = "\n".join(out)
    with open(RESULTS, "w", encoding="utf-8") as f:
        f.write(text)
    print(text)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
