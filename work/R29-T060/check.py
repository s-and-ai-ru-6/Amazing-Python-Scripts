"""Checks the CLI conversion destination and demonstrates mutation detection."""
import argparse
import contextlib
import io
import runpy
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch


SOURCE = Path("Video-To-Audio(CLI-Ver)/video_to_audio.py")
EXPECTED_SMALL = ("sample.mp4", "audio.mp3")
EXPECTED_ORDINARY = ("media/lecture.mp4", "exports/lecture.wav")


def run_conversion(source_path, video_path, audio_path):
    calls = []

    class FakeAudio:
        def write_audiofile(self, path):
            calls.append(("write_audiofile", path))

    class FakeClip:
        audio = FakeAudio()

    def video_file_clip(path):
        calls.append(("VideoFileClip", path))
        return FakeClip()

    moviepy = types.ModuleType("moviepy")
    editor = types.ModuleType("moviepy.editor")
    editor.VideoFileClip = video_file_clip
    moviepy.editor = editor
    stdout = io.StringIO()
    with patch.dict(sys.modules, {"moviepy": moviepy, "moviepy.editor": editor}), \
            patch.object(sys, "argv", [str(source_path), "-v", video_path, "-p", audio_path]), \
            contextlib.redirect_stdout(stdout):
        runpy.run_path(str(source_path), run_name="video_to_audio_check")
    return calls, stdout.getvalue()


def assert_output_path(test_case, source_path, video_path, expected_audio_path):
    # The public CLI contract is established at video_to_audio.py:11-16:
    # -v is the source; -p is the requested destination passed to write_audiofile.
    calls, output = run_conversion(source_path, video_path, expected_audio_path)
    test_case.assertEqual(calls, [
        ("VideoFileClip", video_path),
        ("write_audiofile", expected_audio_path),
    ])
    test_case.assertEqual(output, "")


class VideoToAudioMutationTests(unittest.TestCase):
    def test_smallest_valid_paths(self):
        assert_output_path(self, SOURCE, *EXPECTED_SMALL)

    def test_ordinary_paths(self):
        assert_output_path(self, SOURCE, *EXPECTED_ORDINARY)

    def test_same_assertion_rejects_wrong_output_argument_mutant(self):
        original = SOURCE.read_text()
        correct = 'write_audiofile(r"{}".format(args[\'path\']))'
        mutated = 'write_audiofile(r"{}".format(args[\'videoFile\']))'
        self.assertIn(correct, original)
        mutant_source = original.replace(correct, mutated, 1)
        self.assertNotEqual(mutant_source, original)

        with tempfile.TemporaryDirectory() as temp_dir:
            mutant_path = Path(temp_dir) / SOURCE.name
            mutant_path.write_text(mutant_source)
            # The same assertion used against the original must fail when the
            # destination is mistakenly replaced by the input video path.
            with self.assertRaises(AssertionError):
                assert_output_path(
                    self, mutant_path, *EXPECTED_ORDINARY
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
