"""Focused regression checks for R29-T056.

The import is run with a short, deterministic game transcript because the
legacy module starts its CLI game at module load time.
"""
import builtins
import contextlib
import io
import random
import runpy
import unittest
from unittest.mock import patch


def load_module():
    transcript = iter(("X", "n", "no"))
    with patch.object(builtins, "input", side_effect=lambda *_: next(transcript)), \
            patch.object(random, "choice", return_value="Player 1"), \
            contextlib.redirect_stdout(io.StringIO()):
        return runpy.run_path("AI TicTacToe/TicTacToe.py")


class DisplayBoardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.display_board = staticmethod(load_module()["display_board"])

    def assert_board(self, board, expected):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = self.display_board(board)
        self.assertIsNone(result)
        self.assertEqual(output.getvalue(), expected)

    def test_smallest_valid_board(self):
        # Source precondition: display_board reads board positions 1..9
        # (AI TicTacToe/TicTacToe.py, original lines 5-12).
        self.assert_board(
            [" "] * 10,
            "-------------\n|   |   |   |\n-------------\n"
            "|   |   |   |\n-------------\n|   |   |   |\n-------------\n",
        )

    def test_ordinary_board(self):
        # Source precondition: the displayed order is 7..9, 4..6, then 1..3
        # (AI TicTacToe/TicTacToe.py, original lines 5-12).
        self.assert_board(
            [" ", "X", "O", "X", "O", "X", "O", "X", "O", "X"],
            "-------------\n| X | O | X |\n-------------\n"
            "| O | X | O |\n-------------\n| X | O | X |\n-------------\n",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
