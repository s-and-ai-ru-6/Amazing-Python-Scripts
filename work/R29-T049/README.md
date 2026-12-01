# R29-T049 — Search File scaling

| Input | Expected result | Observed result |
|---|---|---|
| Empty filename list | No paths, 0 candidates | No paths, 0 candidates |
| notes.txt, clip.mp4, trailer.mp4 | Paths for clip.mp4 and trailer.mp4 in that order, 3 candidates | Both paths in order, 3 candidates |
| 10, 100, and 1,000 filenames with one MP4 each | Only the clip.mp4 path, with 10, 100, and 1,000 candidates respectively | Expected path and counts in all five runs per size |

Here, n is the number of filenames supplied to the matcher. Under a fixed
pattern and bounded filename length, matching takes O(n) work. The checks
count candidate filenames with a mocked directory walk. Disk I/O and
startup time are outside the measurement.

The original script failed with an IndentationError, recorded in
before.txt. After restoring the nested loop indentation, both focused
tests passed. See after.txt for the command, Python version, and counts.