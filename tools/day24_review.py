"""DAILY REVIEW (user 2026-12-03: 'investigate each round - why missed, how to fix, improve; record + watcher; only job: boost results').
For a finished DAY: every set's result, its rank in the live and Team A 1-100 order, near misses, how the result relates to the
previous results (repeat / reverse / cut / one digit step), the day's checks (lists made before the results, site warnings), and the
RUNNING RECORD over all reviewed days.  Changes are only RECOMMENDED when the record meets rules fixed in advance (below) - one day
is mostly chance and must never change the model by itself.
Saved to day24/reviews/DAY.md and emailed.  Usage: python3 tools/day24_review.py DAY [--dry]

PRE-SET RULES (2026-12-03, before any review):
 R1 Team A replaces live for the 24 sets only if, over >= 30 reviewed days, Team A passes more with paired z >= +2.
 R2 A set is flagged 'check data' if over >= 20 days its live pass rate is below 25% (chance 40%) - a sign of wrong data/alignment.
 R3 Near misses (rank 41-50) are only reported: the list stays 40 numbers (user's hard rule).
 R4 A relation (repeat / reverse / cut / step) is flagged as a lead only if, over >= 30 days, results with it rank in the bottom 60
    in more than 70% of cases (it would mean the model under-rates that relation); a flagged lead is then tested on the 24 sets'
    full history (walk-forward) before anything changes."""
import sys, os, json, re, glob, math, datetime, smtplib, subprocess
from email.message import EmailMessage
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, 'tools')
import importlib.util as _u
_sp = _u.spec_from_file_location('day24', 'tools/day24.py'); d = _u.module_from_spec(_sp); _a = sys.argv; sys.argv = ['x']; _sp.loader.exec_module(d); sys.argv = _a
DAY = sys.argv[1]; DRY = '--dry' in sys.argv; os.makedirs('day24/reviews', exist_ok=True)
nice = lambda x: datetime.date.fromisoformat(x).strftime('%A %d %b %Y')
def rankings(day):
    """Full 1-100 orders of DAY's lists (stored since 2026-12-03 evening; older days rebuilt from the chart before the result)."""
    T = json.load(open(f'day24/lists/{day}.json'))
    if all('rank100' in T[s] for s in d.SETS): return T
    cut = {}
    for s in d.SETS:
        flat = [t for r in d.rows(s) for t in r]; keep, k = [], 0
        for t in flat:
            if k >= T[s]['n_results']: break
            keep.append(t); k += re.fullmatch(r'\d\d', t) is not None
        cut[s] = [keep[i:i + 7] for i in range(0, len(keep), 7)]
    old = d.rows; d.rows = lambda s: cut[s]
    try:
        with ThreadPoolExecutor(4) as ex: L = dict(ex.map(d.page_inputs, d.SETS))
    finally: d.rows = old
    subprocess.run(['git', 'checkout', '--', 'rrr_records'], stderr=subprocess.DEVNULL)
    for s in d.SETS:
        T[s]['rank100'], T[s]['rankA100'] = L[s][0], L[s][1]
        T[s]['rank_exact'] = L[s][0][:40] == T[s]['list']        # False = chart rebuilt since the list was made (ranks approximate)
    json.dump(T, open(f'day24/lists/{day}.json', 'w'), indent=0)
    return T
def relation(prev, v):
    if not prev: return []
    ep = prev[-1]; out = []
    if v == ep: out.append('repeat of last')
    if v == ep % 10 * 10 + ep // 10 and v != ep: out.append('reverse of last')
    if v == (ep // 10 + 5) % 10 * 10 + (ep % 10 + 5) % 10: out.append('cut of last')
    dt, du = (v // 10 - ep // 10) % 10, (v % 10 - ep % 10) % 10
    if v != ep and dt in (0, 1, 9) and du in (0, 1, 9): out.append('one step from last')
    if v in prev[-7:-1]: out.append('seen in last 7')
    return out
T = rankings(DAY); rows, P, PA, N = [], 0, 0, 0
for s in d.SETS:
    r = T[s]; v = r.get('result')
    if v in (None, '**'): rows.append((s, '-', None, None, d.off_label(s, DAY) if v == '**' else 'not scored', [])); continue
    v = int(v); lr = r['rank100'].index(v) + 1; ar = r['rankA100'].index(v) + 1; N += 1; P += v in r['list']; PA += v in r.get('listA', [])   # pass/miss from the real lists
    hist = [int(x) for x in d.results(s)[:r['n_results']]]
    rows.append((s, f'{v:02d}', lr, ar, 'PASS' if v in r['list'] else ('near miss' if lr <= 50 else 'MISS'), relation(hist, v)))
# running record over all days with a review file or rankings
REC = []
for f in sorted(glob.glob('day24/lists/20??-??-??.json')):
    dd = os.path.basename(f)[:-5]
    if dd > DAY: continue
    TT = rankings(dd) if dd == DAY else json.load(open(f))
    for s in d.SETS:
        x = TT[s]
        if x.get('result') in (None, '**') or 'rank100' not in x: continue
        v = int(x['result']); hist = [int(y) for y in d.results(s)[:x['n_results']]]
        REC.append(dict(day=dd, set=s, lr=x['rank100'].index(v) + 1, ar=x['rankA100'].index(v) + 1, rel=relation(hist, v), lp=v in x['list'], ap=v in x.get('listA', [])))
days = sorted({x['day'] for x in REC}); n = len(REC)
lp = sum(x['lp'] for x in REC); ap = sum(x['ap'] for x in REC)
b = sum(x['ap'] and not x['lp'] for x in REC); c = sum(x['lp'] and not x['ap'] for x in REC); z = (b - c) / math.sqrt(b + c) if b + c else 0
near = sum(40 < x['lr'] <= 50 for x in REC)
bands = [sum(lo < x['lr'] <= hi for x in REC) for lo, hi in ((0, 10), (10, 20), (20, 30), (30, 40), (40, 50), (50, 100))]
per = {}
for x in REC: per.setdefault(x['set'], []).append(x['lp'])
rel_stats = {}
for x in REC:
    for k in x['rel']: rel_stats.setdefault(k, []).append(x['lr'])
# recommendations by the pre-set rules
rec = []
rec.append(f"R1 Team A v live: {len(days)} day(s), Team A {ap} v live {lp} passes of {n} (only A {b} / only live {c}, z {z:+.2f}) -> "
           + ('SWITCH RECOMMENDED - ask the user' if len(days) >= 30 and z >= 2 else f'no change (needs 30+ days and z >= +2)'))
low = [s for s, h in per.items() if len(h) >= 20 and sum(h) / len(h) < 0.25]
rec.append('R2 data check: ' + (f'sets {" ".join(low)} pass < 25% over 20+ days - CHECK THEIR DATA/ALIGNMENT' if low else 'no set flagged (needs 20+ days of a set below 25%)'))
rec.append(f'R3 near misses (rank 41-50): {near} of {n} ({100 * near / n:.1f}% v about 10% expected) - reported only, list stays 40' if n else 'R3 near misses: no data yet')
leads = [k for k, v in rel_stats.items() if len(days) >= 30 and len(v) >= 30 and sum(r > 40 for r in v) / len(v) > 0.7]
rec.append('R4 leads: ' + (f'{", ".join(leads)} - to be tested walk-forward on the 24 sets before any change' if leads else 'none (needs 30+ days and 30+ cases of a relation ranking low)'))
checks = []
made = T.get('_made_at', '?'); checks.append(f'Lists of {DAY} fixed at {made} (from results up to the day before each result).')
approx = [s for s in d.SETS if T[s].get('rank_exact') is False]
if approx: checks.append(f'Ranks approximate for sets {" ".join(approx)} (their charts were rebuilt from the sites after the lists were made; pass/miss is exact).')
nores = [s for s, *_ , st, _r in [(r[0], r[4], r[5]) for r in rows] if st.startswith('closed') or st == 'not scored']
alerts = sum(open(f).read().count('alert mailed') for f in ('day24/watch.log', 'day24/cron.log') if os.path.exists(f))
checks.append(f'Sets closed today (their day off): {" ".join(nores) or "none"}.  Warning emails so far: {alerts}.')
md = [f'# DAY-24 DAILY REVIEW – {nice(DAY)}', '', f'**Live SUPREME-40: {P} of {N} passed · Team A: {PA} of {N} · target 18+ · chance about {0.4 * N:.1f}**', '',
      '## Every set', '', '| Set | Name | Result | Live rank (1-100) | Team A rank | Outcome | Result relation to the previous results |', '|---|---|---|---|---|---|---|']
for s, v, lr, ar, st, rel in rows: md.append(f"| {s} | {d.NAMES.get(s, '')} | {v} | {lr or '-'} | {ar or '-'} | {st} | {', '.join(rel) or '-'} |")
mis = [r for r in rows if r[4] in ('MISS', 'near miss')]
md += ['', '## Why the misses happened', '']
if mis:
    md.append(f"{len(mis)} miss(es): ranks {', '.join(str(r[2]) for r in mis)}. Near misses (41-50): {sum(r[4] == 'near miss' for r in mis)}. "
              f"Team A would have held {sum(int(r[1]) in T[r[0]].get('listA', []) for r in mis)} of them. Relations among misses: "
              + (', '.join(sorted({k for r in mis for k in r[5]})) or 'none') + '.')
    md.append('A single day cannot show a cause: misses spread over ranks 41-100 are what chance looks like. The running record below decides.')
else: md.append('No misses.')
md += ['', f'## Running record ({len(days)} day(s), {n} results)', '', f'- Live passes {lp} of {n} ({100 * lp / n:.1f}% v 40% chance)' if n else '- no data',
       f'- Team A passes {ap} of {n}' if n else '', f"- Where the results ranked (live): 1-10 {bands[0]}, 11-20 {bands[1]}, 21-30 {bands[2]}, 31-40 {bands[3]}, 41-50 {bands[4]}, 51-100 {bands[5]}",
       '- Per set (live passes): ' + ' · '.join(f'{s} {sum(h)}/{len(h)}' for s, h in sorted(per.items())),
       '', '## Fix / leak / gap / boost checks (rules fixed in advance)', ''] + [f'- {x}' for x in rec] + ['', '## Data checks', ''] + [f'- {x}' for x in checks]
txt = '\n'.join(md); open(f'day24/reviews/{DAY}.md', 'w').write(txt + '\n')
if DRY: print(txt); sys.exit()
cfg = {}
for l in open(os.path.expanduser('~/.config/day24/send.env')):
    if '=' in l and not l.strip().startswith('#'): k, v = l.split('=', 1); cfg[k.strip()] = v.strip()
m = EmailMessage(); m['Subject'] = f'🔎 DAY-24 DAILY REVIEW – {nice(DAY)}: live {P}/{N}, Team A {PA}/{N}'; m['From'] = cfg['MAIL_USER']; m['To'] = cfg['MAIL_TO']
m.set_content(txt)
with smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=30) as smtp: smtp.login(cfg['MAIL_USER'], cfg['MAIL_APP_PASSWORD']); smtp.send_message(__import__("mailtime").stamp(m))
print('review sent:', m['Subject'])
