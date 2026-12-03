#!/usr/bin/env bash
# DAY-24 setup on a new laptop (run once after `git clone`):   bash setup/day24_setup.sh
# 1 Python packages  2 private email/WhatsApp settings  3 hourly + 5-minute timers  4 optional: `claude` continues the last chat
set -e
R="$(cd "$(dirname "$0")/.." && pwd)"; cd "$R"; echo "project folder: $R"
echo "== 1. Python packages"
python3 -m pip install --user -r requirements-day24.txt || echo "!! pip failed - install python3-pip, then run this again"
python3 -c "import pickle,sklearn; pickle.load(open('tools/supreme40_model.pkl','rb')); pickle.load(open('tools/teamA_model.pkl','rb')); print('models load OK, scikit-learn', sklearn.__version__)"
echo "== 2. Private settings (~/.config/day24/send.env - never in git)"
mkdir -p ~/.config/day24 && chmod 700 ~/.config/day24
if [ ! -e ~/.config/day24/send.env ]; then
  cat > ~/.config/day24/send.env <<'S'
# DAY-24 sending settings (private: stays on this laptop, never in git)
WHATSAPP_NUMBER=
MAIL_TO=
MAIL_USER=
MAIL_APP_PASSWORD=
CALLMEBOT_APIKEY=
S
  chmod 600 ~/.config/day24/send.env; echo "   created - fill it in:  nano ~/.config/day24/send.env  (Gmail app password: myaccount.google.com > Security > App passwords)"
else echo "   already there - kept"; fi
[ "$DAY24_TEST" = 1 ] && { echo "== TEST MODE: timers and ~/.zshrc not touched"; exit 0; }
echo "== 3. Timers (hourly email + 5-minute final-email watcher)"
U=~/.config/systemd/user; mkdir -p "$U"
cat > "$U/day24.service" <<S
[Unit]
Description=DAY-24: read the 24 sets from the sites and email the pass/fail table
[Service]
Type=oneshot
WorkingDirectory=$R
ExecStart=/usr/bin/flock $R/day24/.lock /bin/sh -c '$(command -v python3) tools/day24.py cron >> day24/cron.log 2>&1'
TimeoutStartSec=1800
S
cat > "$U/day24.timer" <<S
[Unit]
Description=DAY-24 hourly check (catches up right after the laptop wakes or starts)
[Timer]
OnCalendar=*-*-* *:05:00
Persistent=true
AccuracySec=1min
[Install]
WantedBy=timers.target
S
cat > "$U/day24-watch.service" <<S
[Unit]
Description=DAY-24: every 5 minutes - when all 24 results of the day are in, send the final email at once
[Service]
Type=oneshot
WorkingDirectory=$R
ExecStart=/usr/bin/flock -n $R/day24/.lock /bin/sh -c '$(command -v python3) tools/day24.py watch >> day24/watch.log 2>&1'
TimeoutStartSec=1800
S
cat > "$U/day24-watch.timer" <<S
[Unit]
Description=DAY-24 final-email watcher (every 5 minutes)
[Timer]
OnCalendar=*:0/5
Persistent=true
AccuracySec=30s
[Install]
WantedBy=timers.target
S
systemctl --user daemon-reload && systemctl --user enable --now day24.timer day24-watch.timer
loginctl show-user "$USER" -p Linger | grep -q yes || { echo "   enabling run-without-login (asks for your password):"; sudo loginctl enable-linger "$USER" || true; }
systemctl --user list-timers 'day24*' --no-pager | head -3
echo "== 4. Optional: plain 'claude' continues the last conversation"
if ! grep -q "command claude --continue" ~/.zshrc 2>/dev/null; then
  read -r -p "   add it to ~/.zshrc? (y/n) " a
  if [ "$a" = y ]; then cat >> ~/.zshrc <<'S'

# Claude Code: plain `claude` continues the most recent conversation in this folder; `claude --new` starts a fresh one.
claude() {
  if [ $# -eq 0 ]; then command claude --continue || command claude
  elif [ "$1" = "--new" ]; then shift; command claude "$@"
  else command claude "$@"; fi
}
S
  echo "   added"; fi
else echo "   already there"; fi
echo "== Done. Test:  cd $R && bash day24.sh        (and after filling send.env:  bash day24.sh send)"
