# R29-T028: Failure behavior of `home()`

File: `Image editor python script/Image_editing_script.py`, `home()` at line 26.

## What `home()` does
- Inputs: none (line 26: `def home():`).
- Result: always `None` (no `return` after line 46).
- Side effect: prints 10 menu lines to stdout (lines 28-46).
- Changes no global state (`im`, `width`, `height`, `pixels` are untouched).
- External dependency: stdout only.

`home()` has no error branch of its own. Its contract is total, so the
valid "empty result" is `None`. The failure paths come from outside:

| Case | Input | Source line | Expected | Actual |
|---|---|---|---|---|
| Smallest valid | `home()` | 26, 28-46 | returns `None`, prints the 10-line menu | same |
| Ordinary | `home()` twice (as `main()` does, line 520) | 520, 28-46 | menu printed twice, state unchanged | same |
| Failure 1 | `home("extra")` | 26 (no parameters) | `TypeError`, nothing printed, state unchanged, next call works | same |
| Failure 2 | `home()` with closed stdout | 28 (first `print`, no try/except) | `ValueError` (closed file) goes up, stdout restored, next call works | same |

No code change in `Image_editing_script.py` was needed: the tests show
the behavior matches the contract.

## How to run
```
python3 work/R29-T028/check.py
```
- Tests: `Image editor python script/test_home.py` (unittest, 4 tests).
- External I/O mocked: `input()`, `PIL.Image.open` (stubbed), stdout.
- Results are saved to `work/R29-T028/results.txt`.
- Exit code is non-zero if any test fails or no test runs (checked by
  editing an expected value: exit 1).

## Tool versions
- Python 3.14.6, unittest (standard library). Pillow not needed (stubbed).

Note: remove `work/R29-T028/` before any upstream PR.
