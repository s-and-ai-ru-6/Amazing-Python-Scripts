import importlib.util
import sys
import unittest
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock, patch


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SOURCE_FILE = (
    PROJECT_ROOT
    / "Changing_Wall_Paper_using_python"
    / "Changing_Wall_Paper.py"
)


def load_wallpaper_script(wallpaper_setter):
    fake_tkinter = ModuleType("tkinter")
    fake_tkinter.Tk = Mock()
    fake_tkinter.StringVar = Mock(
        side_effect=lambda: SimpleNamespace(get=Mock(), set=Mock())
    )
    fake_tkinter.Label = Mock()
    fake_tkinter.Button = Mock()
    fake_tkinter.W = "w"
    fake_tkinter.mainloop = Mock()
    fake_tkinter.filedialog = ModuleType("tkinter.filedialog")

    fake_wallpaper = ModuleType("wallpaper")
    fake_wallpaper.set_wallpaper = wallpaper_setter

    spec = importlib.util.spec_from_file_location("wallpaper_script", SOURCE_FILE)
    module = importlib.util.module_from_spec(spec)
    with patch.dict(
        sys.modules, {"tkinter": fake_tkinter, "wallpaper": fake_wallpaper}
    ):
        spec.loader.exec_module(module)
    return module


class ChangeWallpaperTests(unittest.TestCase):
    def check_fixture(
        self, module, setter, selected_path, expected_path, expected_status
    ):
        # Line 13 reads path.get(), converts it to str, and calls the setter.
        # Lines 14 and 18 choose the status. Line 19 writes it to result.
        module.path.get.return_value = selected_path
        module.path.get.reset_mock()
        module.path.set.reset_mock()
        module.result.set.reset_mock()
        setter.reset_mock()

        returned_value = module.change_wall()

        module.path.get.assert_called_once_with()
        module.path.set.assert_not_called()
        setter.assert_called_once_with(expected_path)
        module.result.set.assert_called_once_with(expected_status)
        self.assertIsNone(returned_value)

    def test_short_path_twice_in_fresh_state(self):
        for run in (1, 2):
            with self.subTest(run=run):
                setter = Mock(return_value=None)
                module = load_wallpaper_script(setter)
                self.check_fixture(module, setter, "a.jpg", "a.jpg", "success")

    def test_short_path_after_another_valid_path(self):
        setter = Mock(return_value=None)
        module = load_wallpaper_script(setter)

        self.check_fixture(
            module, setter, "photos/campus.jpg", "photos/campus.jpg", "success"
        )
        self.check_fixture(module, setter, "a.jpg", "a.jpg", "success")

    def test_setter_failure_updates_status(self):
        setter = Mock(side_effect=FileNotFoundError("missing.jpg"))
        module = load_wallpaper_script(setter)

        self.check_fixture(
            module, setter, "missing.jpg", "missing.jpg", "Wallpaper not found !"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)