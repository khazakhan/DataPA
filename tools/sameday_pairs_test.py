"""EVERY same-day pair A -> B (user 2026-12-13 'check other same-day set pairs').  A must CLOSE before B OPENS (app_order.json),
so B's list could be renewed in time.  Rules for B's SUPREME-40 order, using A's same-day result a:
  avoid / prefer numbers sharing a digit with a;  avoid numbers sharing a CUT digit of a;  avoid OPEN==a's digits;  avoid CLOSE==a's digits.
Strength w (incl. the rule's sign) chosen on OLDER rounds only, judged on the LAST YEAR (dates >= 2025-12-10).  Many tries ->
a pair is trusted only if older gain is significant (z >= 3) AND last year gains.  Sets with date match < 90% skipped.
python3 tools/sameday_pairs_test.py -> spl/sameday_pairs_test.md"""
import os, sys, json, datetime, numpy as np, contextlib, io, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    from sameday_align import dated, d
    from sameday_sup40_test import round_dates, rank, R
DT = {s: dated(s) for s in d.SETS}; CUT = datetime.date(2025, 12, 10)
tm = lambda x: datetime.datetime.strptime(x, '%I:%M %p').time()
AO = {o['set']: (tm(o['open']), tm(o['close'])) for o in json.load(open('day24/app_order.json')) if o.get('open') and o.get('close')}
num = np.arange(100); T_, U_ = num // 10, num % 10
RULES = {'avoid/prefer digits': lambda a: np.isin(T_, [a // 10, a % 10]) | np.isin(U_, [a // 10, a % 10]),
         'avoid/prefer CUT digits': lambda a: np.isin(T_, [(a // 10 + 5) % 10, (a % 10 + 5) % 10]) | np.isin(U_, [(a // 10 + 5) % 10, (a % 10 + 5) % 10]),
         'OPEN = a digit': lambda a: np.isin(T_, [a // 10, a % 10]),
         'CLOSE = a digit': lambda a: np.isin(U_, [a // 10, a % 10])}
W = [-100, -20, -5, -2, 0, 2, 5, 20, 100]
rows = []; Qok = {}
for k in range(1, 25):
    B = f'{k:02d}'; ix, dates, q = round_dates(k); Qok[B] = q
    if q < 0.9 or B not in AO: continue
    for A in d.SETS:
        if A == B or A not in AO or not AO[A][1] <= AO[B][0]: continue
        data = [(i, t, int(DT[A][t])) for i, t in zip(ix, dates) if t is not None and (DT[A].get(t) or '').isdigit()]
        if len(data) < 300: continue
        for rn, f in RULES.items():
            # per round: is the result inside the top 40 for each w (vectorised over W)
            old_m = np.array([t < CUT for i, t, a in data]); hits = np.zeros((len(data), len(W)), bool)
            for j, (i, t, a) in enumerate(data):
                m = f(a); r = R[i]
                for wi, w in enumerate(W):
                    sc = rank[i] + w * m; hits[j, wi] = (sc < sc[r]).sum() + ((sc == sc[r]) & (num < r)).sum() < 40   # stable order = tie by number
            o = hits[old_m].sum(0); w0 = W.index(0); wi_b = max(range(len(W)), key=lambda q: (o[q], -abs(W[q]))); wb = W[wi_b]
            n0 = int(old_m.sum()); b0 = int(o[w0])
            dp = int((hits[old_m, wi_b] & ~hits[old_m, w0]).sum()); dm = int((~hits[old_m, wi_b] & hits[old_m, w0]).sum())
            z = (dp - dm) / math.sqrt(dp + dm) if dp + dm else 0          # paired sign test on the rounds that change
            y0 = int(hits[~old_m, w0].sum()); y1 = int(hits[~old_m, wi_b].sum()); yn = int((~old_m).sum())
            o = {wb: (int(o[wi_b]), n0), 0: (b0, n0)}
            rows.append(dict(A=A, B=B, rule=rn, w=wb, old=(b0, o[wb][0], n0), ly=(y0, y1, yn), z=z))
    print(B, 'done', len(rows), flush=True)
# z = paired sign test on OLDER rounds whose pass/miss changes (wins - losses) / sqrt(wins + losses)
rows.sort(key=lambda r: -r['z'])
pc = lambda a, n: 100 * a / max(n, 1)
out = ['# Every same-day pair A → B (A closes before B opens) – fair test on SUPREME-40', '',
       f'{len({(r["A"], r["B"]) for r in rows})} pairs × 4 rules. w chosen on OLDER years, judged on LAST YEAR (from 10 Dec 2025). '
       'Skipped (date match < 90%): ' + ', '.join(s for s, q in Qok.items() if q < 0.9), '',
       '## Top 25 pair-rules by older-years strength', '',
       '| A → B | rule | w | older: SUP40 → rule | z (older) | **LAST YEAR: SUP40 → rule** | last-year rounds |', '|---|---|---|---|---|---|---|']
for r in rows[:25]:
    b0, b1, n0 = r['old']; y0, y1, yn = r['ly']
    out.append(f"| {r['A']} {d.NAMES[r['A']]} → {r['B']} {d.NAMES[r['B']]} | {r['rule']} | {r['w']} | {pc(b0, n0):.2f} → {pc(b1, n0):.2f}% | {r['z']:.1f} | **{pc(y0, yn):.2f} → {pc(y1, yn):.2f}%** ({y1 - y0:+d}) | {yn} |")
strong = [r for r in rows if r['z'] >= 3]
ok = [r for r in strong if r['ly'][1] > r['ly'][0]]
gl = sum(r['ly'][1] - r['ly'][0] for r in rows if r['w']); nl = sum(1 for r in rows if r['w'])
out += ['', f'Pair-rules with z ≥ 3 on older years: {len(strong)}; of these, gain on LAST YEAR: {len(ok)}.',
        f'All {len(rows)} pair-rules with a chosen w ≠ 0 ({nl}): total last-year change {gl:+d} rounds (luck ≈ 0).', '',
        '## Trusted (z ≥ 3 older AND gain last year)', ''] + [f"- {r['A']} {d.NAMES[r['A']]} → {r['B']} {d.NAMES[r['B']]}: {r['rule']} (w {r['w']}), last year {pc(r['ly'][0], r['ly'][2]):.2f} → {pc(r['ly'][1], r['ly'][2]):.2f}% ({r['ly'][1]-r['ly'][0]:+d} of {r['ly'][2]})" for r in ok]
open('spl/sameday_pairs_test.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
