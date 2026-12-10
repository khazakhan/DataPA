"""Day-complete email (user 2026-12-03): when all 24 results of DAY are in, one neat email with DAY's final results and the
NEXT day's new lists.  Usage: python3 tools/day24_final.py DAY [--dry]   (settings: ~/.config/day24/send.env)"""
import sys, os, json, datetime, smtplib
from email.message import EmailMessage
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, 'tools')
import importlib.util as _u
_sp = _u.spec_from_file_location('day24', 'tools/day24.py'); d = _u.module_from_spec(_sp); _a = sys.argv; sys.argv = ['x']; _sp.loader.exec_module(d); sys.argv = _a
cfg = {}
for l in open(os.path.expanduser('~/.config/day24/send.env')):
    if '=' in l and not l.strip().startswith('#'): k, v = l.split('=', 1); cfg[k.strip()] = v.strip()
DAY = sys.argv[1]; DRY = '--dry' in sys.argv
NXT = (datetime.date.fromisoformat(DAY) + datetime.timedelta(days=1)).isoformat()
nice = lambda x: datetime.date.fromisoformat(x).strftime('%A %d %b %Y')
T = json.load(open(f'day24/lists/{DAY}.json')); N = json.load(open(f'day24/lists/{NXT}.json')) if os.path.exists(f'day24/lists/{NXT}.json') else None
res, p, n, pa = [], 0, 0, 0
for s in d.SETS:
    r = T[s]; v = r.get('result'); L = r['list']; LA = r.get('listA', [])
    if v in (None, '**'): res.append((s, '-', 'NO RESULT', '', '')); continue
    v = int(v); hit = v in L; p += hit; n += 1; pa += v in LA
    res.append((s, f'{v:02d}', 'PASS' if hit else 'MISS', f'rank {L.index(v) + 1}' if hit else '', 'PASS' if v in LA else ('MISS' if LA else '')))
X = T.get('extras', {}); xp = sum(1 for r in X.values() if r.get('result') not in (None, '**') and int(r['result']) in r['listA'])
xn = sum(1 for r in X.values() if r.get('result') not in (None, '**'))
subject = f"{'✅' if p >= 18 else '📊'} DAY-24 FINAL RESULT – {nice(DAY)}: {p} of {n} passed" + (f" | New lists for {nice(NXT)}" if N else '')
td = ''   # 2026-12-10 size: borders come from the <table border> attribute (Gmail clips emails over ~102 KB)
def tr(cells, bg=''): return '<tr' + (f' style="background:{bg}"' if bg and bg.lower() not in ('#fff', '#ffffff') else '') + '>' + ''.join(f'<td>{c}</td>' for c in cells) + '</tr>'
rows = ''.join(tr([s, d.NAMES.get(s, ''), f'<b>{v}</b>', f'<b>{st}</b> {rk}', ta], '#e3f6e3' if st == 'PASS' else '#fbe4e4' if st == 'MISS' else '#eee')
               for s, v, st, rk, ta in res)
xrows = ''.join(tr([r['name'], f"<b>{int(r['result']):02d}</b>" if r.get('result') not in (None, '**') else '-',
                    ('<b>PASS</b>' if int(r['result']) in r['listA'] else '<b>MISS</b>') if r.get('result') not in (None, '**') else 'waiting'])
                for r in X.values())
nrows = ''
if N:
    nrows = ''.join(tr([s, d.NAMES.get(s, ''), N[s]['after'], f'<span style="font-family:monospace">{" ".join(f"{v:02d}" for v in sorted(N[s]["list"]))}</span>']) for s in d.SETS)
    nx = N.get('extras', {})
    nxrows = ''.join(tr([r['name'], r['after'], f'<span style="font-family:monospace">{" ".join(f"{v:02d}" for v in sorted(r["listA"]))}</span>']) for r in nx.values())
try:
    _sp = _u.spec_from_file_location('spl_daily', 'tools/spl_daily.py'); spl = _u.module_from_spec(_sp); _sp.loader.exec_module(spl); SPLH, SPLT = spl.html_section(DAY)
except Exception as e: SPLH, SPLT = f'<p><i>SPL section not available ({e})</i></p>', ''
def scoreboard():   # user 2026-12-11: "satisfactory to people by seeing the results daily" -> every live day + running total vs chance (all days, none hidden)
    import glob
    H = []
    for f in sorted(glob.glob('day24/lists/20??-??-??.json')):
        dd = os.path.basename(f)[:10]
        if dd > DAY: continue
        TT = json.load(open(f)); q = k = 0
        for s_ in d.SETS:
            r_ = TT.get(s_) or {}; v_ = r_.get('result')
            if v_ in (None, '**') or not r_.get('list'): continue
            k += 1; q += int(v_) in r_['list']
        if k: H.append((dd, q, k))
    if not H: return ''
    tp = sum(x[1] for x in H); tk = sum(x[2] for x in H); ch = 0.4 * tk
    bars = ''.join(f'<td style="vertical-align:bottom;text-align:center;padding:0 3px;font-size:11px"><b>{q}</b>'
                   f'<div style="width:26px;height:{q * 5}px;background:{"#2e9e5b" if q > 0.4 * k else "#e0a040"};border-radius:3px 3px 0 0;margin:2px auto 0"></div>'
                   f'<div style="color:#666">{datetime.date.fromisoformat(dd).strftime("%d")}</div></td>' for dd, q, k in H[-21:])
    return (f'<table cellpadding="0" cellspacing="0" style="margin:6px 0 12px;border:1px solid #cdd6e4;border-radius:8px;border-collapse:separate"><tr><td style="padding:10px 14px">'
            f'<b style="font-size:15px;color:#1f3b63">📈 LIVE SCOREBOARD – every day since {datetime.date.fromisoformat(H[0][0]).strftime("%d %b")} (no day left out)</b><br>'
            f'<span style="font-size:14px">Sets passed: <b>{tp} of {tk} ({100 * tp / tk:.1f}%)</b> · chance with 40 numbers would give about <b>{ch:.0f}</b> · '
            f'<b style="color:{"#0a6b2b" if tp >= ch else "#9b1c1c"}">{tp - ch:+.0f} passes vs chance</b> over {len(H)} days</span>'
            f'<table cellpadding="0" cellspacing="0" style="margin-top:8px"><tr>{bars}</tr></table>'
            f'<span style="font-size:11px;color:#666">Bars = passes per day (green = above chance for that day, orange = below). '
            f'What to expect honestly: a normal day is 8-12 of 24; 13+ about 1 day in 4-5; 7 or fewer about 1 day in 10. Judge by the running total, not one day.</span>'
            f'</td></tr></table>')
html = f"""<div style="font-family:Arial,sans-serif;font-size:14px">
<h2 style="margin:0">DAY-24 FINAL RESULT</h2><div style="font-size:16px;color:#444">{nice(DAY)}</div>
<table style="margin:12px 0;border-collapse:collapse"><tr>
<td style="padding:10px 16px;background:#e3f6e3;border-radius:6px"><b style="font-size:22px">{p} of {n}</b><br>sets passed (SUPREME-40)</td>
<td style="width:10px"></td><td style="padding:10px 16px;background:#eef;border-radius:6px"><b style="font-size:22px">{pa}</b><br>Team A passes</td>
<td style="width:10px"></td><td style="padding:10px 16px;background:#f4f4f4;border-radius:6px">normal day <b>8-12</b> of 24<br>chance with 40 numbers about 9.6</td></tr></table>
{scoreboard()}
<h3>Results – {nice(DAY)}</h3><table border="1" cellpadding="5" style="border-collapse:collapse;border-color:#bbb">{tr(['<b>Set</b>', '<b>Name</b>', '<b>Result</b>', '<b>SUPREME-40</b>', '<b>Team A</b>'], '#dfe8f5')}{rows}</table>
{f'<h3>Extra charts (Team A) – {xp} of {xn} passed</h3><table border="1" cellpadding="5" style="border-collapse:collapse;border-color:#bbb">' + tr(['<b>Chart</b>', '<b>Result</b>', '<b>Team A</b>'], '#dfe8f5') + xrows + '</table>' if X else ''}
{f'<h3 style="margin-top:22px">New lists for {nice(NXT)} (40 numbers each)</h3><table border="1" cellpadding="5" style="border-collapse:collapse;border-color:#bbb">' + tr(['<b>Set</b>', '<b>Name</b>', '<b>After</b>', '<b>40 numbers</b>'], '#dfe8f5') + nrows + '</table>' if N else '<p><i>Next day lists not made yet.</i></p>'}
{f'<h3>Extra charts – new Team A lists for {nice(NXT)}</h3><table border="1" cellpadding="5" style="border-collapse:collapse;border-color:#bbb">' + tr(['<b>Chart</b>', '<b>After</b>', '<b>40 numbers</b>'], '#dfe8f5') + nxrows + '</table>' if N and N.get('extras') else ''}
{SPLH}
<p style="color:#777;font-size:12px">Sent automatically by your laptop (DAY-24). No result is promised.</p></div>"""
text = f"DAY-24 FINAL RESULT - {nice(DAY)}\n{p} of {n} sets passed (Team A {pa}); target 18+\n\n" + '\n'.join(
    f'Set {s} {d.NAMES.get(s, "")}: {v} {st} {rk}' for s, v, st, rk, _ in res) + (f'\n\nNew lists for {nice(NXT)}:\n' + '\n'.join(
    f'Set {s} {d.NAMES.get(s, "")} (after {N[s]["after"]}): ' + ' '.join(f'{v:02d}' for v in sorted(N[s]['list'])) for s in d.SETS) if N else '') + SPLT
if DRY: print(subject); print(text[:600]); open(os.path.expanduser('~/.cache/day24_final_preview.html'), 'w').write(html); sys.exit()
m = EmailMessage(); m['Subject'] = subject; m['From'] = cfg['MAIL_USER']; m['To'] = cfg['MAIL_TO']; m.set_content(text); m.add_alternative(html, subtype='html')
with smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=30) as smtp: smtp.login(cfg['MAIL_USER'], cfg['MAIL_APP_PASSWORD']); smtp.send_message(__import__("mailtime").stamp(m))
print(f'final email sent: {subject}')
