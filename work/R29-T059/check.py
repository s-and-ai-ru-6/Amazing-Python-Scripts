"""Regression check and reproducible complexity experiment for heat_maps."""
import json
import platform
import statistics
import time
import unittest
from pathlib import Path

import numpy as np
import plotly

from importlib.util import spec_from_file_location, module_from_spec


SOURCE = Path("Data-Visualization/HeatMap/heat_maps.py")
SPEC = spec_from_file_location("heat_maps", SOURCE)
HEAT_MAPS = module_from_spec(SPEC)
SPEC.loader.exec_module(HEAT_MAPS)
FIXTURE_RESULTS = []


class HeatMapRegressionTests(unittest.TestCase):
    def assert_fixture(self, rows, columns, seed):
        # Source precondition: build_heatmap produces a (columns, rows) matrix
        # at heat_maps.py:18; the original script uses rows=5, columns=3.
        actual, figure = HEAT_MAPS.build_heatmap(
            rows, columns, rng=np.random.RandomState(seed)
        )
        expected = np.random.RandomState(seed).randint(
            low=0, high=50, size=(columns, rows)
        )
        np.testing.assert_array_equal(actual, expected)
        np.testing.assert_array_equal(np.asarray(figure.data[0].z), expected)
        self.assertEqual(len(figure.data[0].x), rows)
        self.assertEqual(len(figure.data[0].y), columns)
        FIXTURE_RESULTS.append({
            "rows": rows,
            "columns": columns,
            "seed": seed,
            "expected_matrix": expected.tolist(),
            "actual_matrix": actual.tolist(),
            "figure_matrix": np.asarray(figure.data[0].z).tolist(),
        })

    def test_smallest_valid_matrix(self):
        self.assert_fixture(rows=1, columns=1, seed=42)

    def test_ordinary_script_dimensions(self):
        self.assert_fixture(rows=5, columns=3, seed=42)

    def test_rejects_nonpositive_dimensions(self):
        with self.assertRaisesRegex(ValueError, "positive"):
            HEAT_MAPS.build_heatmap(rows=0, columns=3)


def benchmark():
    sizes = (8, 16, 32)
    repetitions = 5
    results = []
    for size in sizes:
        samples = []
        for repetition in range(repetitions):
            seed = 4200 + repetition
            rng = np.random.RandomState(seed)
            expected = np.random.RandomState(seed).randint(
                low=0, high=50, size=(size, size)
            )
            started = time.perf_counter()
            actual, figure = HEAT_MAPS.build_heatmap(size, size, rng=rng)
            elapsed = time.perf_counter() - started

            # Correctness and figure checks stay outside the timed interval.
            np.testing.assert_array_equal(actual, expected)
            np.testing.assert_array_equal(np.asarray(figure.data[0].z), expected)
            samples.append(elapsed)
        results.append({
            "rows": size,
            "columns": size,
            "cells": size * size,
            "repetitions": repetitions,
            "median_seconds": statistics.median(samples),
            "range_seconds": [min(samples), max(samples)],
        })

    report = {
        "command": "python3 work/R29-T059/check.py",
        "input_size_variable": "r*c cells (r rows, c columns)",
        "timed_scope": "matrix generation plus Plotly figure construction; excludes imports, process startup, rendering, and correctness assertions",
        "complexity_claim": "O(r*c) data-dependent construction work",
        "measurement_interpretation": "Measured medians are nearly flat at these small sizes because figure setup dominates; do not infer a timing slope or threshold from this run.",
        "repetitions_per_size": repetitions,
        "tools": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "plotly": plotly.__version__,
        },
        "fixture_checks": FIXTURE_RESULTS,
        "measurements": results,
    }
    output = Path("work/R29-T059/benchmark.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(HeatMapRegressionTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)
    benchmark()
