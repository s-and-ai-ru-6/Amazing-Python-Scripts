# R29-T030: Strengthen the tests of `automated_backup`

File: `Automated Script/Script.py`, `automated_backup` at line 5.

## What `automated_backup` does
- Inputs: `source_dir`, `destination_dir` (strings). Result: always `None`.
- Line 8-10: if the source does not exist, print a message and return.
- Line 13: create the destination folder.
- Line 16-21: copy every file with `shutil.copy2`.
- Line 23: print `Backup completed successfully!`.
- Line 24-25: other errors are caught and printed.
- It never changes the source folder.
- External dependencies: the file system (the tests use temporary
  folders) and stdout.

## Defect found and fixed
Before this change, `Script.py` could not load:
`IndentationError: unindent does not match any outer indentation level`
at line 34. The usage text at the bottom had a 2-space indent.
All 4 new tests failed with this error. The fix moves that text to
column 0. No logic was changed.

## Mutation
- Protected condition: line 8, `if not os.path.exists(source_dir):`
- Mutant (one-line mistake, only in a temporary copy):
  `if os.path.exists(source_dir):`
- Smallest input that shows the difference: a source folder with one
  file `a.txt` containing `hello`.
  - Original: `dst/a.txt` is created with `hello` and prints `Backup completed successfully!`.
  - Mutant: prints `Source directory ... does not exist.` and copies nothing.
- Named assertion: `test_ordinary_file_is_copied` fails on the mutant
  with `AssertionError: False is not true : a.txt was not copied`.
  It fails for a real reason: the file is missing, not a crash.
- The final `Script.py` has no mutant and no test-only code.

## Fixtures (written before running)
| Case | Input | Source line | Expected |
|---|---|---|---|
| Load | the file itself | 34-36 | loads with no error |
| Smallest | empty `src` folder | 8, 13, 23 | `dst` created and empty, prints done message, returns `None` |
| Ordinary | `src/a.txt` = `hello` | 16-21 | `dst/a.txt` = `hello`, source unchanged, prints done message |
| Missing source | `src` does not exist | 8-10 | prints `Source directory '<src>' does not exist.`, no `dst` |

## Observation (not changed, out of scope)
Files in **sub-folders** are not backed up. Line 21 copies to
`dst/sub/b.txt` but nothing creates `dst/sub`, so the error is caught
and printed: `An error occurred during backup: [Errno 2] ...`.

## How to run
```
python3 work/R29-T030/check.py
```
Exits non-zero if a test fails on the real file, or if the mutant is
not caught. Results: `work/R29-T030/results.txt`.

## Tool versions
Python 3.14.6, unittest (standard library). No extra packages.

Note: remove `work/R29-T030/` before any upstream PR.
