#!/usr/bin/env bash
# DAY-24 in the local terminal (same tables as in chat).
#   bash day24.sh                       today's table (lists + results so far)
#   bash day24.sh 2026-12-03            that day's table
#   bash day24.sh score 2026-12-03 "79 09 74 ... (24 results, Set 01 first, ** = no result)"
#   bash day24.sh tally                 passes per day so far
cd "$(dirname "$0")"
case "$1" in
  score) python3 tools/day24.py score "$2" "$3" ;;
  tally) cat day24/tracker.md ;;
  "") python3 tools/day24.py show ;;
  *) python3 tools/day24.py show "$1" ;;
esac
