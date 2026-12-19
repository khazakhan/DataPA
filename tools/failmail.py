"""⚠️ DAY-24 STOPPED warning (user 2026-12-20 'cause of stopping immediately get the warning from mail').
systemd runs this (OnFailure=day24-failmail@%n.service) the moment any DAY-24 job crashes or exits with an error.
Usage: python3 tools/failmail.py UNIT   (also: python3 tools/failmail.py test)"""
import os, sys, subprocess, smtplib, datetime
from email.message import EmailMessage
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
unit = sys.argv[1] if len(sys.argv) > 1 else '?'
WHAT = {'day24-final3.service': ('1 AM nightly run (lists + all 5 emails)', 'bash day24.sh sendnow'),
        'day24-maharani.service': ('Maharani mid-day emails (Sets 13 / 24)', 'python3 tools/maharani_mid.py'),
        'day24-panna.service': ('KK-PANNA weekly live tally', 'python3 tools/panna_tally.py run'),
        'day24-oc44retrain.service': ('KK-OC4x4RGUN monthly retrain (old model already put back)', 'sh tools/oc44_monthly.sh')}
what, fix = WHAT.get(unit, (unit, ''))
if unit == 'test': what, fix, log = 'TEST of the stop warning - nothing is wrong', '', 'test'
elif unit == 'lidtest': what, fix, log = 'LID TEST - nothing is wrong', '', f'This email was made at {datetime.datetime.now():%H:%M:%S} by the lid test (laptop woke itself / stayed on with the lid closed).'
else:
    log = subprocess.run(['journalctl', '--user', '-u', unit, '-n', '40', '--no-pager', '-o', 'cat'], capture_output=True, text=True).stdout[-3500:]
cfg = {}
for l in open(os.path.expanduser('~/.config/day24/send.env')):
    if '=' in l and not l.strip().startswith('#'): k, v = l.split('=', 1); cfg[k.strip()] = v.strip()
m = EmailMessage(); m['Subject'] = (f'✅ DAY-24 LID TEST – mail sent with the lid closed' if unit == 'lidtest' else f'⚠️ DAY-24 STOPPED – {what}') + f' – {datetime.datetime.now():%d %b %H:%M}'; m['From'] = cfg['MAIL_USER']; m['To'] = cfg['MAIL_TO']
m.set_content(log if unit == 'lidtest' else f'This job stopped with an error: {what}\n(systemd unit {unit})\n\n'
              + (f'To run it again by hand:  cd ~/DataScinceAnal && {fix}\n\n' if fix else '')
              + 'The hourly / next scheduled run will also try again by itself while the laptop is on.\n\nLast log lines:\n' + log)
for t in range(3):
    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=30) as s: s.login(cfg['MAIL_USER'], cfg['MAIL_APP_PASSWORD']); s.send_message(m)
        print('stop warning mailed:', unit); break
    except Exception as e: print('stop warning NOT mailed:', e); __import__('time').sleep(30)
