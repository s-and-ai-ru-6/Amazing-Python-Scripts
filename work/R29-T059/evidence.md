# R29-T059 check evidence

- Command in the documented Python 3 virtual environment: `python3 work/R29-T059/check.py`
- Runtime: Python 3.9.6, NumPy 2.0.2, Plotly 7.1.0.
- Result: 3 correctness tests passed, followed by five measurements each at 8×8, 16×16, and 32×32.
- Input size: `r*c` cells (`r` rows and `c` columns). Timed work is matrix generation plus Plotly figure construction; imports, process startup, rendering, and assertions are outside the interval.
- Independent expected matrices and actual matrices, fixed seeds, per-size medians and ranges are recorded in `benchmark.json`.
- The medians are nearly flat at these small sizes because Plotly figure setup dominates. The data supports the O(r*c) data-dependent construction bound, but the observed timings do not show a clear scaling slope.
- The assignment called the target “Data Visualization”; the checked-in source has no such function. This change measures the actual heat-map construction by extracting it into `build_heatmap` and keeps display behavior in `main()`.
