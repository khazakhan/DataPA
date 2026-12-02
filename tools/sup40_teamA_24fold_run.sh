#!/usr/bin/env bash
# waits for the reserve test, then runs the Sets 1-24 hide-and-test once
cd /home/khazakhan/DataScinceAnal; R=$HOME/.cache/datascinceanal/reserve
[ -n "$1" ] && tail --pid="$1" -f /dev/null
[ -e $R/FOLD24_DONE ] && { echo already done; exit 0; }
python3 tools/sup40_teamA_24fold.py $HOME/.cache/datascinceanal $HOME/.cache/datascinceanal/new holdout_sets/teamA_24fold_results.md && touch $R/FOLD24_DONE
rm -f holdout_sets/teamA_24fold_results.md.prep.md
git add holdout_sets/teamA_24fold_results.md && git commit -qm "Team A on Sets 1-24, 4-fold hide-and-test, scored once

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q
echo "$(date +%T) FOLD24 FINISHED"
