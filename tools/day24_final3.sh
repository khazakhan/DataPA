#!/bin/sh
# 1 AM run (user 2026-12-08). Keep the laptop awake while it runs.
# 2026-12-21: right after an RTC wake logind is still finishing the sleep for a few seconds and refuses any
# sleep-blocker ("already running"); 21 Dec 00:59 the job then ran unblocked and the closed lid on battery put the
# laptop back to sleep 28 s later. So: retry the blocker every 2 s for up to 90 s before falling back.
cd /home/khazakhan/DataScinceAnal || exit 1
RUN="/usr/bin/flock day24/.lock /usr/bin/python3 tools/day24.py final3"
echo "===== $(date '+%F %T') 1 AM job start" >> day24/watch.log
i=0
while ! /usr/bin/systemd-inhibit --what=sleep:idle:handle-lid-switch:handle-suspend-key --why="DAY-24 test" /bin/true 2>/dev/null; do
  i=$((i+1)); [ $i -ge 45 ] && break; sleep 2
done
[ $i -gt 0 ] && echo "sleep-blocker ready after $((i*2)) s" >> day24/watch.log
/usr/bin/systemd-inhibit --what=sleep:idle:handle-lid-switch:handle-suspend-key --why="DAY-24 1 AM check + email" $RUN >> day24/watch.log 2>&1
rc=$?
if [ $rc -ne 0 ]; then
  echo "sleep-blocker/run exit $rc - running again without the blocker" >> day24/watch.log
  sleep 20; $RUN >> day24/watch.log 2>&1; rc=$?
fi
exit $rc
