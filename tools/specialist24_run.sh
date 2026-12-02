#!/usr/bin/env bash
# waits for the follower test, then runs the 24-chart specialist test once
cd /home/khazakhan/DataScinceAnal; N=$HOME/.cache/datascinceanal/new
[ -n "$1" ] && tail --pid="$1" -f /dev/null
[ -e $N/SPECIALIST_DONE ] && { echo already done; exit 0; }
python3 tools/specialist24_test.py $HOME/.cache/datascinceanal holdout_sets/specialist24_results.md && touch $N/SPECIALIST_DONE
git add holdout_sets/specialist24_results.md && git commit -qm "24-chart specialist test scored once on the last 20% of Sets 1-24 (rule written first)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q
echo "$(date +%T) SPECIALIST FINISHED"
