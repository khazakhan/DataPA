#!/usr/bin/env bash
# DAY-24 in the local terminal (same tables as in chat).
#   bash day24.sh                       today's table (lists + results so far)
#   bash day24.sh 2026-12-03            that day's table
#   bash day24.sh score 2026-12-03 "set 3: 74"   record result(s) (one set, some, or 24 in order), show + send,
#                                       then asks "Switch to Team A? (y/n)": y = Team A table, shown + sent
#   bash day24.sh site [DAY]            read the 17 site sets (dpbossss.com) for DAY, show + send, then Team A y/n
#   bash day24.sh teamA [DAY]           Team A table (shown + sent)
#   bash day24.sh tally                 passes per day so far (live and Team A)
#   bash day24.sh allmail [DAY]         ALL emails now with ONE command (same as sendnow): ONE MEN ARMY, MAIN, 🎯 KK-OC4x4RGUN,
#                                       🎴 KK-PANNA, 🔫 4 GUN BULLETS, 🌼 ALL LISTS - for the finished DAY (default yesterday); data check first
#   bash day24.sh confirm DAY "set 13: 35, set 24: 56"   a result missing on the chart: save the LIVE result you read (app / live box)
#   bash day24.sh check [DAY]           data check only (results v sites, live headers) - sends nothing
#   bash day24.sh tally-panna           KK-PANNA live tally from the saved panel pages (no site visit)
#   bash day24.sh timers                show every DAY-24 timer (next run / last run)
#   (full guide: DAY24_GUIDE.md)
#   bash day24.sh send [DAY]            send the live table again (settings: ~/.config/day24/send.env)
cd "$(dirname "$0")"
teamA() { python3 tools/day24.py showA "$1" && python3 tools/day24_send.py "$1" --teamA; }
case "$1" in
  score) python3 tools/day24.py score "$2" "$3" && python3 tools/day24_send.py "$2" || exit 1
         read -r -p "Switch to Team A? (y/n) " ans; case "$ans" in [Yy]*) teamA "$2" ;; esac ;;
  teamA) teamA "$2" ;;
  site) python3 tools/day24.py site "$2" && python3 tools/day24_send.py "$2"
        read -r -p "Switch to Team A? (y/n) " ans; case "$ans" in [Yy]*) teamA "$2" ;; esac ;;
  tally) python3 tools/day24.py tally ;;
  sendnow|allmail) python3 tools/day24.py sendnow $2 ;;
  confirm) python3 tools/day24.py confirm "$2" "$3" ;;
  check) python3 tools/day24.py check "$2" ;;
  tally-panna) python3 tools/panna_tally.py score ;;
  help|-h|--help) grep "^#  " "$0" | sed "s/^#//" ;;
  timers) systemctl --user list-timers --all | grep -E "NEXT|day24" ;;
  send) python3 tools/day24_send.py "$2" ;;
  "") python3 tools/day24.py show ;;
  *) python3 tools/day24.py show "$1" ;;
esac
