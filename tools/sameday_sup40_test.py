"""Same-day family rule on SUPREME-40 (fair): for later family sets, push down numbers that share a digit with the earlier
same-day family result(s).  Strength w chosen on OLDER rounds only, judged on the LAST YEAR (dates >= 2025-12-10)."""
import os, sys, pickle, datetime, numpy as np, contextlib, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    from sameday_align import dated, d
C = '/home/khazakhan/.cache/datascinceanal'
S = pickle.load(open(f'{C}/sup40_oof.pkl', 'rb')); P = S['P']; K = S['k'].astype(int); R = S['res'].astype(int)
DT = {s: dated(s) for s in d.SETS}
def round_dates(k):
    """dates for the oof rounds of set k: match its result sequence inside the dated chart."""
    s = f'{k:02d}'; ix = np.where(K == k)[0]; seq = list(R[ix])
    dv = [(t, int(v)) for t, v in sorted(DT[s].items()) if v.isdigit()]; vals = [v for _, v in dv]
    best = (-1, 0)
    for o in range(-(len(seq) - 1), len(vals)):              # o = position in the chart of the first oof round (may be partial)
        m = sum(1 for j in range(max(0, -o), min(len(seq), len(vals) - o)) if vals[o + j] == seq[j])
        if m > best[0]: best = (m, o)
        if m == len(seq): break
    m, o = best
    return ix, [dv[o + j][0] if 0 <= o + j < len(dv) else None for j in range(len(seq))], m / len(seq)
FAM = {'13': ['04'], '24': ['13', '04'], '14': ['02'], '17': ['11']}
cut = datetime.date(2025, 12, 10)
rank = np.argsort(np.argsort(-P, axis=1, kind='stable'), axis=1)
num = np.arange(100)
print('| set | rounds with earlier result | match quality | w chosen on older | older: SUP40 -> rule | LAST YEAR: SUP40 -> rule | last-year rounds |\n|---|---|---|---|---|---|---|')
tot = {'base': 0, 'rule': 0, 'n': 0}
for later, earl in FAM.items():
    ix, dates, q = round_dates(int(later))
    rows = []
    for i, t in zip(ix, dates):
        if t is None: continue
        ev = [DT[e].get(t) for e in earl]; ev = [int(v) for v in ev if v and v.isdigit()]
        if not ev: continue
        dig = set(x for v in ev for x in (v // 10, v % 10))
        sh = np.array([(n // 10 in dig) or (n % 10 in dig) for n in num])
        rows.append((i, t, sh))
    def rate(w, cond):
        h = n = 0
        for i, t, sh in rows:
            if not cond(t): continue
            sc = -rank[i] - w * sh; top = np.argsort(-sc, kind='stable')[:40]; h += R[i] in top; n += 1
        return h, n
    W = [0, 2, 5, 10, 20, 40, 100]
    old = {w: rate(w, lambda t: t < cut) for w in W}; wb = max(W, key=lambda w: old[w][0])
    b0, n0 = rate(0, lambda t: t >= cut); b1, _ = rate(wb, lambda t: t >= cut)
    tot['base'] += b0; tot['rule'] += b1; tot['n'] += n0
    print(f'| {later} {d.NAMES[later]} | {len(rows)} | {100*q:.0f}% | {wb} | {100*old[0][0]/old[0][1]:.2f}% -> {100*old[wb][0]/old[wb][1]:.2f}% | **{100*b0/max(n0,1):.2f}% -> {100*b1/max(n0,1):.2f}%** | {n0} |')
print(f'\nLAST YEAR, all 4 sets: SUPREME-40 {tot["base"]} -> rule {tot["rule"]} of {tot["n"]} ({100*(tot["rule"]-tot["base"])/max(tot["n"],1):+.2f} pts)')
