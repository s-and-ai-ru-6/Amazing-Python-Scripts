# R29-T060 check evidence

- Command: `python3 work/R29-T060/check.py`
- Runtime: Python 3.9.6
- Result: 3 tests passed; MoviePy is replaced with a local fake.
- Smallest fixture: `-v sample.mp4 -p audio.mp3`; actual calls matched expected `VideoFileClip(sample.mp4)` then `write_audiofile(audio.mp3)`.
- Ordinary fixture: `-v media/lecture.mp4 -p exports/lecture.wav`; actual calls matched expected source and destination paths.
- Mutation: changed the `write_audiofile` argument from `args['path']` to `args['videoFile']`; the same output-path assertion failed as expected. The mutant exists only in a temporary directory and is not part of the final source.
- Source contract: CLI arguments are declared in `video_to_audio.py` lines 7-10 and output path is passed at line 16.
