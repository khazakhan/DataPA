# Two questions from the user, 13 Dec 2026 – fair checks on 54,709 rounds (sup40_oof.pkl)

## A second SUPREME-40 (ranks 41-80) / 80 numbers
| List | Pass |
|---|---|
| SUPREME 1-40 | 44.41% |
| SUPREME 41-80 | 39.37% |
| both, 80 numbers | 83.78% |
| missed by all 80 (ranks 81-100) | 16.22% (~4 sets a day) |

Choosing which 40 to send before the result (fair, walk-forward per set):
| Rule | Pass | sets/day |
|---|---|---|
| always 1-40 (now) | 44.41% | 10.7 |
| after a miss -> 41-80 | 41.38% | 9.9 |
| after 2 misses -> 41-80 | 42.58% | 10.2 |
| better of last 10 | 42.41% | 10.2 |
| better of last 30 | 42.72% | 10.3 |
Longest run of rounds missed by all 80 numbers in one set: 6.  80 numbers also breaks the 40 cap.

## Each set its own tuning
score = log SUPREME + a x own-set recent frequency (a, window chosen per set on its EARLY half):
LATE 44.62% -> 44.51% (-30 rounds); LAST YEAR 45.42% -> 45.64% (+16); 6 sets gain both halves, 5 lose both = noise.
Decision: one shared SUPREME-40 stays.
