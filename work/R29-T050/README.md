# R29-T050 — Mutation-Resistant Tests for `showCal`

Source: `Calendar GUI/Calendar_gui.py` (`showCal`, lines 6–27).

## Protected Condition

- **Line 22:** `cal_data = calendar.calendar(find_year)`
- **Deliberate mutant tested in temporary copy:** `cal_data = calendar.calendar(find_year + 1)`
- **Original result:** All 4 tests pass (`EXPECTED_CAL_1` for `"1"`, `EXPECTED_CAL_2024` for `"2024"`, repeatability, and `ValueError` on `"abc"`).
- **Mutant result:** Named tests `test_smallest_valid_year_1_renders_exact_calendar` and `test_ordinary_leap_year_2024_renders_exact_calendar` fail with `AssertionError` because the rendered calendar shifts year header, weekdays, and leap day.

## Verification

```
python3 work/R29-T050/check.py
```

Results saved in `work/R29-T050/results.txt`.
