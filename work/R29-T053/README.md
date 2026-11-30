# R29-T053 — Independent Reference Comparison for Auto-Fill-Google-Forms

Source: `Auto-Fill-Google-Forms/readme.md` (lines 1–50) and `Auto-Fill-Google-Forms/test.py` (lines 1–48).

## Oracle Design

- Explicit hand-calculated expected-result table of 22 small valid CSV inputs (`0` to `6` rows) in `Auto-Fill-Google-Forms/test_autofill_reference.py` (`REFERENCE_TABLE`).
- Verifies ordered `(name, email, phone_number)` extraction, exact browser call sequence (`get` -> per-row `send_keys` x3, `click(Submit)`, `back` -> `quit`), and non-mutation of `input.csv` on disk.
- External dependencies mocked: `selenium.webdriver.Firefox` and `time.sleep`.

## Verification

```
python3 work/R29-T053/check.py
```

Results saved in `work/R29-T053/results.txt`.
