import io
import os
import runpy
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "TODO (CLI-VER)" / "todolist.py"

EMPTY_LIST = "_________TODO LIST__________\n    TIME                   WORK"
EMPTY_DELETE_MESSAGE = "There is no item in the list kindly add some items"
ADDED_ITEM = "\n1    09:30                   Revise Python"


class TodoCliTests(unittest.TestCase):
    def test_empty_delete_then_add(self):
        # Lines 4 and 6–8 count the rows after the two header lines.
        # Lines 29–31 reject deletion when there are zero items.
        # Lines 19–28 read the time and work, then append item 1.
        # Lines 114–116 read the next command and exit on 5.
        replies = iter(("2", "1", "09:30", "Revise Python", "5"))
        output = io.StringIO()
        original_directory = Path.cwd()

        with tempfile.TemporaryDirectory() as directory:
            todo_file = Path(directory) / "TODO (CLI-VER)" / "todolist.txt"
            todo_file.parent.mkdir()
            todo_file.write_text(EMPTY_LIST, encoding="utf-8")

            def answer():
                reply = next(replies)
                if reply == "1":
                    # This prompt comes immediately after the rejected delete.
                    self.assertIn(EMPTY_DELETE_MESSAGE, output.getvalue())
                    self.assertEqual(todo_file.read_text(encoding="utf-8"), EMPTY_LIST)
                return reply

            try:
                os.chdir(directory)
                with patch("builtins.input", side_effect=answer) as mocked_input:
                    with redirect_stdout(output):
                        runpy.run_path(str(SOURCE), run_name="__main__")
                self.assertEqual(mocked_input.call_count, 5)
                self.assertIn("Thank you for using our application", output.getvalue())
                self.assertEqual(
                    todo_file.read_text(encoding="utf-8"),
                    EMPTY_LIST + ADDED_ITEM,
                )
            finally:
                os.chdir(original_directory)


if __name__ == "__main__":
    unittest.main(verbosity=2)