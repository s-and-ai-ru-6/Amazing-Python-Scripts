# R29-T052 — Supported Boundaries of `MazeSolver`

Source: `AI-based AI Maze Solver/maze.py` (`MazeSolver`, lines 5–77).

## Boundary Partition Table

| Partition | Input | Expected behavior | Source line |
|---|---|---|---|
| Unsupported (empty outer) | `[]` | `__init__` raises `IndexError` on `maze[0]` | 27 |
| Degenerate (empty row) | `[[]]` | `rows=1, cols=0, goal=(0, -1)`; `solve()` returns `None` | 26–29, 77 |
| Smallest valid (1x1 open) | `[[0]]` | `start == goal == (0, 0)`; `solve()` returns `[(0, 0)]` | 28–29, 57–62 |
| Boundary (1x1 blocked) | `[[1]]` | `current == self.goal` matches before neighbors; returns `[(0, 0)]` | 57–62 |
| Boundary (1x2 open) | `[[0, 0]]` | `goal=(0, 1)`; `solve()` returns `[(0, 1)]` | 29, 40, 57–62 |
| Boundary (1x2 blocked) | `[[0, 1]]` | `get_neighbors((0, 0)) == []`; `solve()` returns `None` | 40, 77 |
| Ordinary interior (3x3) | `[[0, 0, 0], [1, 1, 0], [0, 0, 0]]` | `goal=(2, 2)`, `heuristic((0, 0)) == 4`, `solve()` returns `[(2, 2)]`, input unchanged | 29, 45, 57–62 |
| Ordinary unreachable (3x3) | `[[0, 0, 0], [1, 1, 1], [0, 0, 0]]` | `solve()` returns `None` | 77 |
| Unsupported (ragged) | `[[0, 0], [0]]` | `solve()` raises `IndexError` when indexing shorter row | 27, 36 |
| Unsupported node | `get_neighbors((-1, 2))` | Raises `IndexError` | 36 |

## Verification

```
python3 work/R29-T052/check.py
```

Results saved in `work/R29-T052/results.txt`.
