"""
Invariant / property tests for Number-Guess-Game/numberguess.py.

Source preconditions and invariants (line numbers in numberguess.py):
  - line 3: reads top_of_range via input("Type a number: ").
  - line 5-13: requires top_of_range.isdigit() and int(top_of_range) > 0;
    otherwise prints an error and calls quit().
  - line 15: random_number = random.randint(0, top_of_range), so
    0 <= random_number <= top_of_range.
  - line 16, 18-34: guesses starts at 0 and increments by 1 on every guess
    prompt (line 19-20), including non-digit guesses (line 24-26).
  - line 28-34: prints "You got it! " on ==, "You were above the number!" on >,
    and "You were below the number!" on <.
  - line 36: prints "You got it in <guesses> guesses"; total input() calls
    for a completed game == 1 + guesses.

Expected values for the literal examples were calculated by hand before running.
"""

import builtins
import importlib.util
import io
import os
import random
import unittest
from contextlib import redirect_stdout
from unittest import mock

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "numberguess.py")


class _QuitCalled(BaseException):
    """Sentinel raised by mocked quit() without killing the test runner."""


def run_game(inputs, seed=None, script_path=None):
    """Run numberguess.py in an isolated module with mocked input/quit/seed."""
    iterator = iter(inputs)
    prompts = []

    def fake_input(prompt=""):
        prompts.append(prompt)
        try:
            return next(iterator)
        except StopIteration as exc:
            raise AssertionError("Game asked for more input than expected") from exc

    def fake_quit(*_args):
        raise _QuitCalled()

    buf = io.StringIO()
    spec = importlib.util.spec_from_file_location(
        "numberguess_under_test", script_path or SCRIPT
    )
    module = importlib.util.module_from_spec(spec)
    rng_state = random.getstate()
    if seed is not None:
        random.seed(seed)
    quit_raised = False
    try:
        with mock.patch.object(builtins, "input", fake_input), mock.patch.object(
            builtins, "quit", fake_quit, create=True
        ), redirect_stdout(buf):
            try:
                spec.loader.exec_module(module)
            except _QuitCalled:
                quit_raised = True
    finally:
        random.setstate(rng_state)

    return module, buf.getvalue(), prompts, quit_raised


def run_adaptive_game(top_of_range, seed, script_path=None):
    """Play a complete game using binary search driven by the script's own hints."""
    low = 0
    high = top_of_range
    sent_guesses = []
    prompts = []
    last_len = [0]
    buf = io.StringIO()

    def fake_input(prompt=""):
        prompts.append(prompt)
        if len(prompts) == 1:
            return str(top_of_range)
        new_out = buf.getvalue()[last_len[0]:]
        last_len[0] = len(buf.getvalue())
        if "above the number" in new_out:
            high_bound = sent_guesses[-1] - 1
            nonlocal_state["high"] = high_bound
        elif "below the number" in new_out:
            low_bound = sent_guesses[-1] + 1
            nonlocal_state["low"] = low_bound
        mid = (nonlocal_state["low"] + nonlocal_state["high"]) // 2
        sent_guesses.append(mid)
        return str(mid)

    nonlocal_state = {"low": low, "high": high}

    spec = importlib.util.spec_from_file_location(
        "numberguess_under_test", script_path or SCRIPT
    )
    module = importlib.util.module_from_spec(spec)
    rng_state = random.getstate()
    random.seed(seed)
    try:
        with mock.patch.object(builtins, "input", fake_input), redirect_stdout(buf):
            spec.loader.exec_module(module)
    finally:
        random.setstate(rng_state)

    return module, buf.getvalue(), prompts, sent_guesses


class NumberGuessInvariantTests(unittest.TestCase):
    SCRIPT_PATH = SCRIPT

    def test_smallest_valid_input_literal(self):
        # Precondition: line 5 ("1".isdigit()) and line 8 (1 > 0) accept "1".
        # Under random.seed(1), Python's random.randint(0, 1) == 0.
        rng_state = random.getstate()
        random.seed(1)
        expected_target = random.randint(0, 1)
        random.setstate(rng_state)
        self.assertEqual(expected_target, 0)

        mod, out, prompts, quit_raised = run_game(
            ["1", "0"], seed=1, script_path=self.SCRIPT_PATH
        )
        self.assertFalse(quit_raised)
        self.assertEqual(mod.top_of_range, 1)
        self.assertEqual(mod.random_number, 0)
        self.assertEqual(mod.guesses, 1)
        self.assertEqual(prompts, ["Type a number: ", "Make a guess: "])
        self.assertEqual(out, "You got it! \nYou got it in 1 guesses\n")

    def test_ordinary_input_literal_hints_and_count(self):
        # Precondition: line 5/8 accept "10"; line 15 picks target in [0, 10].
        # Under random.seed(54), random.randint(0, 10) == 2.
        mod, out, prompts, quit_raised = run_game(
            ["10", "7", "1", "abc", "2"], seed=54, script_path=self.SCRIPT_PATH
        )
        self.assertFalse(quit_raised)
        self.assertEqual(mod.top_of_range, 10)
        self.assertEqual(mod.random_number, 2)
        self.assertEqual(mod.guesses, 4)
        self.assertEqual(len(prompts), 5)  # 1 range prompt + 4 guess prompts
        self.assertEqual(
            out,
            "You were above the number!\n"
            "You were below the number!\n"
            "Please type a number\n"
            "You got it! \n"
            "You got it in 4 guesses\n",
        )

    def test_invalid_top_of_range_quits_before_guessing(self):
        # Precondition: line 8 (top_of_range <= 0) and line 11-13 (non-digit) quit
        for raw, expected_msg in [
            ("0", "Please type a number larger than 0 next time. \n"),
            ("-5", "Please type a number next time. \n"),
            ("hello", "Please type a number next time. \n"),
        ]:
            with self.subTest(raw=raw):
                _, out, prompts, quit_raised = run_game(
                    [raw], seed=54, script_path=self.SCRIPT_PATH
                )
                self.assertTrue(quit_raised)
                self.assertEqual(prompts, ["Type a number: "])
                self.assertEqual(out, expected_msg)

    def test_120_seeded_property_cases_hold_invariants(self):
        # Fixed-seed bounded domain: top_of_range in [1, 500], 120 trials
        gen = random.Random(2026054)
        for case_idx in range(120):
            top = 1 if case_idx == 0 else gen.randint(1, 500)
            case_seed = gen.randint(0, 100000)
            with self.subTest(case=case_idx, top=top, seed=case_seed):
                mod, out, prompts, guesses = run_adaptive_game(
                    top, seed=case_seed, script_path=self.SCRIPT_PATH
                )
                lines = out.strip().splitlines()
                # Invariant 1 (line 15): target within [0, top]
                self.assertGreaterEqual(mod.random_number, 0)
                self.assertLessEqual(mod.random_number, top)
                # Invariant 2 (lines 16, 19, 20, 36): exact guess & prompt counts
                self.assertEqual(mod.guesses, len(guesses))
                self.assertEqual(len(prompts), 1 + mod.guesses)
                self.assertEqual(guesses[-1], mod.random_number)
                self.assertEqual(lines[-2], "You got it! ")
                self.assertEqual(lines[-1], f"You got it in {mod.guesses} guesses")
                # Invariant 3 (lines 31-34): hints match comparison for every miss
                for g, hint in zip(guesses[:-1], lines[:-2]):
                    if g > mod.random_number:
                        self.assertEqual(hint, "You were above the number!")
                    else:
                        self.assertLess(g, mod.random_number)
                        self.assertEqual(hint, "You were below the number!")


if __name__ == "__main__":
    unittest.main(verbosity=2)
