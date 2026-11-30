import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK = ROOT / "Torrent to Drive Downloader" / "leech.ipynb"


class ElapsedTimeTests(unittest.TestCase):
    def test_elapsed_time_display(self):
        notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
        source = "".join(notebook["cells"][3]["source"])

        # Cell 4 uses begin and end as timestamps. The elapsed-time block
        # sits between the COMPLETE message and the final timestamp print.
        _, start, remainder = source.partition('print(handle.name(), "COMPLETE")')
        block, finish, _ = remainder.partition("print(datetime.datetime.now())")
        self.assertTrue(start, "Missing COMPLETE message in cell 4")
        self.assertTrue(finish, "Missing final timestamp print in cell 4")

        fixtures = (
            (100.0, 100.0, "Elapsed Time:  0 min : 0 sec\n"),
            (100.0, 225.75, "Elapsed Time:  2 min : 5 sec\n"),
        )

        for begin, end, expected in fixtures:
            with self.subTest(begin=begin, end=end):
                output = io.StringIO()
                with redirect_stdout(output):
                    exec(block.strip(), {"begin": begin, "end": end})
                self.assertEqual(output.getvalue(), expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)