"""EDRPASS + SPL ENTRY SHEET (new picks) and, with --results, the filled RESULT SHEET of DAY - email + landscape PDF, like the DAY-24
entry/result sheets (user 2026-12-05).  Usage: python3 tools/spl_entry.py DAY [--results] [--dry]
Entry sheet: the open picks in spl/picks.json (each chart's next result), titled with DAY = the day they are for.
Result sheet: spl/days/DAY.json filled in (result, PASS/MISS)."""
import os, sys, json, datetime, smtplib, hashlib
from email.message import EmailMessage
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DAY = sys.argv[1]; RES = '--results' in sys.argv; DRY = '--dry' in sys.argv; a = sys.argv; sys.argv = ['x']
import importlib.util as u; sp = u.spec_from_file_location('spl', 'tools/spl_daily.py'); spl = u.module_from_spec(sp); sp.loader.exec_module(spl); sys.argv = a
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
nice = datetime.date.fromisoformat(DAY).strftime('%A %d %b %Y'); NN = lambda k: spl.nice_name(k)
P = json.load(open(spl.PK)); D = spl.dayfile(DAY); ER = spl.EDR(DAY); ST = json.load(open('spl/strong.json')); RPL = json.load(open('spl/replay.json')) if os.path.exists('spl/replay.json') else {}
def rowsrc():
    """(key, after, spl pick, top40 or None, result or '', ok, ok40)"""
    out = {}
    for k in sorted(set(P) | set(D), key=NN):
        if RES:
            v = D.get(k)
            if not v: continue
            out[k] = (v.get('after', '-'), v['pick'], v.get('top40'), v['result'], v['ok'], v.get('ok40'))
        elif k in P: o = P[k]; out[k] = (o['after'], o['pick'], o.get('top40'), '', None, None)
    return out
R = rowsrc()
ep = sum(1 for c in ER if R.get('dp_' + c, (0,) * 6)[5]); en = sum(1 for c in ER if 'dp_' + c in R and R['dp_' + c][2])
sp_ = sum(1 for k in R if R[k][4]); sn = len(R)
made = max((P[k]['made'] for k in P), default='?') if not RES else min((D[k]['made'] for k in D), default='?')
fp = hashlib.sha256(json.dumps({k: [R[k][1], R[k][2]] for k in sorted(R)}).encode()).hexdigest()[:16].upper()
title = (f'EDRPASS + SPL RESULT SHEET – {nice}: EDRPASS {ep} of {en} | SPL {sp_} of {sn}' if RES else f'EDRPASS + SPL ENTRY SHEET – {nice}')
EXPLAIN = [('What this is', 'Predictions for the next result of each chart on dpbossss.com (and lottoluck.asia for SPL). The JODI = the middle two digits of panna-JODI-panna, e.g. 566-79-450 -> 79.'),
           ('EDRPASS 20', '20 charts where a 40-number list passes most often. Honest level from the fair re-check of 08 Dec 2026: about 46% per chart (chance 40%), so about 9 of 20 on an average day. PASS = the JODI is one of the chart\'s 40 numbers.'),
           ('SPL', 'Single Prediction Logic: ONE number per chart. PASS = the JODI equals that number. Chance 1%; tested about 1.1-1.3%. *** = SPL TOP 5, S = SPL STRONG 40.'),
           ('Made before results', f'Every number was fixed on {made}, from results up to the one shown in "After" only. Fingerprint: {fp} (changes if any number changes).')]
st = getSampleStyleSheet(); cell = ParagraphStyle('c', parent=st['BodyText'], fontSize=8, leading=9.5); mono = ParagraphStyle('m', parent=cell, fontName='Courier', fontSize=6.9, leading=8.3)
G, RD = colors.HexColor('#c9efc9'), colors.HexColor('#f5c6c6')
def mark(nums, r, html=False):
    on, off = ('<b style="background:#7ed37e">', '</b>') if html else ('<font backColor="#7ed37e"><b>', '</b></font>')
    return ' '.join(on + f'{x:02d}' + off if r and f'{x:02d}' == r else f'{x:02d}' for x in nums)
# EDRPASS table
ed = [[Paragraph(f'<b>{h}</b>', cell) for h in ('#', 'Chart', 'Replay', 'After', '40 numbers (ascending)', 'Result', 'PASS/MISS')]]; eds = []
for i, c in enumerate(ER, 1):
    k = 'dp_' + c; x = R.get(k); RR = RPL.get(c); rate = f'{100 * RR[0] / RR[3]:.0f}%' if RR else '-'
    if not x or not x[2]: ed.append([str(i), Paragraph(f'<b>{NN(k)[:-9]}</b>', cell), rate, '-', '-', '', '']); continue
    ok = 'PASS' if x[5] else ('MISS' if RES else ''); ed.append([str(i), Paragraph(f'<b>{NN(k)[:-9]}</b>', cell), rate, x[0], Paragraph(mark(x[2], x[3]), mono), x[3], ok])
    if ok: eds.append(('BACKGROUND', (6, i), (6, i), G if ok == 'PASS' else RD))
t1 = Table(ed, colWidths=[18, 110, 42, 32, 500, 38, 56], repeatRows=1)
t1.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.4, colors.grey), ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#cfe2ff')), ('FONTSIZE', (0, 0), (-1, -1), 8), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')] + eds))
# SPL table: 3 blocks side by side
top5 = {x['chart'] for x in ST[:5]}; strong = {x['chart'] for x in ST}
items = sorted(R, key=lambda k: (k not in top5, k not in strong, NN(k)))
cells = [(('*** ' if k in top5 else 'S ' if k in strong else '') + NN(k).replace(' (dpboss)', '').replace(' (lottoluck)', ' (LL)'), R[k][0], f'{R[k][1]:02d}', R[k][3], ('PASS' if R[k][4] else 'MISS') if RES else '') for k in items]
per = (len(cells) + 2) // 3; hdr = ['Chart', 'After', 'SPL', 'Res', ''] * 3; sd = [hdr]; sst = []
for r in range(per):
    row = []
    for b in range(3):
        j = b * per + r; row += list(cells[j]) if j < len(cells) else [''] * 5
        if j < len(cells) and cells[j][4] == 'PASS': sst.append(('BACKGROUND', (b * 5, r + 1), (b * 5 + 4, r + 1), G))
    sd.append(row)
t2 = Table(sd, colWidths=[118, 28, 26, 26, 34] * 3, repeatRows=1)
t2.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.3, colors.grey), ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#ffe9b3')), ('FONTSIZE', (0, 0), (-1, -1), 6.6),
                        ('LEADING', (0, 0), (-1, -1), 7.5), ('TOPPADDING', (0, 0), (-1, -1), 1), ('BOTTOMPADDING', (0, 0), (-1, -1), 1)] + sst))
ex = Table([[Paragraph(f'<b>{a_}</b>', cell), Paragraph(b_, cell)] for a_, b_ in EXPLAIN], colWidths=[110, 684])
ex.setStyle(TableStyle([('BOX', (0, 0), (-1, -1), 0.6, colors.grey), ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#fbf8e8')), ('VALIGN', (0, 0), (-1, -1), 'TOP')]))
os.makedirs('spl/sheets', exist_ok=True); pdf = f'spl/sheets/{"result" if RES else "entry"}_{DAY}.pdf'
tot = [Spacer(1, 4), Paragraph(f'<b>TOTAL: EDRPASS {ep} PASS of {en} · SPL {sp_} PASS of {sn} (chance about {sn / 100:.1f})</b>', cell)] if RES else []
SimpleDocTemplate(pdf, pagesize=landscape(A4), leftMargin=22, rightMargin=22, topMargin=22, bottomMargin=22, title=title).build(
    [Paragraph(title, st['Title']), ex, Spacer(1, 6), Paragraph('<b>EDRPASS 20 – 40 numbers per chart</b>', st['Heading3']), t1] + tot +
    [PageBreak(), Paragraph(f'<b>SPL – one number per chart ({sn} charts; *** = TOP 5, S = STRONG 40, LL = lottoluck)</b>', st['Heading3']), t2])
td = 'style="border:1px solid #bbb;padding:3px 6px"'
eh = ''.join(f'<tr><td {td}>{r_[0]}</td><td {td}><b>{r_[1].text if hasattr(r_[1], "text") else r_[1]}</b></td><td {td}>{r_[2]}</td><td {td}>{r_[3]}</td>'
             f'<td {td}><span style="font-family:monospace;font-size:11px">{r_[4].text if hasattr(r_[4], "text") else r_[4]}</span></td><td {td}><b>{r_[5]}</b></td>'
             f'<td {td} style="background:{"#c9efc9" if r_[6] == "PASS" else "#f5c6c6" if r_[6] == "MISS" else "#fff"}"><b>{r_[6]}</b></td></tr>' for r_ in ed[1:])
sh = ''.join(f'<tr style="background:{"#c9efc9" if c[4] == "PASS" else "#fff"}"><td {td}>{c[0]}</td><td {td}>{c[1]}</td><td {td}><b>{c[2]}</b></td><td {td}>{c[3]}</td><td {td}><b>{c[4]}</b></td></tr>' for c in cells)
html = (f'<div style="font-family:Arial,sans-serif;font-size:14px"><h2 style="margin:0">EDRPASS + SPL {"RESULT" if RES else "ENTRY"} SHEET</h2><div style="color:#444;font-size:16px">{nice}</div>'
        + '<table style="border-collapse:collapse;margin:10px 0;background:#fbf8e8">' + ''.join(f'<tr><td {td}><b>{a_}</b></td><td {td}>{b_}</td></tr>' for a_, b_ in EXPLAIN) + '</table>'
        + (f'<p style="font-size:18px"><b>TOTAL: EDRPASS {ep} PASS of {en} · SPL {sp_} PASS of {sn}</b></p>' if RES else '')
        + f'<h3>EDRPASS 20</h3><table style="border-collapse:collapse;font-size:12px"><tr style="background:#cfe2ff"><td {td}><b>#</b></td><td {td}><b>Chart</b></td><td {td}><b>Tested</b></td><td {td}><b>After</b></td><td {td}><b>40 numbers</b></td><td {td}><b>Result</b></td><td {td}><b>PASS/MISS</b></td></tr>{eh}</table>'
        + f'<h3>SPL ({sn} charts; *** = TOP 5, S = STRONG 40)</h3><table style="border-collapse:collapse;font-size:12px"><tr style="background:#ffe9b3"><td {td}><b>Chart</b></td><td {td}><b>After</b></td><td {td}><b>SPL</b></td><td {td}><b>Result</b></td><td {td}></td></tr>{sh}</table>'
        + '<p style="color:#777;font-size:12px">Sent automatically by your laptop. PDF attached.</p></div>')
text = title + '\n\n' + '\n'.join(f'{a_}: {b_}' for a_, b_ in EXPLAIN) + '\n\nSee the HTML version or the PDF for the tables.'
if DRY: print(title, '| PDF', pdf, '| EDRPASS rows', len(ed) - 1, '| SPL rows', len(cells)); sys.exit()
cfg = {}
for l in open(os.path.expanduser('~/.config/day24/send.env')):
    if '=' in l and not l.strip().startswith('#'): k_, v_ = l.split('=', 1); cfg[k_.strip()] = v_.strip()
m = EmailMessage(); m['Subject'] = title; m['From'] = cfg['MAIL_USER']; m['To'] = cfg['MAIL_TO']; m.set_content(text); m.add_alternative(html, subtype='html')
m.add_attachment(open(pdf, 'rb').read(), maintype='application', subtype='pdf', filename=os.path.basename(pdf).replace('entry_', 'EDRPASS_SPL_ENTRY_SHEET_').replace('result_', 'EDRPASS_SPL_RESULT_SHEET_'))
with smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=30) as s: s.login(cfg['MAIL_USER'], cfg['MAIL_APP_PASSWORD']); s.send_message(__import__("mailtime").stamp(m))
print('sheet sent:', title)
