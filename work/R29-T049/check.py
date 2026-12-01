import fnmatch
import io
import os
import random
import runpy
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from statistics import median
from unittest.mock import patch


SOURCE = (
    Path(__file__).resolve().parents[2]
    / "Search_File"
    / "searching_specific_files.py"
)
ROOT = "/home/tuts/Documents"


class SearchFileTests(unittest.TestCase):
    def run_search(self, filenames):
        output = io.StringIO()
        candidates = []
        original_filter = fnmatch.filter

        def count_candidates(names, pattern):
            self.assertEqual(pattern, "*.mp4")
            candidates.append(len(names))
            return original_filter(names, pattern)

        # Source lines 6–11 establish the root, pattern, directory rows,
        # and printed paths. README lines 3–4 describe walk and matching.
        with patch("os.walk", return_value=iter([(ROOT, [], filenames)])) as walk:
            with patch("fnmatch.filter", side_effect=count_candidates):
                with redirect_stdout(output):
                    runpy.run_path(str(SOURCE), run_name="__main__")
        walk.assert_called_once_with(ROOT)
        return output.getvalue().splitlines(), candidates

    def test_smallest_and_ordinary_inputs(self):
        cases = (
            ([], [], [0]),
            (
                ["notes.txt", "clip.mp4", "trailer.mp4"],
                [f"{ROOT}/clip.mp4", f"{ROOT}/trailer.mp4"],
                [3],
            ),
        )
        for filenames, expected_paths, expected_counts in cases:
            with self.subTest(filenames=filenames):
                self.assertEqual(
                    self.run_search(filenames),
                    (expected_paths, expected_counts),
                )

    def test_scaling(self):
        for size in (10, 100, 1000):
            with self.subTest(size=size):
                counts = []
                for repetition in range(5):
                    filenames = ["clip.mp4"] + [
                        f"file-{index}.txt" for index in range(size - 1)
                    ]
                    random.Random(repetition).shuffle(filenames)
                    paths, batches = self.run_search(filenames)
                    self.assertEqual(paths, [f"{ROOT}/clip.mp4"])
                    self.assertEqual(batches, [size])
                    counts.append(sum(batches))

                print(
                    f"n={size}: counts={counts}, median={median(counts)}, "
                    f"range={min(counts)}–{max(counts)}"
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)