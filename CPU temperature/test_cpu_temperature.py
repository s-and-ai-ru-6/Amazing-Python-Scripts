"""
Deterministic repeatability and input-isolation tests for get_cpu_temperature
in CPU temperature/temp.py.

Observable external dependencies (source lines in temp.py):
  - line 3, 20, 24: `psutil.sensors_temperatures()` is the sole external
    dependency of `get_cpu_temperature` (injected via optional `sensors_fn=None`
    so callers passing no arguments still invoke `psutil.sensors_temperatures`).
  - line 37, 43, 48-63: module import executes `get_cpu_temperature()`,
    `get_ram_and_cpu_util()` (`psutil.virtual_memory()`, `psutil.cpu_percent(...)`),
    and `print(...)`; all mocked by `load_module()` in isolated state.

Source preconditions for get_cpu_temperature:
  - line 8, 19-20: `sensors_fn=None` defaults to `psutil.sensors_temperatures`.
  - line 24-25: accesses `sensors_fn()['coretemp'][0].current` and returns it.
  - line 26-28: catches `(KeyError, IndexError)` and returns `"NA"`.

Expected values were calculated by hand before running.
"""

import importlib.util
import io
import os
import sys
import types
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace
from unittest import mock

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "temp.py")


def load_module(default_sensors=None):
    """Import temp.py in a fresh isolated module with psutil mocked."""
    fake_psutil = types.ModuleType("psutil")
    fake_psutil.sensors_temperatures = mock.Mock(
        return_value=default_sensors if default_sensors is not None else {}
    )
    fake_psutil.virtual_memory = mock.Mock(return_value=(1024 * 1024 * 512, 0, 50.0))
    fake_psutil.cpu_percent = mock.Mock(return_value=[10.0])

    spec = importlib.util.spec_from_file_location("cpu_temp_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    with mock.patch.dict(sys.modules, {"psutil": fake_psutil}), redirect_stdout(
        io.StringIO()
    ):
        spec.loader.exec_module(module)
    return module, fake_psutil


class GetCpuTemperatureTests(unittest.TestCase):

    def test_smallest_valid_input_literal(self):
        # Precondition: line 24 reads sensors_fn()['coretemp'][0].current
        mod, _ = load_module()
        fixture = {"coretemp": [SimpleNamespace(current=0.0)]}
        actual = mod.get_cpu_temperature(sensors_fn=lambda: fixture)
        self.assertEqual(actual, 0.0)
        self.assertEqual(fixture["coretemp"][0].current, 0.0)

    def test_ordinary_input_literal_selects_first_coretemp(self):
        # Precondition: line 24 indexes ['coretemp'][0] ignoring extra entries/sensors
        mod, _ = load_module()
        fixture = {
            "acpitz": [SimpleNamespace(current=48.0)],
            "coretemp": [
                SimpleNamespace(current=57.5),
                SimpleNamespace(current=61.0),
            ],
        }
        actual = mod.get_cpu_temperature(sensors_fn=lambda: fixture)
        self.assertEqual(actual, 57.5)

    def test_missing_or_empty_coretemp_returns_na(self):
        # Precondition: lines 26-28 catch KeyError / IndexError and return "NA"
        mod, _ = load_module()
        self.assertEqual(mod.get_cpu_temperature(sensors_fn=lambda: {}), "NA")
        self.assertEqual(
            mod.get_cpu_temperature(sensors_fn=lambda: {"coretemp": []}), "NA"
        )

    def test_default_parameter_preserves_psutil_caller(self):
        # Precondition: lines 19-20 use psutil.sensors_temperatures when sensors_fn is None
        mod, fake_psutil = load_module(
            default_sensors={"coretemp": [SimpleNamespace(current=42.25)]}
        )
        fake_psutil.sensors_temperatures.reset_mock()
        actual = mod.get_cpu_temperature()
        self.assertEqual(actual, 42.25)
        fake_psutil.sensors_temperatures.assert_called_once_with()

    def test_smallest_fixture_twice_in_fresh_isolated_state(self):
        results = []
        for _ in range(2):
            mod, _ = load_module()
            fixture = {"coretemp": [SimpleNamespace(current=0.0)]}
            results.append(mod.get_cpu_temperature(sensors_fn=lambda: fixture))
        self.assertEqual(results, [0.0, 0.0])

    def test_smallest_fixture_after_other_valid_inputs_is_isolated(self):
        mod, _ = load_module()
        ordinary = {"coretemp": [SimpleNamespace(current=57.5)]}
        missing = {}
        smallest = {"coretemp": [SimpleNamespace(current=0.0)]}

        first = mod.get_cpu_temperature(sensors_fn=lambda: ordinary)
        second = mod.get_cpu_temperature(sensors_fn=lambda: missing)
        third = mod.get_cpu_temperature(sensors_fn=lambda: smallest)

        self.assertEqual(first, 57.5)
        self.assertEqual(second, "NA")
        self.assertEqual(third, 0.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
