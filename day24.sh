#!/usr/bin/env bash
# DAY-24 in the local terminal (same tables as in chat).
#   bash day24.sh                       today's table (lists + results so far)
#   bash day24.sh 2026-12-03            that day's table
#   bash day24.sh score 2026-12-03 "79 09 74 ... (24 results, Set 01 first, ** = no result)"
#   bash day24.sh tally                 passes per day so far
#   bash day24.sh send [DAY]            send the table to WhatsApp + email (settings: ~/.config/day24/send.env)
#   (score also sends the updated table)
cd "$(dirname "$0")"
case "$1" in
  score) python3 tools/day24.py score "$2" "$3" && python3 tools/day24_send.py "$2" ;;
  tally) cat day24/tracker.md ;;
  send) python3 tools/day24_send.py "$2" ;;
  "") python3 tools/day24.py show ;;
  *) python3 tools/day24.py show "$1" ;;
esac
