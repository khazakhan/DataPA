"""SUPREME-40 boost, two untested ideas (user 2026-12-02).  Rules written before the run.
A. SAME-DAY LINK: does one chart's result (equal / reverse / full cut) stand on another chart at a fixed day offset?  Every pair, every
   offset with 300+ shared days; found on chart a's first 60% (Poisson p < 1e-9), PASS only if p < 1e-3 on the last 40%.
   Positive control: Sets 13 / 24 share 565 results, so the scan must find that pair (not counted as a pass).
B. ROUND GRADE (walk-forward, past only): B1 past 200 SUPREME-40 rounds of the chart, top third v rest; B2 chart repeat rate so far < 0.6%
   v rest; B3 both.  Cut of B1 from Sets 1-12.  PASS = held rate better with z >= 2 on 1-12 AND 13-24 AND 25-29.
Usage: as sup40_future_test.py (same 7 arguments)."""
import sys, io, contextlib, math, json, numpy as np
from scipy.stats import poisson
src = open('tools/sup40_future_test.py').read(); g = {'__name__': 'x'}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, 'ft', 'exec'), g)
D = g['a'][7]; H, K, P = [g['main'][0]], [g['keep_rk']], [np.array(g['pos'])]; SQ = dict(g['SQ'])
G = {}                                                                          # day grids: week row * 7 + column
for k in range(1, 30):
    f = f'{D}/s{k}.txt' if k in (25, 26) else f'holdout_sets/set{k:02d}.txt'
    G[k] = [(i * 7 + c, int(t)) for i, l in enumerate(x for x in open(f) if x.strip()) for c, t in enumerate(l.split()) if t.isdigit()]
for k in (25, 26):
    SQ[k] = [int(t) if t.isdigit() else None for t in open(f'{D}/s{k}.txt').read().split()]
    R = [r for r in sorted(map(json.loads, open(f'{D}/s{k}_inputs.jsonl')), key=lambda r: r['j']) if r['pool'] and r['o'] and r['c'] and len(r['pool']) >= 40]
    P.append(np.array([r['pos'] for r in R])); K.append(np.full(len(R), k)); H.append(g['w'][g['rk'] == k])
H, K, P = map(np.concatenate, (H, K, P)); print(f'check: 1-24 {100*H[K<25].mean():.2f}, 25-26 {100*H[(K==25)|(K==26)].mean():.2f}, 27-29 {100*H[K>26].mean():.2f}\n')
print('# B. Round grade\n\n| Grade | Sets | graded n | held | rest n | held | z |\n|---|---|---|---|---|---|---|')
past = np.full(len(H), np.nan); rep = np.full(len(H), np.nan)
for k in np.unique(K):
    J = np.where(K == k)[0]; J = J[np.argsort(P[J])]; h = np.r_[0, np.cumsum(H[J])]
    for x in range(200, len(J)): past[J[x]] = (h[x] - h[x - 200]) / 200
    v = np.array([-1 if t is None else t for t in SQ[k]]); e, n, r, last, cum = 0, 0, 0, None, []
    for t in v:
        cum.append(r / n if n >= 200 else np.nan)
        if t >= 0:
            if last is not None: n += 1; r += t == last
            last = t
    rep[J] = np.array(cum)[P[J]]
cut = np.nanquantile(past[K <= 12], 2 / 3); ok = ~np.isnan(past) & ~np.isnan(rep)
for nm, s in (('B1 past 200 >= %.3f' % cut, past >= cut), ('B2 repeat < 0.6%', rep < .006), ('B3 both', (past >= cut) & (rep < .006))):
    zs = []
    for l, m in (('1-12', K <= 12), ('13-24', (K > 12) & (K < 25)), ('25-29', K > 24)):
        a, b = H[ok & m & s], H[ok & m & ~s]; p = H[ok & m].mean(); z = (a.mean() - b.mean()) / math.sqrt(p * (1 - p) * (1 / len(a) + 1 / len(b))); zs.append(z)
        print(f'| {nm} | {l} | {len(a)} | {100*a.mean():.2f}% | {len(b)} | {100*b.mean():.2f}% | {z:+.2f} |')
    print(f'| **{nm}** | | | | | | **{"PASS" if min(zs) >= 2 else "FAIL"}** |')
print('\n# A. Same-day link\n'); N = 16384; V = np.arange(100); rel = {'equal': V, 'reverse': V % 10 * 10 + V // 10, 'cut': (V + 50) % 100 // 10 * 10 + (V % 10 + 5) % 10}
def cube(d): m = np.zeros((100, N), np.float32); [m.__setitem__((v, p), 1) for p, v in d]; return np.fft.rfft(m, axis=1).astype(np.complex64)
assert max(p for k in G for p, _ in G[k]) < N // 2
def pr(x): m = np.zeros(N, np.float32); m[[p for p, _ in x]] = 1; return np.fft.rfft(m)
tests = 0; out = []
half = {k: G[k][:int(.6 * len(G[k]))] for k in G}; F = {k: cube(G[k]) for k in G}; B = {k: pr(G[k]) for k in G}
for i in G:
    A = cube(half[i]); a_ = pr(half[i])
    for j in G:
        if i == j: continue
        n = np.rint(np.fft.irfft(a_.conj() * B[j], N)); ok = n >= 300; tests += 3 * int(ok.sum())
        for nm, q in rel.items():
            c = np.rint(np.fft.irfft((A.conj() * F[j][q]).sum(0), N)); pv = np.where(ok, poisson.sf(c - 1, np.maximum(n, 1) * .01), 1)
            for s in np.where(pv < 1e-9)[0]:
                L = int(s) - (N if s > N // 2 else 0); d = dict(G[j]); late = [(v, d[p + L]) for p, v in G[i][len(half[i]):] if p + L in d]
                c2 = sum(q[v] == u for v, u in late); p2 = poisson.sf(c2 - 1, max(1, len(late)) * .01); out.append((pv[s], f'Set {i} -> Set {j}, {nm}, offset {L:+d} days: first 60% {int(c[s])} of {int(n[s])}, last 40% {c2} of {len(late)}, p {p2:.2g}', p2 < 1e-3 and {i, j} != {13, 24}, {i, j} == {13, 24}))
        best = None
print(f'{tests:,} pair-offset-relation tests; found p < 1e-9: {len(out)}; control 13/24 found: {any(o[3] for o in out)}')
for o in sorted(out)[:15]: print('-', o[1], 'PASS' if o[2] else '(control)' if o[3] else 'fail')
print('\nVERDICT A:', 'PASS' if any(o[2] for o in out) else 'FAIL - no chart predicts another')
