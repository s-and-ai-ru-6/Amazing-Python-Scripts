"""Focused GUI-free failure-path check for ColorGuess.start_game.

At time_left == 0, start_game reaches change_color's documented guard and
produces no UI changes (an absent result, not an exception). The same callback
must still process an ordinary active round afterward.
"""
import runpy
import sys
import types
import unittest
from unittest.mock import patch


class FakeWidget:
    def __init__(self, value=""):
        self.value = value
        self.events = []
        self.configured = {}

    def title(self, value):
        self.events.append(("title", value))

    def geometry(self, value):
        self.events.append(("geometry", value))

    def pack(self):
        self.events.append(("pack",))

    def bind(self, *args):
        self.events.append(("bind",) + args)

    def mainloop(self):
        self.events.append(("mainloop",))

    def focus_set(self):
        self.events.append(("focus_set",))

    def get(self):
        return self.value

    def delete(self, *args):
        self.events.append(("delete",) + args)
        self.value = ""

    def config(self, **kwargs):
        self.configured.update(kwargs)
        self.events.append(("config", kwargs))


class FakeTk(types.ModuleType):
    END = "end"

    def __init__(self):
        super().__init__("tkinter")
        self.root = FakeWidget()
        self.widgets = []

    def Tk(self):
        return self.root

    def Label(self, *args, **kwargs):
        widget = FakeWidget()
        self.widgets.append(widget)
        return widget

    def Entry(self, *args, **kwargs):
        widget = FakeWidget()
        self.widgets.append(widget)
        return widget


def load_game():
    fake_tk = FakeTk()
    with patch.dict(sys.modules, {"tkinter": fake_tk}):
        namespace = runpy.run_path("Color Guess-GUI/Color_guess.py")
    return namespace["start_game"].__globals__, fake_tk


class StartGameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.game, cls.tk = load_game()

    def test_empty_result_then_ordinary_round_succeeds(self):
        game = self.game
        # Source precondition: start_game calls change_color; change_color's
        # `if time_left > 0` guard is the empty-result branch (lines 10-20).
        game["time_left"] = 0
        before_score = game["score"]
        entry = game["e"]
        label = game["label"]
        score_label = game["scoreLabel"]
        entry.value = "Red"
        entry.events.clear()
        label.events.clear()
        score_label.events.clear()

        result = game["start_game"](None)

        self.assertIsNone(result)
        self.assertEqual(game["score"], before_score)
        self.assertEqual(entry.events, [])
        self.assertEqual(label.events, [])
        self.assertEqual(score_label.events, [])
        self.assertEqual(entry.value, "Red")

        # Ordinary valid event after the absent-result case. At time_left=1,
        # entering "White" matches colors_name[1] before the random shuffle.
        game["time_left"] = 1
        entry.value = "White"
        entry.events.clear()
        result = game["start_game"](object())

        self.assertIsNone(result)
        self.assertEqual(game["score"], before_score + 1)
        self.assertEqual(entry.value, "")
        self.assertIn(("focus_set",), entry.events)
        self.assertTrue(any(event[0] == "config" for event in label.events))
        self.assertTrue(any(event[0] == "config" for event in score_label.events))


if __name__ == "__main__":
    unittest.main(verbosity=2)
