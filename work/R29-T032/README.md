# R29-T032: Supported boundaries of `Card`

File: `Blackjack/blackjack.py`, class `Card` at line 10.

## What `Card` does
- Inputs: `suit`, `rank` (line 12). It only stores them (line 13-14)
  and checks nothing.
- `str(card)` returns `rank + ' of ' + suit` (line 17).
- No external dependencies. The module itself runs a game at import
  (line 162-222), so the tests mock `input()`, fix `random`, and hide
  the output.

## Boundary table
Source contract: `Deck.suits` (line 22), `Deck.ranks` (line 23-24),
`Hand.values` (line 48-49), `Hand.add_card` lookup (line 58).

| Group | Input | Expected | Source |
|---|---|---|---|
| Valid boundary (smallest) | `Card('Hearts', 'Two')` | `"Two of Hearts"`, score 2 | 17, 22-23, 48 |
| Valid boundary (last) | `Card('Clubs', 'Ace')` | `"Ace of Clubs"`, score 11 | 17, 22-24, 49 |
| Valid interior (ordinary) | `Card('Spades', 'Seven')` | `"Seven of Spades"`, score 7 | 17, 48 |
| Whole domain | all 4 x 13 = 52 cards | each `rank of suit`, scores 2..10,10,10,10,11 | 22-24, 48-49 |
| Just below `Two` | rank `'One'` | Card is made and prints; `Hand.add_card` raises `KeyError` | 14, 58 |
| Just above `Ace` | rank `'Joker'` | same as above | 14, 58 |
| Wrong case | rank `'ace'` | same as above | 14, 58 |
| Unknown suit | `Card('Stars', 'Ten')` | prints `"Ten of Stars"`, score 10 (suit is never checked) | 13, 17, 58 |

- `KeyError` is not a new rule. It is the normal result of the dict
  lookup at line 58. No new checks were added to `Card`.
- After a failed `add_card`, the hand still works (tested).

## Code change
Only a docstring on `Card` that writes down the supported values.
No behavior changed.

## How to run
```
python3 work/R29-T032/check.py
```
7 tests. Exits non-zero if any test fails.
Results: `work/R29-T032/results.txt`.

## Tool versions
Python 3.14.6, unittest (standard library). No extra packages.

Note: remove `work/R29-T032/` before any upstream PR.
