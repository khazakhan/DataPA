"""Morning ENTRY SHEET (and, with --results, the filled RESULT SHEET) (user 2026-12-03): DAY's 24 sets in the MS app's order - name, close time and the 40 numbers on one line -
as an email (to forward) with a printable PDF attached.  Usage: python3 tools/day24_entry.py DAY [--dry] [--sample]"""
import sys, os, json, datetime, smtplib
from email.message import EmailMessage
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
DAY = sys.argv[1]; DRY = '--dry' in sys.argv; SAMPLE = '--sample' in sys.argv; RES = '--results' in sys.argv
import hashlib
SUPL = lambda x: 'SUPREME-40 (DEEP)' if str(x) >= '2026-12-14' else 'SUPREME-40'   # user 2026-12-14: label the DEEP lists in every email
nice = datetime.date.fromisoformat(DAY).strftime('%A %d %b %Y')
T = json.load(open(f'day24/lists/{DAY}.json')); ORDER = json.load(open('day24/app_order.json'))
rows = [(i + 1, o['app_name'], o['close'] or '-', ' '.join(f'{v:02d}' for v in sorted(T[o['set']]['list'])), o['set']) for i, o in enumerate(ORDER)]
import importlib.util as _u2; _s2 = _u2.spec_from_file_location('day24', 'tools/day24.py'); _D = _u2.module_from_spec(_s2); _a2 = sys.argv; sys.argv = ['x']; _s2.loader.exec_module(_D); sys.argv = _a2
def outcome(s):
    r = T[s].get('result')
    if not RES or r is None: return '', ''
    if r == '**': return _D.off_label(s, DAY), '-'
    return f'{int(r):02d}', ('PASS' if int(r) in T[s]['list'] else 'MISS')
made = T.get('_made_at') or datetime.datetime.fromtimestamp(os.path.getmtime(f'day24/lists/{DAY}.json')).strftime('%d %b %Y %H:%M')
mk = os.popen(f'git log -1 --format=%cd --date=format:"%d %b %Y %H:%M" -- day24/lists/{DAY}.json').read().strip() if RES else ''
fp = hashlib.sha256(json.dumps({s: sorted(T[s]['list']) for s in sorted(T) if s.isdigit()}).encode()).hexdigest()[:16].upper()
npass = sum(outcome(o['set'])[1] == 'PASS' for o in ORDER); nscored = sum(outcome(o['set'])[1] in ('PASS', 'MISS') for o in ORDER)
title = (f"DAY-24 RESULT SHEET – {SUPL(DAY)} – {nice}: {npass} of {nscored} passed" if RES else f"DAY-24 ENTRY SHEET – {SUPL(DAY)} – {nice}") + (' (SAMPLE)' if SAMPLE else '')
EXPLAIN = [('What this is', 'A daily prediction sheet for 24 games. For each game, 40 numbers (out of 00-99) are predicted for that day\'s result.'),
           ('What is checked', 'Each game\'s result is shown as panna-JODI-panna, e.g. 566-79-450. Only the middle two digits, the JODI (here 79), are checked.'),
           ('PASS / MISS', 'A game PASSES when its JODI is one of its 40 numbers (highlighted green in the row); otherwise MISS. Target: 18 or more PASS out of 24 in one day.'),
           ('Chance level', 'Picking 40 random numbers would pass about 40% of games, about 9.6 of 24 a day.'),
           ('Made before results', f'The 40 numbers of every game were fixed on {made}, before that game\'s result; each list uses only results up to the day before.'
                                   + f' Fingerprint of all 24 lists: {fp} (it changes if any number changes).')]
# PDF (landscape, one line per game, tick box)
pdf = f'day24/entry_sheets/{"result" if RES else "entry"}_{DAY}.pdf'; os.makedirs('day24/entry_sheets', exist_ok=True)
st = getSampleStyleSheet(); cell = ParagraphStyle('c', parent=st['BodyText'], fontSize=8.5, leading=10); mono = ParagraphStyle('m', parent=cell, fontName='Courier', fontSize=6.9, leading=8.5)
data = [[Paragraph(f'<b>{h}</b>', cell) for h in ('#', 'Game', 'Close', '40 predicted numbers (ascending)', 'Result JODI', 'PASS / MISS')]]
def mark(nums, s, html=False):
    r = outcome(s)[0]
    if not r.isdigit(): return nums
    on, off = ('<b style="background:#7ed37e;padding:0 2px">', '</b>') if html else ('<font backColor="#7ed37e"><b>', '</b></font>')
    return ' '.join(on + x + off if x == r else x for x in nums.split())
for n, name, close, nums, s in rows: data.append([str(n), Paragraph(f'<b>{name}</b>', cell), close, Paragraph(mark(nums, s), mono)] + list(outcome(s)))
t = Table(data, colWidths=[20, 112, 54, 520, 44, 44], repeatRows=1)
t.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.4, colors.grey), ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dfe8f5')),
                       ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f6f6f6')]), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                       ('FONTSIZE', (0, 0), (-1, -1), 8.5)] + [('BACKGROUND', (5, i), (5, i), colors.HexColor('#c9efc9') if outcome(o['set'])[1] == 'PASS' else colors.HexColor('#f5c6c6'))
                       for i, o in enumerate(ORDER, 1) if outcome(o['set'])[1] in ('PASS', 'MISS')]))
ex = Table([[Paragraph(f'<b>{a}</b>', cell), Paragraph(b, cell)] for a, b in EXPLAIN], colWidths=[110, 684])
ex.setStyle(TableStyle([('BOX', (0, 0), (-1, -1), 0.6, colors.grey), ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#fbf8e8')), ('VALIGN', (0, 0), (-1, -1), 'TOP')]))
SimpleDocTemplate(pdf, pagesize=landscape(A4), leftMargin=24, rightMargin=24, topMargin=24, bottomMargin=24, title=title).build(
    [Paragraph(title, st['Title']), ex, Spacer(1, 6), t] + ([Spacer(1, 6), Paragraph(f'<b>TOTAL: {npass} PASS out of {nscored} games with a result.</b>', cell)] if RES else []))
td = 'style="border:1px solid #bbb;padding:4px 7px"'
html = (f'<div style="font-family:Arial,sans-serif;font-size:14px"><h2 style="margin:0">DAY-24 {"RESULT" if RES else "ENTRY"} SHEET</h2><div style="color:#444;font-size:16px">{nice}</div>'
        + '<table style="border-collapse:collapse;margin:10px 0;background:#fbf8e8">' + ''.join(f'<tr><td {td}><b>{a}</b></td><td {td}>{b}</td></tr>' for a, b in EXPLAIN) + '</table>'
        + (f'<p style="font-size:18px"><b>TOTAL: {npass} PASS out of {nscored}</b></p>' if RES else '') + '<table style="border-collapse:collapse">'
        f'<tr style="background:#dfe8f5"><td {td}><b>#</b></td><td {td}><b>Game</b></td><td {td}><b>Close</b></td><td {td}><b>40 predicted numbers</b></td><td {td}><b>Result JODI</b></td><td {td}><b>PASS / MISS</b></td></tr>'
        + ''.join(f'<tr{" style=background:#f6f6f6" if n % 2 == 0 else ""}><td {td}>{n}</td><td {td}><b>{name}</b></td><td {td}>{close}</td>'
                  f'<td {td}><span style="font-family:monospace">{mark(nums, s, True)}</span></td><td {td}><b>{outcome(s)[0]}</b></td>'
                  f'<td {td} style="background:{"#c9efc9" if outcome(s)[1] == "PASS" else "#f5c6c6" if outcome(s)[1] == "MISS" else "#fff"}"><b>{outcome(s)[1]}</b></td></tr>' for n, name, close, nums, s in rows)
        + '</table><p style="color:#777;font-size:12px">Sent automatically by your laptop (DAY-24).</p></div>')
text = (f'{title}\n\n' + '\n'.join(f'{a}: {b}' for a, b in EXPLAIN) + '\n\n'
        + '\n\n'.join(f'{n}. {name} (close {close}){"  result " + outcome(s)[0] + " " + outcome(s)[1] if outcome(s)[0] else ""}\n{nums}' for n, name, close, nums, s in rows)
        + (f'\n\nTOTAL: {npass} PASS out of {nscored}' if RES else ''))
if DRY: print(title); print(text[:400]); print('PDF:', pdf); sys.exit()
cfg = {}
for l in open(os.path.expanduser('~/.config/day24/send.env')):
    if '=' in l and not l.strip().startswith('#'): k, v = l.split('=', 1); cfg[k.strip()] = v.strip()
m = EmailMessage(); m['Subject'] = title; m['From'] = cfg['MAIL_USER']; m['To'] = cfg['MAIL_TO']; m.set_content(text); m.add_alternative(html, subtype='html')
m.add_attachment(open(pdf, 'rb').read(), maintype='application', subtype='pdf', filename=f'DAY24_{"RESULT" if RES else "ENTRY"}_SHEET_{DAY}.pdf')
with smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=30) as s: s.login(cfg['MAIL_USER'], cfg['MAIL_APP_PASSWORD']); s.send_message(__import__("mailtime").stamp(m))
print(f'sheet sent: {title}')
