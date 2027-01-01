# DAY-24 guide – what runs by itself, and the commands (updated 2026-12-20)

Everything runs **on this laptop** (systemd user timers + Gmail). Nothing runs in the cloud.
Folder: `cd ~/DataScinceAnal`

## 1. What runs by itself

| When | Job | What it does |
|---|---|---|
| 1:00 AM, then every hour 02–23 until mailed | `day24-final3.timer` | reads the sites once, **checks every result** (results = sites, every "after" = chart latest), closes the day, makes the next lists + 🎯 OC 4x4 grid, then sends: MAIN → 🎯 KK-OC4x4RGUN → 🎴 KK-PANNA → 🔫 4 GUN BULLETS → 🌼 ALL LISTS (+ ONE MEN ARMY) |
| 14:40 onward (Maharani times) | `day24-maharani.timer` | 👑 Maharani Day / Night mid-day emails: UPDATED 4x4 grid + its pannas |
| Sunday 12:30 | `day24-panna.timer` | 🎴 KK-PANNA live tally: downloads the 24 panel pages once and scores |
| 1st of month 11:00 | `day24-oc44retrain.timer` | 🎯 OC 4x4 retrain from our local charts; if anything fails, the previous model is put back |

A timer missed while the laptop was off runs as soon as it wakes. Timers keep running when you are logged out.
**What stops them:** the laptop switched off, or no internet.
**Lid closed:** set up 2026-12-20 (`sudo bash ~/.config/day24/lid_setup.sh`, laptop-only, not in git; lid-closed mail test passed): the laptop keeps running with the lid closed **on the charger**, and **on battery** it wakes itself 1 minute before each job and sleeps again when the job is done. Test: `bash ~/.config/day24/lidtest.sh`.

## 2. A set's result is missing on the chart

The check fills it from the **live result of that day**, only when it is safe:

1. **sattamatkaji sets (01 03 07 10 16 22):** the page's LIVE UPDATES box.
2. **dpboss sets:** the result at the top of the same chart page (`NAME • 259-68-189`) – the page already read, never an extra visit.
3. Safety guards (all must hold): the market name on the box/header = that page's own market; a full result (not a half like `140-5`); both pannas valid and the jodi = their digit sums; after that day's close time and at least 1 hour before the next open; not the same as the last posted result (an old result still showing).
4. Still missing → **⚠️ DAY-24 CHECK NEEDED** email and the emails are HELD (checked again every hour until 23:00).
   Then read the live result yourself (app / live box) and save it:

```
bash day24.sh confirm 2026-12-20 "set 13: 35"
bash day24.sh allmail 2026-12-20
```

`confirm` counts only while the site still shows nothing for that day; if the site later shows a different number, the check fails and warns you.

## 3. Warning emails (any stop, at once)

| Subject | When |
|---|---|
| ⚠️ DAY-24 CHECK NEEDED | a result could not be confirmed, a site not read, emails HELD, an email not sent after 3 tries, the OC 4x4 / GET16 list not made |
| ⚠️ DAY-24 STOPPED | any timer job crashed or ended with an error (with the last log lines and the command to run it again by hand) |

Each warning is mailed once per distinct problem.

## 4. Commands

| Command | What it does |
|---|---|
| `bash day24.sh allmail [DAY]` | **ALL emails with ONE command** (same as `sendnow`): ONE MEN ARMY, MAIN, 🎯 KK-OC4x4RGUN, 🎴 KK-PANNA, 🔫 4 GUN BULLETS, 🌼 ALL LISTS for the finished DAY (default yesterday). Runs the data check first; if it fails, nothing is sent and it says why |
| `DAY24_FORCE=1 bash day24.sh allmail DAY` | send even though the check failed (only after you checked the sites yourself) |
| `bash day24.sh check [DAY]` | data check only – sends nothing |
| `bash day24.sh confirm DAY "set NN: RR, set MM: RR"` | save a live result you read yourself (see 2) |
| `bash day24.sh score DAY "set 3: 74"` | record a result directly into the chart (non-site sets / corrections) |
| `bash day24.sh` / `bash day24.sh DAY` | the day's table |
| `bash day24.sh tally` | passes per day so far, with live % of sets scored and the 7-day live % (read these, not the raw count: Sundays have 14 sets; daily swings are normal luck, 846-day test 26 Dec 2026) |
| `bash day24.sh tally-panna` | KK-PANNA live tally (saved panel pages, no site visit) |
| `bash day24.sh timers` | every DAY-24 timer: next run / last run |
| `python3 tools/oc44_mail.py DAY --dry` / `python3 tools/panna_mail.py DAY --dry` | build one email without sending (preview in `~/.cache/`) |
| `python3 tools/failmail.py test` | send a test ⚠️ STOPPED email |

Logs: `day24/watch.log` (1 AM run), `day24/maharani_mid.log`, `day24/panna_tally.log`, `day24/oc44_retrain.log`, `journalctl --user -u day24-final3`.
Mail settings (password) only in `~/.config/day24/send.env` – never in git.

## 5. COMPLETE command list (everything built since the start)

All from `cd ~/DataScinceAnal`. `[DAY]` = 2026-12-20 style; `--dry` = build only, send nothing.

### 5a. DAY-24 daily – `bash day24.sh …`
| Command | What it does |
|---|---|
| `bash day24.sh` / `bash day24.sh DAY` | the day's table (lists + results so far) |
| `bash day24.sh allmail [DAY]` (= `sendnow`) | **all 6 emails at once** after the data check |
| `bash day24.sh check [DAY]` | data check only |
| `bash day24.sh confirm DAY "set NN: RR"` | save a live result you read yourself |
| `bash day24.sh score DAY "set 3: 74"` | record result(s), show + send, then asks Team A y/n |
| `bash day24.sh site [DAY]` | read the 17 site sets for DAY, show + send, Team A y/n |
| `bash day24.sh teamA [DAY]` | Team A table (shown + sent) |
| `bash day24.sh tally` | passes per day (live and Team A) |
| `bash day24.sh tally-panna` | KK-PANNA live tally |
| `bash day24.sh send [DAY]` | send the live table again |
| `bash day24.sh timers` / `help` | timers next/last run / this command list |

### 5b. DAY-24 engine – `python3 tools/day24.py …`
| Command | What it does |
|---|---|
| `status` | last 3 results of every set + whether today's lists exist |
| `add NN r1 r2 …` | catch-up: append missed results to set NN (no scoring) |
| `sync NN "…"` | line up set NN's chart with given results |
| `make [DAY]` | SUPREME-40 lists (+ OC 4x4, GET16, old list) for the next result of every set |
| `score DAY "01=23 02=45 …"` | score, append, update tracker, make next lists |
| `show [DAY]` / `showA [DAY]` | live table / Team A table |
| `site [DAY]` / `extra [DAY]` | read the site sets / the extra charts |
| `final3` | the 1 AM job by hand (what the timer runs) |
| `sendnow [DAY]` / `check [DAY]` / `confirm DAY "…"` | as in 5a |
| `ocfill` / `get16` / `oldfill [DAY]` | rebuild only the OPEN/CLOSE line / GET16 / old SUPREME-40 list in DAY's lists file |
| `tally` | passes per day |
| `watch` / `cron` | old 5-minute / hourly checks (timers OFF on purpose) |

### 5c. Each email by itself
| Command | Email |
|---|---|
| `python3 tools/day24_allmail.py DAY [--dry]` | MAIN (all-in-one) |
| `python3 tools/oma_mail.py DAY [--dry]` | ONE MEN ARMY (`oma_mail.py train` = retrain its model) |
| `python3 tools/g3_mail.py LISTDAY [--dry]` | **switched OFF 20 Dec (user; DEEP SUPREME-40 = main list) - still runs by hand.** 🛡️ KK-G1G2G3: G1-16 / G2-16 / G3-16 (GET ranks 1-16 / 17-32 / 33-48, 48 numbers, no repeats; above the 40 cap by the user's choice) + G1/G2/G3 OPEN and CLOSE PANNA lines (all 10 digits once: 4 / 4 / 2, 3 most common pannas each); live tally from the 21 Dec lists |
| `python3 tools/oc44_mail.py LISTDAY [--dry]` | 🎯 KK-OC4x4RGUN (switched off and back ON 20 Dec by the user), now with 🤝 COMBO: each card shows the grid plus the green "+ GET16" numbers (about 28 in all); green-edged grid numbers are in GET16 too; COMBO live tally from the 21 Dec lists |
| `python3 tools/panna_mail.py LISTDAY [--dry]` | 🎴 KK-PANNA |
| `python3 tools/gaps_mail.py LISTDAY [--dry]` | 🔫 4 GUN BULLETS (GAPS-SUPREME-40) |
| `python3 tools/mp_seq_mail.py LISTDAY [--dry]` | 🌼 ALL LISTS (MANGALPUSHPA + Sets 01-24) |
| `python3 tools/shubho_mail.py LISTDAY [--dry]` | 🌅 SHUBHODAYAM-MANGALAM: 15 mangalgames charts – 40 numbers (Team A) + 🎯 OC 4x4 + 🎴 PANNA 12+12, with yesterday's PASS ✅ / FAIL ❌ result list and live tally (nightly after the main mail chain; off: add 'shubho' to MAILS_OFF) |
| `python3 tools/kim_mail.py LISTDAY [--dry]` | 🪔 KUBER-INDRA-MAYA: 9 khatri555 charts – 40 numbers (SUPREME-40, tested 51.4% v 40%) + 🎯 OC 4x4 (24-set model, 19.1% v 16%) + 🎴 PANNA 12+12 (7.5/7.1% v 5.45%), PASS ✅ / FAIL ❌ result list + live tally; nightly after SHUBHODAYAM (off: add 'kim' to MAILS_OFF); test spl/kim_test.md (26 Dec 2026) |
| `python3 tools/edroc_mail.py LISTDAY [--dry]` | 🏅 EDRPASS OC4x4 ALL 20 SETS: OPEN 4 × CLOSE 4 (16 numbers) for each EDRPASS 20 chart, Mangal OC model; PASS ✅ / FAIL ❌ list + live tally; nightly after KUBER-INDRA-MAYA (off: add 'edroc' to MAILS_OFF); fair test `python3 tools/edr_oc_test.py` → spl/edr_oc_test.md (31 Dec 2026) |
| `python3 tools/oc24_strong_test.py` | 24-set OC 4x4 heavy fair test (newest 150 TEST, 150 VAL, rest TRAIN; dpboss copies of the 24 sets left out) → spl/oc24_strong_test.md (1 Jan 2027) |
| `python3 tools/sagun_mail.py LISTDAY [--dry] [--refresh]` | 🌟 SAGUN mail (20 dpboss charts, OPEN 4 × CLOSE 4 + ⭐ STRONG + 🎯 SHOOTER); --refresh re-reads the 20 dpboss pages (line-up checked). Tests: `python3 tools/sagun_test.py`, `python3 tools/sagun_bulk.py` → spl/sagun_test.md |
| `python3 tools/mg_panel.py SLUG ...` | read mangalgames PANEL charts (pannas) into spl/charts/mgp_SLUG.json |
| `python3 tools/set_marks_study.py` | ⭐ STRONG / ⚠️ WEAK marks for Sets 01-24 (DEEP 40, OC 4x4, PANNA; fair, each set predicted by a model that never saw it, both halves) -> spl/set_marks.json + spl/set_marks.md; shown in MAIN, KK-OC4x4RGUN, KK-PANNA and ALL LISTS (tools/set_marks.py) |
| `python3 tools/oc44mg.py train` / `check` | 🎯 retrain the Mangal-trained OC 4x4 model for SHUBHODAYAM (tools/oc44mg_model.pkl; monthly with the OC retrain) / show next OPEN 4 x CLOSE 4 per chart |
| `cat spl/shubho.json` / `spl/shubho_test.md` | its current lists + live PASS/miss log / the fair test report |
| `python3 tools/maharani_mid.py [DAY] [--dry]` | 👑 Maharani mid-day emails (jodi chart late -> reads today's panel-chart row, same jodi; full result + line-up only, 24 Dec 2026) |
| `python3 tools/spl_mail.py DAY [--dry]` / `python3 tools/sptd_mail.py DAY` | SPL / TARA DP section |
| `python3 tools/day24_send.py [DAY] [--dry]` | live table email |
| `python3 tools/day24_final.py` / `day24_entry.py` / `day24_review.py DAY [--dry]` | older separate final / entry / review emails |
| `python3 tools/failmail.py test` | test ⚠️ STOPPED email |

LISTDAY = the day the lists are for (the day after the results day).

### 5d. OC 4x4 and panna
| Command | What it does |
|---|---|
| `python3 tools/oc44.py show [SET]` | next OPEN 4 / CLOSE 4 per set |
| `python3 tools/oc44.py fill DAY` | save the grid into day24/lists/DAY.json |
| `python3 tools/oc44.py train` | retrain the model (all history) |
| `sh tools/oc44_monthly.sh` | the monthly retrain with check + restore (what the timer runs) |
| `python3 tools/oc44_study.py build` / `test` | rebuild features / frozen test report |
| `python3 tools/panel_fetch.py fetch [SET …] [--force]` / `parse` | download panel pages once / parse + line-up check |
| `python3 tools/panna.py freq` / `show` | rebuild panna table (keep FROZEN during the tally) / show top 3 per digit |
| `python3 tools/panna_tally.py run` / `score` | download + score / score only |

### 5e. SPL, TARA DP, OPS-4
| Command | What it does |
|---|---|
| `python3 tools/spl_fetch.py dp` (or `ll`, `all`; add `--only-missing`) | fetch SPL charts |
| `python3 tools/spl_entry.py DAY [--results] [--dry]` | SPL picks / results |
| `python3 tools/sptd_daily.py [--fetch] [--train]` / `sptd_fetch.py tr` (or `p2`, `all`) | TARA DP daily / fetch |
| `python3 tools/ops4.py [DAY]` | OPS-4 operation queue |

### 5f. RRR rounds (series pages)
| Command | What it does |
|---|---|
| `tools/round.sh show rrr_datasets/af341.txt` | print the page, change nothing |
| `tools/round.sh af N RESULT` | one round: dataset + record + counters + next page |
| `python3 DataProcessing.py < rrr_datasets/X.txt` | same page directly |
| `python3 tools/chat_page.py rrr_datasets/X.txt` | the chat page only |
| `python3 tools/builder60.py …` / `python3 tools/record_round.py …` | BHARAT BUILDER 60 / record a round |
| `./run.sh` | old paste-in runner (type END to finish) |

### 5g. 24-set test and checks
| Command | What it does |
|---|---|
| `python3 tools/holdout_status.py` | 24-set test progress |
| `bash tools/resume_holdout.sh` | resume the 24-set test after a shutdown |
| `python3 tools/holdout7.py holdout_sets/set01.txt [K] [JOBS]` / `allrounds.py …` | walk-forward tests |
| `python3 tools/stars_check.py DAY …` | star checks for days |
| `python3 tools/f4_block_check.py` / `sharp_block_check.py` / `vote40_block_check.py` / `oc_grid_block_check.py NO NC` | block checks |
| `python3 tools/list_audit.py` | list audit |

### 5h. Laptop (not in git)
| Command | What it does |
|---|---|
| `sudo bash ~/.config/day24/lid_setup.sh` (`… undo`) | lid-closed setup (done 2026-12-20) / remove it |
| `bash ~/.config/day24/lidtest.sh` | wake + mail test with the lid closed |

### 5i. Studies (research only – each prints or writes its own test report in `spl/`)
`oc44_routes.py`, `oc44_routes2.py`, `panna_study.py`, `panna_routes.py`, `oc_deep_study.py`, `oc_mix_study.py`, `openclose_study.py`, `open_robust_study.py`,
`oma_oc_study.py`, `edrpass_test.py`, `edrpass_replay.py`, `spl_test.py`, `spl_model.py`, `sptd_test.py`, `sptd_miss_study.py`, `books_study.py`, `near1_study.py`,
`randomness_tests.py`, `single_pick_study.py`, `simple_rules.py`, `slot4_study.py`, `final4_combo_search.py`, `f4_*`, `fff40_*`, `final40_*`, `sup40_*`,
`supreme10_*`, `supreme40_*`, `sharp*`, `star*`, `guarantee_*`, `newset_*`, `follower_test.py`, `specialist24_test.py` (+ the `*_run.sh` wrappers that chain them).

## 6. What was built, from the start until now

| When (2026) | Built |
|---|---|
| Jul – Nov | RRR rounds (series A … AF): `DataProcessing.py` page, table 4, OCJP FINAL 4 / FINAL 8 / FINAL 10, ONE-MEN-ARMY, BOOSTER, BHARAT BUILDER 60, `tools/round.sh` |
| 27 Nov | 24-set FINAL 4 walk-forward test finished (4.26% v 4% chance, 54,709 rounds) |
| 2 Dec | DAY-24 tracker: SUPREME-40 for all 24 sets, daily passes |
| 4 – 8 Dec | SPL single prediction, TARA DP (SPTD), ONE MEN ARMY OPEN/CLOSE, OPS-4, 1 AM timer + one email |
| 10 – 11 Dec | ALL LISTS email (MANGALPUSHPA + Sets 01-24), 4 GUN BULLETS / GAPS email, ROBUST GET16, Maharani mid-day emails |
| 12 – 13 Dec | one dpboss visit per run (dpcache, mirrors), DEEP SUPREME-40 live |
| 15 – 18 Dec | VERIFY BEFORE ANY MAIL (held + hourly retries), site overrides, user-confirmed results, sattamatkaji LIVE UPDATES box |
| 19 Dec | 🎯 KK-OC4x4RGUN (OPEN 4 × CLOSE 4, 19.2% v 16.9% bar) + Maharani / Sridevi family rules |
| 20 Dec | 🎴 KK-PANNA (single panna red, double green, triple blue) + weekly live tally; Set 24 copied-stretch fix; monthly OC retrain; live result from dpboss headers; ⚠️ warning emails; `allmail` / `check` / `confirm`; lid-closed setup; this guide; 🤝 COMBO (OC 4x4 grid + GET16, about 28 numbers: 31.2 / 32.4 / 32.9% on 3 frozen stretches v SUPREME's own top-28 29.7 / 31.4 / 31.9%) added to KK-OC4x4RGUN; 🛡️ KK-G1G2G3 mail (G1-16 19.6%, G2-16 17.2%, G3-16 16.8%, all 48 about 53.6%, about 12 sets a day, NOT 24/24); evening: **DEEP SUPREME-40 = the main list**, KK-G1G2G3 mail switched OFF (KK-OC4x4RGUN off, then back ON the same evening) (`MAILS_OFF` in tools/day24.py; remove a key to switch one back on) |
| 22 Dec | 🌅 SHUBHODAYAM-MANGALAM – 15 mangalgames charts (Mangal Morning/Day/Night, Milan Morning, Madhyana, Subhodaya, Pushpa, Pushpa Day/Night, Mangal Bazar, Bahubali, Triveni Morning/Day, Mahalaxmi, Sitara Bazar), 40 numbers each from Team A. Fair test, newest 150 results of each chart held out: Team A 49.73% (1119 of 2250) v DEEP 46.27%, MANGALPUSHPA model 44.93%, frequency 42.05%, chance 40%. Own email nightly after ALL LISTS (also in `allmail`). Lucky Ank Starline left out (single digit). dpbosse.mobi used by hand for Set 24 on 21 Dec (`confirm`). |
| 22 Dec (later) | SHUBHODAYAM-MANGALAM gets 🎯 OC 4x4 (fair 19.29% v 16%, freq grid 16.93%) and 🎴 PANNA 12+12 from a Mangal panna table (open 9.83% / close 9.12% v 5.45%; spl/mg_panna_freq.json frozen), plus a daily RESULT LIST PASS/FAIL table (40 · OPEN digit · CLOSE digit · OC jodi · OPEN panna · CLOSE panna). Half results ('4' = open only) count as not out. |
| 23 Dec | 🌅 SHUBHODAYAM 40s, OC jodis and pannas shown in ascending order. 🎯 STRONG OC 4x4: Mangal-trained model (tools/oc44mg.py), picked on a validation window, then tested once on the newest 150 results per chart: 25.20% (z +11.9) v 19.38% old 24-set model, digit grids 16.6-17.1%, chance 16%; charts never seen 24.13%; pannas with new digits 12.0% / 10.2%. Live from the 24 Dec mail. Result list now matches results by date position (a late-filled old Madhyana cell had shifted the 22 Dec scoring: real result 78, fixed). |
| 23 Dec (later) | 🚀 SHUBHODAYAM booster search: same-day earlier charts, smaller/bigger boosting, tuning, recent-only, bagging - none held up (big boosting lost the final test 24.18 v 24.36%), live model unchanged. ⭐ STRONG / ⚠️ WEAK mark on every chart card (OC 4x4 jodi pass over 150 tested results: STRONG Madhyana, Mangal Day, Triveni Day, Subhodaya, Triveni Morning; WEAK Milan Morning, Mangal Bazar). |
| 23 Dec (evening) | ⭐ STRONG / ⚠️ WEAK marks for our 24 sets and MANGALPUSHPA (display only, lists unchanged). DEEP 40: STRONG 02, 07, 10 · WEAK 21. OC 4x4: STRONG 04, 10, 24 · WEAK 05, 12, 19, 21, 23. PANNA: STRONG 10, 16, 24. MANGALPUSHPA: STRONG Mangal Day. Halves agree best for OC (+0.76), then DEEP (+0.53), PANNA weakest (+0.37). |
| 30 Dec | 👑 Maharani sources: dpboss Maharani / Maharani Day pages served an OLD copy (about 5 weeks behind, line-up refused) and the sattamatkaji Maharani backup gave 404, so the 14:40 + 15:10 Set 13 mail waited. BACKUP for Sets 04, 13, 24 is now madhurresult.live panel charts (same site as Sets 07/10/16; latest results lined up with ours); the line-up check still guards every read (tools/day24.py BACKUP). |
| 31 Dec | 🏅 EDRPASS OC4x4 ALL 20 SETS: new nightly email. Fair test on the newest 150 results of each of the 20 charts (3,000, held out): Mangal OC model OPEN 47.9% / CLOSE 44.8% / both 21.6% (chance 40 / 40 / 16, z +8.3); 24-set model 19.7%, most-frequent digits 17.9-19.3%; models trained on dpboss charts and blends were not better. First mail sent by hand 31 Dec. |
| 1 Jan | ⭐ STRONG-10 box (first STRONG-4, grown to size 10 the same day on user request; size 10 held-out: Set 18 14.15%, Set 02 14.06% v 10%, the two strongest of 24 at size 10 too) in the main mail (tools/day24_allmail.py `_strong4_box`): Sets 18 + 02, top 10 of the DEEP ranking (rank100) for the next day, yesterday PASS/miss, live tally from 1 Jan 2027 + December record. Held-out size-4 test (54,709 results, chance 4%): Set 18 6.68% (z +6.6), Set 02 6.20% (z +6.2), both steady in older and newer halves; all sets 4.96%. About 1 pass in 15 days each - never a must-pass. |
| 1 Jan | ⭐ STRONG OC gold cards in KK-OC4x4RGUN for Sets 01 04 07 13 16 24 (user approved). Heavy test `python3 tools/oc24_strong_test.py` → spl/oc24_strong_test.md: 9 methods (Mangal model, +67 non-copy dpboss charts, +Mangal charts, blends) on 3,600 hidden rounds all tie with the live formula (19.5% v 16%), so the 4+4 digits are unchanged; these 6 sets were steadily stronger (20-24% newest 900 and hidden 300; bulk 5-window check 20.7% v 19.0%). Rates in spl/set_marks.json `oc_heavy`; the list is STRONG_OC6 in tools/gaps_mail.py. Display only. |
| 1 Jan | 🌟 SAGUN mail (tools/sagun_mail.py, model tools/sagun_model.pkl made by `python3 tools/sagun.py train`): OPEN 4 × CLOSE 4 for 20 dpboss charts in the user's order (Tara Mumbai Day + Night; Karnataka Night left out - only 10 results, on dpbosspre.com only), ⭐ STRONG Kamal Day / Mahadevi / Kamal Morning / Bombay Day, 🎯 SHOOTER = top OPEN × top CLOSE, PASS/FAIL list + live tally (spl/sagun_state.json). Tests spl/sagun_test.md: hidden newest 150 per chart 19.8% v 16%, 6-window bulk 20.1%, STRONG 22-26%, SHOOTER 1.39% v 1%. Nightly after EDRPASS OC4x4 (off: add 'sagun' to MAILS_OFF). |
