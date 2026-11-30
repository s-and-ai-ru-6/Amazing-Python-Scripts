# R29-T055 — Deterministic Execution for `get_cpu_temperature`

Source: `CPU temperature/temp.py` (`get_cpu_temperature`, lines 8–28).

## Observable Dependencies

- `psutil.sensors_temperatures()` (line 20, 24): hardware/OS sensor reading. Exposed via optional parameter `sensors_fn=None` (defaulting to `psutil.sensors_temperatures` to preserve existing zero-argument callers).
- Module import side effects (lines 47–63): calls `get_cpu_temperature()`, `get_ram_and_cpu_util()`, and `print(...)`; mocked via fake `psutil` in `sys.modules` and redirected stdout.
- `from __future__ import annotations` added at line 1 so `float | str` works on Python 3.9 as well as 3.10+.

## Repeatability Fixtures

| Run | Input | Expected | Observed |
|---|---|---|---|
| Fresh run 1 | `{"coretemp": [0.0]}` | `0.0` | `0.0` |
| Fresh run 2 | `{"coretemp": [0.0]}` | `0.0` | `0.0` |
| Ordinary input | `{"coretemp": [57.5, 61.0]}` | `57.5` | `57.5` |
| Missing key | `{}` | `"NA"` | `"NA"` |
| After other inputs | `{"coretemp": [0.0]}` | `0.0` | `0.0` |

## Verification

```
python3 work/R29-T055/check.py
```

Results saved in `work/R29-T055/results.txt`.
