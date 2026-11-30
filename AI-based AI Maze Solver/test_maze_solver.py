"""
Boundary tests for MazeSolver in AI-based AI Maze Solver/maze.py.

Source contract and preconditions (line numbers in maze.py):
  - line 25-29: MazeSolver.__init__(maze) sets:
      * line 26: self.rows = len(maze)
      * line 27: self.cols = len(maze[0])   (raises IndexError if maze == [])
      * line 28: self.start = (0, 0)
      * line 29: self.goal = (self.rows - 1, self.cols - 1)
  - line 31-42: get_neighbors(node) checks row > 0 (line 34),
    row < self.rows - 1 (line 36), col > 0 (line 38),
    col < self.cols - 1 (line 40); cells are passable when falsy.
  - line 44-45: heuristic(node) returns Manhattan distance to self.goal.
  - line 47-62: solve() checks `current == self.goal` (line 57) before
    expanding neighbors; line 61 sets `current = g_score[current]`, so
    reaching goal returns [self.goal].
  - line 77: solve() returns None when open_set empties without reaching goal.

Expected values were calculated by hand before running.
"""

import importlib.util
import os
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maze.py")


def load_module():
    """Import maze.py; main() is guarded by __name__ == '__main__' (line 110)."""
    spec = importlib.util.spec_from_file_location("maze_solver_mod", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class MazeSolverBoundaryTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.mod = load_module()

    def test_smallest_valid_1x1_open(self):
        # Precondition: non-empty 1x1 grid (lines 26-29)
        grid = [[0]]
        solver = self.mod.MazeSolver(grid)
        self.assertEqual(solver.rows, 1)
        self.assertEqual(solver.cols, 1)
        self.assertEqual(solver.start, (0, 0))
        self.assertEqual(solver.goal, (0, 0))
        self.assertEqual(solver.heuristic((0, 0)), 0)
        self.assertEqual(solver.get_neighbors((0, 0)), [])
        self.assertEqual(solver.solve(), [(0, 0)])
        self.assertEqual(grid, [[0]])

    def test_boundary_1x1_blocked_cell_still_at_goal(self):
        # Line 57 checks current == self.goal before get_neighbors()
        grid = [[1]]
        solver = self.mod.MazeSolver(grid)
        self.assertEqual(solver.start, (0, 0))
        self.assertEqual(solver.goal, (0, 0))
        self.assertEqual(solver.solve(), [(0, 0)])

    def test_boundary_1x2_open_and_blocked(self):
        # Valid boundary: 1x2 open vs 1x2 blocked goal (lines 29, 40, 77)
        open_solver = self.mod.MazeSolver([[0, 0]])
        self.assertEqual(open_solver.goal, (0, 1))
        self.assertEqual(open_solver.get_neighbors((0, 0)), [(0, 1)])
        self.assertEqual(open_solver.solve(), [(0, 1)])

        blocked_solver = self.mod.MazeSolver([[0, 1]])
        self.assertEqual(blocked_solver.get_neighbors((0, 0)), [])
        self.assertIsNone(blocked_solver.solve())

    def test_ordinary_3x3_maze_and_no_input_mutation(self):
        # Ordinary interior input: 3x3 grid with blocked middle row except col 2
        grid = [
            [0, 0, 0],
            [1, 1, 0],
            [0, 0, 0],
        ]
        snapshot = [row[:] for row in grid]
        solver = self.mod.MazeSolver(grid)
        self.assertEqual(solver.rows, 3)
        self.assertEqual(solver.cols, 3)
        self.assertEqual(solver.start, (0, 0))
        self.assertEqual(solver.goal, (2, 2))
        self.assertEqual(solver.heuristic((0, 0)), 4)
        self.assertEqual(solver.get_neighbors((0, 0)), [(0, 1)])
        self.assertEqual(solver.get_neighbors((1, 2)), [(0, 2), (2, 2)])
        # Line 61 follows g_score integer distance, returning [self.goal]
        self.assertEqual(solver.solve(), [(2, 2)])
        self.assertEqual(grid, snapshot)

    def test_ordinary_3x3_unreachable_goal_returns_none(self):
        grid = [
            [0, 0, 0],
            [1, 1, 1],
            [0, 0, 0],
        ]
        solver = self.mod.MazeSolver(grid)
        self.assertIsNone(solver.solve())

    def test_unsupported_empty_maze_raises_index_error(self):
        # Line 27 accesses maze[0], raising IndexError on []
        with self.assertRaises(IndexError):
            self.mod.MazeSolver([])

    def test_boundary_empty_inner_row_returns_none(self):
        # Line 26-29: rows=1, cols=0 -> goal=(0, -1) != start=(0, 0)
        solver = self.mod.MazeSolver([[]])
        self.assertEqual(solver.rows, 1)
        self.assertEqual(solver.cols, 0)
        self.assertEqual(solver.start, (0, 0))
        self.assertEqual(solver.goal, (0, -1))
        self.assertIsNone(solver.solve())

    def test_unsupported_ragged_maze_raises_index_error(self):
        # Line 27 assumes row 1 has len(maze[0]) == 2 columns
        solver = self.mod.MazeSolver([[0, 0], [0]])
        with self.assertRaises(IndexError):
            solver.solve()

    def test_get_neighbors_out_of_bounds_node_raises(self):
        # Line 36 accesses self.maze[row + 1][col] when row == -1 < rows - 1
        solver = self.mod.MazeSolver([[0, 0], [0, 0]])
        with self.assertRaises(IndexError):
            solver.get_neighbors((-1, 2))


if __name__ == "__main__":
    unittest.main(verbosity=2)
