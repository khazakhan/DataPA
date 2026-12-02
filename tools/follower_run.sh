#!/usr/bin/env bash
# waits for the main final step, then runs the follower test once on the locked charts
cd /home/khazakhan/DataScinceAnal; N=$HOME/.cache/datascinceanal/new
[ -n "$1" ] && tail --pid="$1" -f /dev/null
[ -e $N/FOLLOWER_DONE ] && { echo already done; exit 0; }
python3 tools/follower_test.py $N holdout_sets/follower_results.md && touch $N/FOLLOWER_DONE
git add holdout_sets/follower_results.md && git commit -qm "Follower logic test on the 10 locked new charts (rule written before scoring)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q
echo "$(date +%T) FOLLOWER FINISHED"
