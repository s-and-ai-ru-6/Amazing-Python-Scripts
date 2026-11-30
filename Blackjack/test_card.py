"""
Boundary tests for Card in blackjack.py.

What Card does (source lines):
  - line 10-14: Card(suit, rank) only stores suit and rank.
    It checks nothing, so any value is accepted.
  - line 16-17: str(card) == rank + ' of ' + suit.
  - line 22-24: the supported domain, from Deck:
        suits = ('Hearts', 'Diamonds', 'Spades', 'Clubs')
        ranks = ('Two', ..., 'Ace')                 -> 4 x 13 = 52 cards
  - line 48-49: Hand.values gives each rank's score (Two=2 ... Ace=11).
  - line 58: Hand.add_card does Hand.values[card.rank], so a rank
    outside line 23-24 raises KeyError there (dict lookup).

Boundaries:
  - first valid: ('Hearts', 'Two'), last valid: ('Clubs', 'Ace')
  - just outside: rank 'One' (below 'Two'), rank 'Joker' (above 'Ace'),
    rank 'ace' (wrong case). Card still builds and prints them
    (no rule in lines 12-14), but Hand cannot score them (line 58).

The module runs a game at import (line 162-222). The loader answers
input() (bet 1, stand, do not play again), fixes the random seed, and
hides the printed output.

Expected values were written by hand before running.
"""

import builtins
import importlib.util
import io
import os
import random
import unittest
from contextlib import redirect_stdout
from unittest import mock

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                      "blackjack.py")

SUITS = ('Hearts', 'Diamonds', 'Spades', 'Clubs')               # line 22
RANKS = ('Two', 'Three', 'Four', 'Five', 'Six', 'Seven',         # line 23
         'Eight', 'Nine', 'Ten', 'Jack', 'Queen', 'King', 'Ace')  # line 24
# Hand-written scores (line 48-49), in the same order as RANKS.
SCORES = (2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 10, 10, 11)


def _answer(prompt=""):
    if "bet" in prompt:
        return "1"
    if "hit or stand" in prompt:
        return "s"
    if "play again" in prompt:
        return "n"
    raise AssertionError("unexpected prompt: %r" % prompt)


def load_module():
    spec = importlib.util.spec_from_file_location("blackjack", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    state = random.getstate()
    random.seed(32)
    try:
        with mock.patch.object(builtins, "input", _answer), \
                redirect_stdout(io.StringIO()):
            spec.loader.exec_module(module)
    finally:
        random.setstate(state)
    return module


class CardBoundaryTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.mod = load_module()

    def _score(self, card):
        hand = self.mod.Hand()
        hand.add_card(card)
        return hand.value

    # ---- smallest valid input: the first suit and first rank ----
    def test_first_boundary_two_of_hearts(self):
        card = self.mod.Card('Hearts', 'Two')
        self.assertEqual(card.suit, 'Hearts')                  # line 13
        self.assertEqual(card.rank, 'Two')                     # line 14
        self.assertEqual(str(card), 'Two of Hearts')           # line 17
        self.assertEqual(self._score(card), 2)                 # line 48

    # ---- last valid boundary: last suit and last rank ----
    def test_last_boundary_ace_of_clubs(self):
        card = self.mod.Card('Clubs', 'Ace')
        self.assertEqual(str(card), 'Ace of Clubs')
        self.assertEqual(self._score(card), 11)                # line 49

    # ---- ordinary interior input ----
    def test_ordinary_seven_of_spades(self):
        card = self.mod.Card('Spades', 'Seven')
        self.assertEqual(str(card), 'Seven of Spades')
        self.assertEqual(self._score(card), 7)

    # ---- the whole supported domain: 52 cards ----
    def test_domain_matches_deck_exactly(self):
        self.assertEqual(self.mod.Deck.suits, SUITS)           # line 22
        self.assertEqual(self.mod.Deck.ranks, RANKS)           # line 23-24
        deck = self.mod.Deck()
        self.assertEqual(len(deck.deck), 52)
        self.assertEqual(str(deck.deck[0]), 'Two of Hearts')
        self.assertEqual(str(deck.deck[-1]), 'Ace of Clubs')

    def test_every_supported_card(self):
        for suit in SUITS:
            for rank, score in zip(RANKS, SCORES):
                card = self.mod.Card(suit, rank)
                self.assertEqual(str(card), rank + ' of ' + suit)
                self.assertEqual(self._score(card), score)

    # ---- just outside the domain: Card accepts, Hand cannot score ----
    def test_outside_ranks_are_stored_but_not_scored(self):
        for rank in ('One', 'Joker', 'ace'):
            card = self.mod.Card('Hearts', rank)
            self.assertEqual(card.rank, rank)          # no check, line 14
            self.assertEqual(str(card), rank + ' of Hearts')
            hand = self.mod.Hand()
            with self.assertRaises(KeyError):          # line 58 lookup
                hand.add_card(card)
            # the hand is still usable after the failed add
            hand.cards.clear()
            hand.value = 0
            hand.add_card(self.mod.Card('Hearts', 'Two'))
            self.assertEqual(hand.value, 2)

    def test_outside_suit_is_not_checked(self):
        card = self.mod.Card('Stars', 'Ten')       # suit never looked up
        self.assertEqual(str(card), 'Ten of Stars')
        self.assertEqual(self._score(card), 10)


if __name__ == "__main__":
    unittest.main()
