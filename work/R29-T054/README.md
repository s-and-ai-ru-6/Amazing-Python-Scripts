# R29-T054 — Invariant Tests for `Number-Guess-Game/numberguess.py`

Source: `Number-Guess-Game/numberguess.py` (lines 1–36).

## Verified Invariants

1. **Range bound (line 15):** For any valid digit `top_of_range >= 1`, `0 <= random_number <= top_of_range`.
2. **Guess/prompt accounting (lines 3, 16, 19–20, 36):** Each loop iteration prompts once and increments `guesses` by 1; completed games issue `1 + guesses` prompts and print `"You got it in <guesses> guesses"`.
3. **Directional hint soundness (lines 28–34):** Emits `"You were above the number!"` iff `guess > random_number`, `"You were below the number!"` iff `guess < random_number`, and `"You got it! "` on equality.
4. **Input rejection (lines 5–13):** Non-positive or non-digit `top_of_range` quits after the initial prompt.

## Verification

- Runs literal smallest/ordinary examples plus 120 seeded (`random.Random(2026054)`) bounded cases (`top_of_range` in `1..500`).
- Also verifies that breaking the invariant in a temporary copy (`guesses += 2`) fails the suite.

```
python3 work/R29-T054/check.py
```

Results saved in `work/R29-T054/results.txt`.
