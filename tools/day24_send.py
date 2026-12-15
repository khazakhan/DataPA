"""Send the DAY-24 table (user 2026-12-03) by email and WhatsApp.  Settings (never in git): ~/.config/day24/send.env
  WHATSAPP_NUMBER=91XXXXXXXXXX        number with country code, digits only
  MAIL_TO=you@example.com             where the table goes
  MAIL_USER=sender@gmail.com          Gmail account that sends
  MAIL_APP_PASSWORD=xxxxxxxxxxxxxxxx  Gmail app password (Google Account > Security > App passwords; needs 2-step on)
  CALLMEBOT_APIKEY=                   optional: free key from callmebot.com for automatic WhatsApp; empty = open WhatsApp
                                      with the message ready (you press Send)
Usage: python3 tools/day24_send.py [DAY] [--dry]   (--dry: show what would be sent, send nothing)"""
import sys, os, json, re, datetime, smtplib, subprocess, urllib.parse, urllib.request
from email.message import EmailMessage
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, 'tools')
import importlib.util as _u; _sp = _u.spec_from_file_location('day24', 'tools/day24.py'); _d = _u.module_from_spec(_sp)
_argv = sys.argv; sys.argv = ['x']; _sp.loader.exec_module(_d); sys.argv = _argv; NAMES = _d.NAMES
CFG = os.path.expanduser('~/.config/day24/send.env')
cfg = {}
if os.path.exists(CFG):
    for l in open(CFG):
        if '=' in l and not l.strip().startswith('#'): k, v = l.split('=', 1); cfg[k.strip()] = v.strip()
a = [x for x in sys.argv[1:] if x and not x.startswith('--')]; DRY = '--dry' in sys.argv; TEAM = 'A' if '--teamA' in sys.argv else ''
day = a[0] if a else datetime.date.today().isoformat()
T = json.load(open(f'day24/lists/{day}.json')); SETS = [k for k in sorted(T) if k.isdigit()]; KEY = 'listA' if TEAM else 'list'
if TEAM and any(KEY not in T[s] for s in SETS): sys.exit('Team A lists missing - run: python3 tools/day24.py showA ' + day)
p = n = 0; lines = []; rows = []
for s in SETS:
    r = T[s]; res = r.get('result'); L = r[KEY]
    if res is None: st = 'waiting'
    elif res == '**': st = _d.off_label(s, day)
    else:
        v = int(res); hit = v in L; p += hit; n += 1; st = f'{v:02d} PASS (rank {L.index(v) + 1})' if hit else f'{v:02d} miss'
    nums = ' '.join(f'{x:02d}' for x in sorted(L))
    lines.append(f'Set {s} {NAMES.get(s, "")} | after {r["after"]} | {st}\n{nums}')
    rows.append(f'<tr><td>{s}</td><td>{NAMES.get(s, "")}</td><td>{r["after"]}</td><td><b>{st}</b></td><td style="font-family:monospace">{nums}</td></tr>')
X = {} if TEAM else T.get('extras', {})
xl, xr, xp, xn = [], [], 0, 0
for x in sorted(X):
    r = X[x]; res = r.get('result'); L = r['listA']
    if res is None: st = 'waiting'
    else:
        v = int(res); hit = v in L; xp += hit; xn += 1; st = f'{v:02d} PASS (rank {L.index(v) + 1})' if hit else f'{v:02d} miss'
    nums = ' '.join(f'{v:02d}' for v in sorted(L))
    xl.append(f'{r["name"]} | after {r["after"]} | {st}\n{nums}')
    xr.append(f'<tr><td>{r["name"]}</td><td>{r["after"]}</td><td><b>{st}</b></td><td style="font-family:monospace">{nums}</td></tr>')
head = f"DAY-24 {day}{' TEAM A' if TEAM else ''}: passes {p} of {n} scored (target 18+ of 24)"
text = head + '\n\n' + '\n\n'.join(lines) + (f'\n\nEXTRA CHARTS (Team A): {xp} of {xn} passed\n\n' + '\n\n'.join(xl) if xl else '')
html = (f'<h3>{head}</h3><table border="1" cellpadding="4" style="border-collapse:collapse">'
        '<tr><th>Set</th><th>Name</th><th>After</th><th>Result</th><th>40 numbers (ascending)</th></tr>' + ''.join(rows) + '</table>'
        + (f'<h3>Extra charts (Team A): {xp} of {xn} passed</h3><table border="1" cellpadding="4" style="border-collapse:collapse"><tr><th>Chart</th><th>After</th><th>Result</th><th>Team A 40 numbers</th></tr>' + ''.join(xr) + '</table>' if xr else ''))
def mail():
    need = [k for k in ('MAIL_TO', 'MAIL_USER', 'MAIL_APP_PASSWORD') if not cfg.get(k)]
    if need: return f'email: not sent - fill {", ".join(need)} in {CFG}'
    m = EmailMessage(); m['Subject'] = (('(no new results) ' if '--no-new' in sys.argv else '') + head) if '--mail-only' in sys.argv else head; m['From'] = cfg['MAIL_USER']; m['To'] = cfg['MAIL_TO']
    m.set_content(text); m.add_alternative(html, subtype='html')
    if DRY: return f'email: would send "{head}" to {cfg["MAIL_TO"]}'
    with smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=30) as s: s.login(cfg['MAIL_USER'], cfg['MAIL_APP_PASSWORD']); s.send_message(__import__("mailtime").stamp(m))
    return f'email: sent to {cfg["MAIL_TO"]}'
def whatsapp():
    num = re.sub(r'\D', '', cfg.get('WHATSAPP_NUMBER', ''))
    if not num: return f'whatsapp: not sent - fill WHATSAPP_NUMBER in {CFG}'
    if cfg.get('CALLMEBOT_APIKEY'):
        url = 'https://api.callmebot.com/whatsapp.php?' + urllib.parse.urlencode({'phone': num, 'text': text, 'apikey': cfg['CALLMEBOT_APIKEY']})
        if DRY: return f'whatsapp: would send automatically ({len(text)} characters)'
        with urllib.request.urlopen(url, timeout=60) as r: return f'whatsapp: sent automatically (CallMeBot answered {r.status})'
    url = f'https://wa.me/{num}?text=' + urllib.parse.quote(text)
    if DRY: return f'whatsapp: would open WhatsApp with the message ready ({len(text)} characters)'
    subprocess.Popen(['xdg-open', url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return 'whatsapp: opened WhatsApp with the message ready - press Send'
if DRY: print('--- message starts ---\n' + '\n'.join(text.splitlines()[:8]) + '\n--- ---')
for f in ((mail,) if '--mail-only' in sys.argv else (mail, whatsapp)):
    try: print(f())
    except Exception as e: print(f'{f.__name__}: FAILED - {e}')
