# R29-T058 check evidence

- Command: `python3 work/R29-T058/check.py`
- Runtime: Python 3.9.6
- Result: 1 test passed; GUI widgets were replaced with local fakes.
- Empty-result case: `time_left = 0`, `play = None`; expected `None`, unchanged score/input/widgets.
- Ordinary case after the empty-result case: `time_left = 1`, entry text `White`, event object; expected score +1, cleared entry and updated labels.
- Source path: `Color Guess-GUI/Color_guess.py`, `start_game` and `change_color` (lines 10-20).
