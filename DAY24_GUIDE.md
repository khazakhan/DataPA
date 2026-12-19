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
**Lid closed:** after the one-time setup (`sudo bash ~/.config/day24/lid_setup.sh`, laptop-only, not in git) the laptop keeps running with the lid closed **on the charger**, and **on battery** it wakes itself 1 minute before each job and sleeps again when the job is done. Test: `bash ~/.config/day24/lidtest.sh`.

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
| `bash day24.sh tally` | passes per day so far |
| `bash day24.sh tally-panna` | KK-PANNA live tally (saved panel pages, no site visit) |
| `bash day24.sh timers` | every DAY-24 timer: next run / last run |
| `python3 tools/oc44_mail.py DAY --dry` / `python3 tools/panna_mail.py DAY --dry` | build one email without sending (preview in `~/.cache/`) |
| `python3 tools/failmail.py test` | send a test ⚠️ STOPPED email |

Logs: `day24/watch.log` (1 AM run), `day24/maharani_mid.log`, `day24/panna_tally.log`, `day24/oc44_retrain.log`, `journalctl --user -u day24-final3`.
Mail settings (password) only in `~/.config/day24/send.env` – never in git.
