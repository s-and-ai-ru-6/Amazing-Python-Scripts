# R29-T033: Cross-check `image1`

File: `Blending Images/blending_Image.py`, `image1` at line 10.

## What `image1` does
- No arguments, returns `None` (line 10).
- Asks for a file with `askopenfilename()` (line 11, GUI).
- Reads it with `cv2.imread` into the global `img1` (line 12-13).
  Default: BGR, 3 channels, uint8.
- Resizes it to 500 x 500 (line 14).
- Does not change the file on disk.
- External dependencies: tkinter (faked in the tests, no window
  opens), file picker (faked), OpenCV (real), temporary files.

## Independent reference (oracle)
For a **one-colour** image of any size, the result must be
500 x 500 x 3, uint8, with every pixel that same colour. The oracle
builds this with `numpy.full` only. It does not call `image1` or
`cv2.resize`.

## Fixtures (written before running)
| Case | Input | Source line | Expected |
|---|---|---|---|
| Smallest | 1x1 PNG, BGR (10, 20, 30) | 13-14 | 500x500x3, every pixel (10, 20, 30), returns `None` |
| Ordinary | 480x640, left half (200,0,0), right half (0,0,200) | 14 | 500x500x3, far-left pixel (200,0,0), far-right (0,0,200) |
| 24-input table | sizes 1x1 ... 720x1280, incl. 499/500/501 edges | 13-14 | equal to the oracle for every input |
| Grey | 1x1 grey 77 | 13 | read as (77, 77, 77) everywhere |
| No mutation | 3x5 PNG | 11-14 | file bytes unchanged |

Full input / expected / actual table: `results.txt`.

## Result
All 24 inputs match the oracle. **No mismatch was found**, so no fix
was needed. A short explanation of one result was added as a comment
in `image1`.

## Observation (documented, not fixed)
Minimal case: the file picker is cancelled, so `askopenfilename()`
returns `""`. Then `cv2.imread("")` returns `None` (line 13) and
`cv2.resize` raises `cv2.error` (line 14). `img1` is left as `None`.
A later valid call works again. This is tested as the current
behavior.

## How to run
OpenCV and numpy are needed (`pip install opencv-python numpy`, as in
the folder's ReadMe). With the venv made for this work:
```
~/snai/.venv/bin/python work/R29-T033/check.py
```
6 tests + a 24-row table. Exits non-zero if anything fails.

## Tool versions
Python 3.14.6, opencv-python-headless 5.1.0 (same `cv2` API as
opencv-python, no GUI), numpy 2.5.5, unittest.

Note: remove `work/R29-T033/` before any upstream PR.
