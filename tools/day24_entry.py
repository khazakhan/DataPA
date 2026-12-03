"""Morning ENTRY SHEET (user 2026-12-03): DAY's 24 sets in the MS app's order - name, close time and the 40 numbers on one line -
as an email (to forward) with a printable PDF attached.  Usage: python3 tools/day24_entry.py DAY [--dry] [--sample]"""
import sys, os, json, datetime, smtplib
from email.message import EmailMessage
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
DAY = sys.argv[1]; DRY = '--dry' in sys.argv; SAMPLE = '--sample' in sys.argv
nice = datetime.date.fromisoformat(DAY).strftime('%A %d %b %Y')
T = json.load(open(f'day24/lists/{DAY}.json')); ORDER = json.load(open('day24/app_order.json'))
rows = [(i + 1, o['app_name'], o['close'] or '-', ' '.join(f'{v:02d}' for v in sorted(T[o['set']]['list'])), o['set']) for i, o in enumerate(ORDER)]
title = f"DAY-24 ENTRY SHEET – {nice}" + (' (SAMPLE)' if SAMPLE else '')
# PDF (landscape, one line per game, tick box)
pdf = f'day24/entry_sheets/entry_{DAY}.pdf'; os.makedirs('day24/entry_sheets', exist_ok=True)
st = getSampleStyleSheet(); cell = ParagraphStyle('c', parent=st['BodyText'], fontSize=8.5, leading=10); mono = ParagraphStyle('m', parent=cell, fontName='Courier', fontSize=7.4, leading=9)
data = [[Paragraph(f'<b>{h}</b>', cell) for h in ('#', 'Game', 'Close', '40 numbers (ascending)', 'Done')]]
for n, name, close, nums, s in rows: data.append([str(n), Paragraph(f'<b>{name}</b>', cell), close, Paragraph(nums, mono), '[   ]'])
t = Table(data, colWidths=[22, 120, 58, 560, 34], repeatRows=1)
t.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.4, colors.grey), ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dfe8f5')),
                       ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f6f6f6')]), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                       ('FONTSIZE', (0, 0), (-1, -1), 8.5)]))
SimpleDocTemplate(pdf, pagesize=landscape(A4), leftMargin=24, rightMargin=24, topMargin=24, bottomMargin=24, title=title).build(
    [Paragraph(title, st['Title']), Paragraph('24 games in the MS app order. Each line: game, close time, its 40 numbers (SUPREME-40).', cell), Spacer(1, 6), t])
td = 'style="border:1px solid #bbb;padding:4px 7px"'
html = (f'<div style="font-family:Arial,sans-serif;font-size:14px"><h2 style="margin:0">DAY-24 ENTRY SHEET</h2><div style="color:#444;font-size:16px">{nice}</div>'
        '<p>24 games in the MS app order – game, close time and its 40 numbers. Printable PDF attached.</p><table style="border-collapse:collapse">'
        f'<tr style="background:#dfe8f5"><td {td}><b>#</b></td><td {td}><b>Game</b></td><td {td}><b>Close</b></td><td {td}><b>40 numbers</b></td></tr>'
        + ''.join(f'<tr{" style=background:#f6f6f6" if n % 2 == 0 else ""}><td {td}>{n}</td><td {td}><b>{name}</b></td><td {td}>{close}</td>'
                  f'<td {td}><span style="font-family:monospace">{nums}</span></td></tr>' for n, name, close, nums, s in rows)
        + '</table><p style="color:#777;font-size:12px">Sent automatically by your laptop (DAY-24).</p></div>')
text = f'{title}\n24 games in the MS app order\n\n' + '\n\n'.join(f'{n}. {name} (close {close})\n{nums}' for n, name, close, nums, s in rows)
if DRY: print(title); print(text[:400]); print('PDF:', pdf); sys.exit()
cfg = {}
for l in open(os.path.expanduser('~/.config/day24/send.env')):
    if '=' in l and not l.strip().startswith('#'): k, v = l.split('=', 1); cfg[k.strip()] = v.strip()
m = EmailMessage(); m['Subject'] = title; m['From'] = cfg['MAIL_USER']; m['To'] = cfg['MAIL_TO']; m.set_content(text); m.add_alternative(html, subtype='html')
m.add_attachment(open(pdf, 'rb').read(), maintype='application', subtype='pdf', filename=f'DAY24_ENTRY_SHEET_{DAY}.pdf')
with smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=30) as s: s.login(cfg['MAIL_USER'], cfg['MAIL_APP_PASSWORD']); s.send_message(m)
print(f'entry sheet sent: {title}')
