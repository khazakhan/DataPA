"""ONE email for the whole day (user 2026-12-07): the moment every set is over or closed, everything goes in a single email -
DAY-24 final (live + Team A, extra charts, next day's lists, EDRPASS + SPL section), the SPECIAL SET TARA DP TOP 3 + MANGALPUSHPA (40 numbers each), the daily review, and the four PDF sheets
(DAY-24 result + next-day entry, EDRPASS + SPL result + next-day entry) attached.  Each part is built by its own script in
bundle mode (DAY24_BUNDLE, see mailtime.py), then joined here.  Usage: python3 tools/day24_allmail.py DAY [--dry]"""
import os, sys, subprocess, datetime, smtplib, tempfile, email
from email import policy
from email.message import EmailMessage
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from mailtime import stamp
DAY = sys.argv[1]; DRY = '--dry' in sys.argv
if DRY: os.environ['SPTD_DRY'] = '1'                                     # TARA DP / MANGALPUSHPA: preview only, state untouched
SAMPLE = '--sample' in sys.argv
NXT = (datetime.date.fromisoformat(DAY) + datetime.timedelta(days=1)).isoformat()
nice = lambda x: datetime.date.fromisoformat(x).strftime('%A %d %b %Y')
PARTS = [('final', ['tools/day24_final.py', DAY], True), ('spl', ['tools/spl_mail.py', DAY], False),
         ('review', ['tools/day24_review.py', DAY], True),
         ('result_sheet', ['tools/day24_entry.py', DAY, '--results'], False), ('entry_sheet', ['tools/day24_entry.py', NXT], False),
         ('spl_result_sheet', ['tools/spl_entry.py', DAY, '--results'], False), ('spl_entry_sheet', ['tools/spl_entry.py', NXT], False)]
tmp = tempfile.mkdtemp(prefix='day24_all_'); got, missing = {}, []
import time
for attempt in range(3):                                                  # user 2026-12-08: never miss data - a part not made is tried again (3 tries)
  todo = [x for x in PARTS if x[0] not in got]
  if not todo: break
  if attempt: print('retrying parts:', [x[0] for x in todo]); time.sleep(30)
  missing = []
  for k, cmd, body in todo:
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
_mid = (sec('🎯 SPECIAL SET TARA DP – 6 charts: TOP 3 + ANDHRA 3 (size 40)') + thtml
        + sec('🌼 MANGALPUSHPA – 3 charts: Mangal Day · Pushpa Day · Mangal Night (size 40)') + mhtml
        + (sec('🔎 Daily review') + part(got['review'], 'html') if 'review' in got else ''))
_fh = part(got['final'], 'html'); _at = _fh.find('<h2 style="margin-top:28px">EDRPASS 20')   # user 2026-12-10: Gmail clipped them at the end -> right after the 24 sets
html = (((_fh[:_at] + _mid + _fh[_at:]) if _at > 0 else (_fh + _mid))
        + sec('📎 Attached sheets (PDF, ready to forward)') + '<ul style="font-family:Arial,sans-serif">'
        + ''.join(f'<li><b>{n}</b> – {s}</li>' for n, _, s in att) + '</ul>'
        + (f'<p style="color:#a00;font-family:Arial,sans-serif">Not included this time (will be in tomorrow\'s email): {", ".join(missing)}</p>' if missing else ''))
text = (part(got['final'], 'plain') + '\n\n===== SPECIAL SET TARA DP TOP 3 + ANDHRA 3 =====\n' + ttext + '\n\n===== MANGALPUSHPA =====\n' + mtext + ('\n\n===== DAILY REVIEW =====\n' + part(got['review'], 'plain') if 'review' in got else '')
        + '\n\n===== ATTACHED SHEETS =====\n' + '\n'.join(f'{n} - {s}' for n, _, s in att) + (f'\n\nNot included: {", ".join(missing)}' if missing else ''))
# ---- COMPLETENESS CHECK (user 2026-12-08: 'it should not miss any data, check before sending') ----
import json as _j, re as _re
def _check():
    C = []
    T = _j.load(open(f'day24/lists/{DAY}.json')) if os.path.exists(f'day24/lists/{DAY}.json') else {}
    S24 = [f'{i:02d}' for i in range(1, 25)]
    scored = [x for x in S24 if x in T and T[x].get('result') is not None]
    C.append(('DAY-24 results: all 24 sets have a result or are marked closed (**)', len(scored) == 24, f'{len(scored)} of 24'))
    N = _j.load(open(f'day24/lists/{NXT}.json')) if os.path.exists(f'day24/lists/{NXT}.json') else {}
    ok40 = [x for x in S24 if x in N and len(N[x].get('list', [])[:40]) == 40]
    C.append((f'New 40-number lists for {nice(NXT)}: all 24 sets', len(ok40) == 24, f'{len(ok40)} of 24'))
    xe = N.get('extras', {}); C.append((f'Extra charts: new Team A lists for {nice(NXT)}', len(xe) >= 7 and all(len(v.get('listA', [])) == 40 for v in xe.values()), f'{len(xe)} of 7'))
    C.append(('DAY-24 final results section', 'final' in got, ''))
    sp = part(got['spl'], 'html') if 'spl' in got else ''
    C.append(('EDRPASS 20 section (with HOW TO READ + dated Next 40)', 'EDRPASS 20' in html and 'HOW TO READ' in html and 'Next 40 numbers – for' in html, ''))
    C.append(('SPL section (TOP 5, STRONG 40, all charts, next picks)', all(k in html for k in ('SPL TOP 5', 'SPL STRONG 40', 'next pick for every chart')), ''))
    tr = len(_re.findall(r'font-size:15px">\d+\. (?:DP220|Tara567)', thtml)); C.append(('SPECIAL SET TARA DP: 6 charts with 40 numbers', tr == 6, f'{tr} of 6'))
    mr = len(_re.findall(r'font-size:15px">\d+\. (?:Mangal|Pushpa)', mhtml)); C.append(('MANGALPUSHPA: 3 charts with 40 numbers', mr == 3, f'{mr} of 3'))
    C.append(('Daily review', 'review' in got, ''))
    C.append(('Email size under the Gmail cut-off (~102 KB), so nothing is hidden behind "View entire message"', len(html.encode()) < 97000, f'{len(html.encode()) // 1024} KB'))
    C.append(('4 PDF sheets attached (DAY-24 result + entry, EDRPASS/SPL result + entry)', len(att) == 4 and all(len(d) > 1000 for _, d, _ in att), f'{len(att)} of 4'))
    return C
CHK = _check(); bad = [c for c in CHK if not c[1]]
box = ('<div style="font-family:Arial,sans-serif;border:2px solid ' + ('#0a8a2a' if not bad else '#c00') + ';padding:8px;margin:8px 0;background:' + ('#eefbea' if not bad else '#fdecec') + '">'
       + f'<b>{"✅ COMPLETENESS CHECK: everything is included" if not bad else "⚠️ COMPLETENESS CHECK: " + str(len(bad)) + " item(s) missing – see ❌"}</b><br>'
       + '<br>'.join(f'{"✅" if ok else "❌"} {nm}' + (f' ({info})' if info else '') for nm, ok, info in CHK) + '</div>')
def _deep_box():                                                           # 2026-12-13: DEEP SUPREME-40 live from the 14 Dec lists
    import json as _js, glob as _gl, os as _os
    tot = [0, 0, 0]; today = None
    for _f in sorted(_gl.glob('day24/lists/20??-??-??.json')):
        _d = _os.path.basename(_f)[:10]
        if _d > DAY or _d < '2026-12-14': continue                      # DEEP made the lists from 14 Dec
        _T = _js.load(open(_f)); c = [0, 0, 0]
        for _s in [f'{k:02d}' for k in range(1, 25)]:
            _r = _T.get(_s) or {}; _v = _r.get('result')
            if _v in (None, '**') or 'listOld' not in _r: continue
            c[0] += int(_v) in _r['list']; c[1] += int(_v) in _r['listOld']; c[2] += 1
        if c[2]: tot = [a + b for a, b in zip(tot, c)]
        if _d == DAY: today = c
    if not tot[2]: return '', ''
    t = today if today and today[2] else [0, 0, 0]
    h = ('<div style="font-family:Arial,sans-serif;background:#eef6ff;border-left:5px solid #1f6feb;padding:8px 12px;margin:6px 0;font-size:13px">'
         f'🧠 <b>DEEP SUPREME-40</b> (live from the lists for Mon 14 Dec 2026 – the same 4-model team with 23 extra chart features; fair test 44.72% → 45.34%). '
         f'<b>{nice(DAY)}: DEEP {t[0]} of {t[2]}</b> · old SUPREME-40 would have {t[1]} of {t[2]}. '
         f'<b>Live total: DEEP {tot[0]} · old {tot[1]} of {tot[2]}</b>. Expected gain is small (~+0.15 a day) – not sure hits.</div>')
    return h, f' | DEEP {t[0]} v old {t[1]}' if t[2] else ''
try: _dh, _ds = _deep_box()
except Exception as e: _dh, _ds = '', ''
if _ds: subject = subject.replace(' | lists + sheets', _ds + ' | lists + sheets', 1)
html = box + _dh + html
text = ('COMPLETENESS CHECK: ' + ('everything is included' if not bad else f'{len(bad)} item(s) missing') + '\n' + '\n'.join(f'{"OK " if ok else "MISSING "} {nm} {info}' for nm, ok, info in CHK) + '\n\n') + text
if bad: subject = '⚠️ INCOMPLETE ' + subject
print('completeness:', 'ALL OK' if not bad else 'MISSING: ' + '; '.join(c[0] for c in bad))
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
