# OPEN -> CLOSE test (CLOSE picked after the OPEN digit is known)

Sets used: 24, last 300 results each. Early half = 3600 rounds, late half = 3600 rounds.

| Method | early top1 | early top3 | early top5 | **late top1** | **late top3** | **late top5** |
|---|---|---|---|---|---|---|
| A plain CLOSE freq (set) | 10.9% | 31.7% | 51.2% | 10.7% | 31.8% | 51.6% |
| B CLOSE freq after this OPEN (set) | 11.2% | 31.1% | 51.9% | 9.6% | 30.7% | 50.2% |
| C same, last 200 only | 10.1% | 31.1% | 51.1% | 10.5% | 29.1% | 48.3% |
| D CLOSE freq after this OPEN (all sets) | 10.7% | 32.4% | 52.6% | 11.2% | 31.4% | 51.6% |
| E CLOSE avoids last CLOSE | 11.3% | 32.5% | 51.7% | 11.1% | 32.9% | 53.1% |
| F CLOSE = last CLOSE ±1 / cut | 10.5% | 29.8% | 50.8% | 10.8% | 30.9% | 51.2% |
| G CLOSE = OPEN ±1 / cut / same | 9.8% | 29.3% | 50.2% | 9.7% | 30.0% | 50.0% |
| H CLOSE after last CLOSE (transition) | 10.8% | 30.8% | 50.5% | 11.5% | 32.2% | 51.7% |
| I B + D mix | 11.0% | 31.7% | 52.4% | 10.3% | 31.3% | 51.0% |
| *chance* | 10% | 30% | 50% | 10% | 30% | 50% |

Best on EARLY half: **D CLOSE freq after this OPEN (all sets)** -> LATE (fair): top1 11.2% (chance 10 ± 0.5), top3 31.4% (30 ± 0.8), top5 51.6% (50 ± 0.8).
