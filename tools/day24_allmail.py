"""ONE email for the whole day (user 2026-12-07): the moment every set is over or closed, everything goes in a single email -
DAY-24 final (live + Team A, extra charts, next day's lists, EDRPASS + SPL section), the SPECIAL SET TARA DP TOP 3 + MANGALPUSHPA (40 numbers each), the daily review, and the four PDF sheets
(DAY-24 result + next-day entry, EDRPASS + SPL result + next-day entry) attached.  Each part is built by its own script in
bundle mode (DAY24_BUNDLE, see mailtime.py), then joined here.  Usage: python3 tools/day24_allmail.py DAY [--dry]"""
import os, sys, subprocess, datetime, smtplib, tempfile, email
from email import policy
from email.message import EmailMessage
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from mailtime import stamp
DAY = sys.argv[1]; DRY = '--dry' in sys.argv; SAMPLE = '--sample' in sys.argv
NXT = (datetime.date.fromisoformat(DAY) + datetime.timedelta(days=1)).isoformat()
nice = lambda x: datetime.date.fromisoformat(x).strftime('%A %d %b %Y')
PARTS = [('final', ['tools/day24_final.py', DAY], True), ('spl', ['tools/spl_mail.py', DAY], False),
         ('review', ['tools/day24_review.py', DAY], True),
         ('result_sheet', ['tools/day24_entry.py', DAY, '--results'], False), ('entry_sheet', ['tools/day24_entry.py', NXT], False),
         ('spl_result_sheet', ['tools/spl_entry.py', DAY, '--results'], False), ('spl_entry_sheet', ['tools/spl_entry.py', NXT], False)]
tmp = tempfile.mkdtemp(prefix='day24_all_'); got, missing = {}, []
for k, cmd, body in PARTS:
    f = f'{tmp}/{k}.eml'
    run = ("import sys, runpy, smtplib\n"                                     # no Gmail login while bundling: a stand-in SMTP
           "class S:\n    def __init__(s, *a, **k): pass\n    def __enter__(s): return s\n    def __exit__(s, *a): return False\n"
           "    def login(s, *a): pass\n    def send_message(s, m): __import__('mailtime').stamp(m)\n"
           "smtplib.SMTP_SSL = S; sys.path.insert(0, 'tools'); sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')")
    r = subprocess.run([sys.executable, '-c', run] + cmd, capture_output=True, text=True, env=dict(os.environ, DAY24_BUNDLE=f), timeout=900)
    if os.path.exists(f): got[k] = email.message_from_bytes(open(f, 'rb').read(), policy=policy.default)
    else: missing.append(k); print(f'{k}: part not made', r.stdout[-300:], r.stderr[-300:])
def part(m, kind):
    p = m.get_body(preferencelist=(kind,)); return p.get_content() if p else ''
sub = lambda k: str(got[k]['Subject']) if k in got else ''
if 'final' not in got: print('final part missing - no email made'); sys.exit(1)
fs = sub('final'); bits = fs.split('–', 1)[-1].split('|')[0].strip()           # "Monday 07 Dec 2026: 12 of 24 passed"
ss = sub('spl').split(':', 1)[-1].strip() if 'spl' in got else ''          # "EDRPASS a of b | SPL c of d"
subject = f"{'✅' if fs.startswith('✅') else '📬'} DAY-24 ALL RESULTS – {bits}" + (f' | {ss}' if ss else '') + f' | lists + sheets for {nice(NXT)}' + (' (SAMPLE)' if SAMPLE else '')
try:                                                                      # SPECIAL SET TARA DP TOP 3 (user 2026-12-08)
    from sptd_mail import section; tsub, thtml, ttext = section(DAY)
except Exception as e: tsub, thtml, ttext = '', f'<p>SPECIAL SET TARA DP TOP 3 not made: {e}</p>', f'SPECIAL SET TARA DP TOP 3 not made: {e}'
try:                                                                      # MANGALPUSHPA (user 2026-12-08: only these 3)
    from sptd_mail import mangalpushpa; msub, mhtml, mtext = mangalpushpa(DAY)
except Exception as e: msub, mhtml, mtext = '', f'<p>MANGALPUSHPA not made: {e}</p>', f'MANGALPUSHPA not made: {e}'
for b in (tsub, msub):
    if b: subject = subject.replace(' | lists + sheets', f' | {b} | lists + sheets')
att = []
for k in ('result_sheet', 'entry_sheet', 'spl_result_sheet', 'spl_entry_sheet'):
    if k in got:
        for a in got[k].iter_attachments(): att.append((a.get_filename(), a.get_content(), sub(k)))
sec = lambda t: f'<h2 style="margin:28px 0 6px;padding:6px 10px;background:#1f3b63;color:#fff;border-radius:4px;font-family:Arial,sans-serif">{t}</h2>'
html = (part(got['final'], 'html')
        + sec('🎯 SPECIAL SET TARA DP – TOP 3 + ANDHRA 3 (size 40)') + thtml
        + sec('🌼 MANGALPUSHPA – Mangal Day · Pushpa Day · Mangal Night (size 40)') + mhtml
        + (sec('🔎 Daily review') + part(got['review'], 'html') if 'review' in got else '')
        + sec('📎 Attached sheets (PDF, ready to forward)') + '<ul style="font-family:Arial,sans-serif">'
        + ''.join(f'<li><b>{n}</b> – {s}</li>' for n, _, s in att) + '</ul>'
        + (f'<p style="color:#a00;font-family:Arial,sans-serif">Not included this time (will be in tomorrow\'s email): {", ".join(missing)}</p>' if missing else ''))
text = (part(got['final'], 'plain') + '\n\n===== SPECIAL SET TARA DP TOP 3 + ANDHRA 3 =====\n' + ttext + '\n\n===== MANGALPUSHPA =====\n' + mtext + ('\n\n===== DAILY REVIEW =====\n' + part(got['review'], 'plain') if 'review' in got else '')
        + '\n\n===== ATTACHED SHEETS =====\n' + '\n'.join(f'{n} - {s}' for n, _, s in att) + (f'\n\nNot included: {", ".join(missing)}' if missing else ''))
if DRY:
    print(subject); print('attachments:', [n for n, _, _ in att]); print('missing:', missing)
    open(os.path.expanduser('~/.cache/day24_all_preview.html'), 'w').write(html); sys.exit()
cfg = {}
for l in open(os.path.expanduser('~/.config/day24/send.env')):
    if '=' in l and not l.strip().startswith('#'): k, v = l.split('=', 1); cfg[k.strip()] = v.strip()
m = EmailMessage(); m['Subject'] = subject; m['From'] = cfg['MAIL_USER']; m['To'] = cfg['MAIL_TO']; m.set_content(text); m.add_alternative(html, subtype='html')
for n, data, _ in att: m.add_attachment(data, maintype='application', subtype='pdf', filename=n)
with smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=60) as s: s.login(cfg['MAIL_USER'], cfg['MAIL_APP_PASSWORD']); s.send_message(stamp(m))
print(f'all-in-one email sent: {subject}')
