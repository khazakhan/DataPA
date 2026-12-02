#!/usr/bin/env bash
# builds the reserve charts (resumable), then scores them once
cd /home/khazakhan/DataScinceAnal; R=$HOME/.cache/datascinceanal/reserve
for f in $(ls $R/res*.txt | sort -V); do n=${f%.txt}; echo "$(date +%T) build $(basename $n)"; python3 tools/newset_dump.py $f ${n}_inputs.jsonl --start 50 --jobs 4; done
git checkout -- rrr_records 2>/dev/null; echo "$(date +%T) ALL BUILT"
[ -e $R/RESERVE_DONE ] && { echo already scored; exit 0; }
python3 tools/sup40_reserve_test.py $R $HOME/.cache/datascinceanal/newcharts_team_A.pkl holdout_sets/reserve_results.md && touch $R/RESERVE_DONE
git add holdout_sets/reserve_results.md && git commit -qm "Reserve confirmation of SUPREME-40 team A, scored once

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q
echo "$(date +%T) RESERVE FINISHED"
