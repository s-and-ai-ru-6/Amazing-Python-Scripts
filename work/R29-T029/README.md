# R29-T029: Measure the work done by `EazyDiner`

File: `EazyDiner-Scraper/restaurants.py`, class `EazyDiner` at line 6.

## What `EazyDiner` does
- Input: `location` string (line 17-18). Stored, never changed.
- `getRestaurants()` builds a URL (line 37-40), calls `requests.get`
  (line 42, network), parses HTML with BeautifulSoup (line 43),
  starts from `{"restaurants": []}` (line 45), loops over every
  `.restaurant` element (line 47-71), returns a JSON string (line 72-73).
- External dependencies: network (`requests`) and `bs4`. Both are faked
  in the tests, so no internet or extra packages are needed.

## Input size
`n` = number of `.restaurant` elements on the page.

## Complexity statement
- **Worst case (from the code):** the loop does exactly 5 `find()` calls
  and 1 `append` per restaurant, so it is O(n). `json.dumps` is linear
  in the output size, which is also O(n) for fixed-size fields.
- **Not included:** the network call and HTML parsing. Their cost depends
  on the page size and the bs4 library, not on this code.
- **Observed:** see `results.txt`. 10x more restaurants gives about 10x
  more time, and the `find()` count is exactly `5n` every time.

## Fixtures (written before running)
| Case | Input | Source line | Expected |
|---|---|---|---|
| Smallest | page with 0 restaurants, location `"Delhi NCR"` | 45, 72 | `'{"restaurants": []}'`, 0 find calls, URL ends `location=delhi-ncr` |
| Ordinary | 1 restaurant (`"  Cafe Lota  "`, `"North Indian,Cafe"`, `"₹1,200 "`) | 49-70 | name stripped, `"North Indian, Cafe"`, `"Rs. 1,200 for two"`, 5 find calls |
| Input kept | location `"Delhi, NCR"` | 18, 39 | `diner.location` is still `"Delhi, NCR"` |
| Regression | 3 restaurants | 48-62 | exactly 15 find calls |

## Experiment
- Sizes: n = 100, 1000, 10000. Seed 29. 5 repeats per size, new input
  each time.
- Output checked outside the timed part (count, first name, cuisine,
  `find` count = 5n).
- Median and range of time are reported. **No pass/fail depends on time.**

## How to run
```
python3 work/R29-T029/check.py
```
Exits non-zero if a test or a correctness check fails.
Results: `work/R29-T029/results.txt`.

## Tool versions
Python 3.14.6, unittest (standard library). requests and bs4 are faked.

Note: remove `work/R29-T029/` before any upstream PR.
