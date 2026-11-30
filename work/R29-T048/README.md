# R29-T048 — Empty-list deletion and recovery

The test starts with an empty to-do list containing only the two header lines.

| Input | Expected result | Observed result |
|---|---|---|
| `2` — Delete from the empty list | Prints `There is no item in the list kindly add some items` and leaves the file unchanged | Message printed and file unchanged |
| `1`, `09:30`, `Revise Python` | Adds item 1 with the supplied time and description in the same session | Item 1 added with the expected time and description |
| `5` — Exit | Prints `Thank you for using our application` | Exit message printed |

Run `python3 work/R29-T048/check.py` from the repository root.
See `results.txt` for the Python version and test output.