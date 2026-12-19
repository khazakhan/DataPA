# PANNA within-digit routes

| method (tune / FINAL) | top 1 (chance 4.5%) | top 2 (9.1%) | top 3 (13.6%) | top 5 (22.7%) |
|---|---|---|---|---|
| chance (random order) | 4.6 / **4.7** | 9.1 / **9.6** | 13.6 / **13.7** | 23.0 / **22.4** |
| BAR: most common pannas overall (learn part) | 6.8 / **6.8** | 13.5 / **13.4** | 19.7 / **19.7** | 32.7 / **32.8** |
| set's own frequency so far | 6.5 / **6.3** | 13.3 / **12.7** | 19.7 / **19.6** | 32.6 / **32.2** |
| own last 200 | 6.0 / **6.3** | 12.1 / **12.6** | 18.1 / **18.2** | 30.2 / **30.2** |
| type only (single > double > triple) | 6.3 / **6.3** | 12.7 / **13.1** | 18.8 / **19.5** | 31.6 / **31.7** |
| ML gradient boosting (20 features) | 6.9 / **7.1** | 13.8 / **13.9** | 20.3 / **20.5** | 33.6 / **33.6** |
(boosting 55s)
| ML logistic formula (20 features) | 6.9 / **7.1** | 13.2 / **13.6** | 20.0 / **20.2** | 33.2 / **32.8** |
| ML ensemble (logistic + boosting) | 6.9 / **7.1** | 13.6 / **13.8** | 20.3 / **20.4** | 33.5 / **33.3** |
| CONTROL: boosting on shuffled answers | 6.7 / **6.7** | 13.1 / **12.9** | 19.4 / **19.6** | 31.5 / **31.2** |

logistic weights: type_triple -0.510, type_single +0.200, g_freq +0.178, rk_g -0.082, other_side_freq +0.026, gap_any +0.025, eq_last_other -0.024, own_all +0.021, share_last_other +0.017, own_50 -0.013, type_double +0.013, wk_same -0.011
