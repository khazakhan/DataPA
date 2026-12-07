"""Own email for EDRPASS 20 + SPL of DAY (user 2026-12-05: 'these also immediately come to email once completed').
Sent by final_mail right after the DAY-24 final email.  Usage: python3 tools/spl_mail.py DAY [--dry]"""
import os, sys, json, smtplib, datetime
from email.message import EmailMessage
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DAY = sys.argv[1]; DRY = '--dry' in sys.argv; a = sys.argv; sys.argv = ['x']
import importlib.util as u; sp = u.spec_from_file_location('spl', 'tools/spl_daily.py'); spl = u.module_from_spec(sp); sp.loader.exec_module(spl); sys.argv = a
h, t = spl.html_section(DAY); D, n, p, dpn, dpp = spl.summary(DAY)
ER = spl.EDR(DAY); ep = sum(1 for c in ER if D.get('dp_' + c, {}).get('ok40')); en = sum(1 for c in ER if 'top40' in D.get('dp_' + c, {}))
nice = datetime.date.fromisoformat(DAY).strftime('%A %d %b %Y')
subj = f'🎯 EDRPASS + SPL RESULT – {nice}: EDRPASS {ep} of {en} | SPL {p} of {n}'
html = f'<div style="font-family:Arial,sans-serif;font-size:14px"><h2 style="margin:0">EDRPASS + SPL RESULT</h2><div style="font-size:16px;color:#444">{nice}</div>{h}<p style="color:#777;font-size:12px">Sent automatically by your laptop. No result is promised.</p></div>'
if DRY: print(subj); sys.exit()
cfg = {}
for l in open(os.path.expanduser('~/.config/day24/send.env')):
    if '=' in l and not l.strip().startswith('#'): k, v = l.split('=', 1); cfg[k.strip()] = v.strip()
m = EmailMessage(); m['Subject'] = subj; m['From'] = cfg['MAIL_USER']; m['To'] = cfg['MAIL_TO']; m.set_content(subj + t); m.add_alternative(html, subtype='html')
with smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=30) as s: s.login(cfg['MAIL_USER'], cfg['MAIL_APP_PASSWORD']); s.send_message(__import__("mailtime").stamp(m))
print('spl mail sent:', subj)
