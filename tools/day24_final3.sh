#!/bin/sh
# 1 AM run (user 2026-12-08). Keep the laptop awake while it runs; if the sleep-blocker cannot start
# (seen 2026-12-09 05:00 right after wake-up) run anyway without it.
cd /home/khazakhan/DataScinceAnal || exit 1
RUN="/usr/bin/flock day24/.lock /usr/bin/python3 tools/day24.py final3"
echo "===== $(date '+%F %T') 1 AM job start" >> day24/watch.log
/usr/bin/systemd-inhibit --what=sleep:idle:handle-lid-switch:handle-suspend-key --why="DAY-24 1 AM check + email" $RUN >> day24/watch.log 2>&1
rc=$?
if [ $rc -ne 0 ]; then
  echo "sleep-blocker/run exit $rc - running again without the blocker" >> day24/watch.log
  sleep 20; $RUN >> day24/watch.log 2>&1; rc=$?
fi
exit $rc
