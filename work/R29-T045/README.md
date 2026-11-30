# R29-T045 — Repeatable checks for change_wall

| Input | Expected status | Observed status |
|---|---|---|
| `a.jpg`, twice in fresh state and once after the ordinary input | `success` | `success` |
| `photos/campus.jpg` | `success` | `success` |
| `missing.jpg`, with a mocked FileNotFoundError | `Wallpaper not found !` | `Wallpaper not found !` |

The checks mock Tkinter and the wallpaper setter. See `results.txt`
for the Python version, test command, and output.