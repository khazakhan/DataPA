#!/usr/bin/env bash
# waits for the chart build, then runs the final step once; resumable logs; usage: tools/sup40_newcharts_run.sh <pid to wait for>
cd /home/khazakhan/DataScinceAnal; C=$HOME/.cache/datascinceanal; N=$C/new
[ -n "$1" ] && tail --pid="$1" -f /dev/null
echo "$(date +%T) build finished"; git checkout -- rrr_records 2>/dev/null
[ -e $N/FINAL_DONE ] && { echo already scored; exit 0; }
python3 tools/sup40_newcharts_final.py $C $N holdout_sets/new_charts_results.md && touch $N/FINAL_DONE
git add holdout_sets/new_charts_results.md && git commit -qm "New charts: locked test scored once (live SUPREME-40 v retrained team)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q
echo "$(date +%T) ALL FINISHED"
