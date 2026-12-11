"""ALL earlier same-day results as extra input for SUPREME-40 (user 2026-12-11 'test all earlier same-day results').
Time order within a day = set order 01..24.  For every round of set k (dated), earlier = results of sets < k on the same date.
Per-number features: SUPREME rank, # earlier results equal to n, with tens == n tens, with units == n units, holding n's tens
digit anywhere, holding n's units digit anywhere, family-earlier shares a digit (0/1), has family earlier, # earlier results.
Second stage HGB: 4 folds by sets (trained on OTHER sets, OLDER rounds only); judged on LAST YEAR (dates >= 2025-12-10).
Only sets whose rounds match their dated chart >= 90%.  Writes spl/sameday_all_test.md."""
import os, sys, pickle, datetime, numpy as np, contextlib, io, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    from sameday_align import dated, d
    from sameday_sup40_test import round_dates, rank, R, K
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
t0 = time.time(); DT = {s: dated(s) for s in d.SETS}; CUT = datetime.date(2025, 12, 10)
FAMP = {'07': ['01'], '22': ['07', '01'], '14': ['02'], '10': ['03'], '16': ['10', '03'], '13': ['04'], '24': ['13', '04'],
        '18': ['05'], '15': ['06'], '19': ['08'], '20': ['09'], '17': ['11'], '21': ['12']}
num = np.arange(100); T_, U_ = num // 10, num % 10
Xs, Ys, Ks, LYs, Ii, Q = [], [], [], [], [], {}
for k in range(1, 25):
    s = f'{k:02d}'; ix, dates, q = round_dates(k); Q[s] = q
    if q < 0.9: continue
    for i, t in zip(ix, dates):
        if t is None: continue
        ev = [DT[e].get(t) for e in d.SETS if e < s]; ev = [int(v) for v in ev if v and v.isdigit()]
        fe = [DT[e].get(t) for e in FAMP.get(s, [])]; fe = [int(v) for v in fe if v and v.isdigit()]
        E = np.array(ev, int) if ev else np.zeros(0, int); et, eu = E // 10, E % 10
        same = np.array([(E == n).sum() for n in num]); tt = np.array([(et == a).sum() for a in range(10)])[T_]; uu = np.array([(eu == a).sum() for a in range(10)])[U_]
        anyt = np.array([((et == a) | (eu == a)).sum() for a in range(10)]); ta = anyt[T_]; ua = anyt[U_]
        fd = set(x for v in fe for x in (v // 10, v % 10)); fsh = np.array([(a in fd) or (b in fd) for a, b in zip(T_, U_)])
        F = np.stack([rank[i], same, tt, uu, ta, ua, fsh, np.full(100, bool(fe)), np.full(100, len(ev))], 1)
        Xs.append(F); Ys.append(num == R[i]); Ks.append(np.full(100, k)); LYs.append(np.full(100, t >= CUT)); Ii.append(i)
X = np.vstack(Xs).astype(np.float32); Y = np.concatenate(Ys); KK = np.concatenate(Ks); LY = np.concatenate(LYs)
print('rows', len(Ii), 'rounds; sets used', sorted(s for s in Q if Q[s] >= .9), 'skipped (dates <90%)', sorted(s for s in Q if Q[s] < .9), round(time.time() - t0), 's', flush=True)
Pp = np.zeros(len(Y), np.float32); rng = np.random.default_rng(0); sets = sorted(set(KK))
folds = [sets[j::4] for j in range(4)]
for f in folds:
    te = np.isin(KK, f); tr = ~te & ~LY; ti = np.where(tr)[0]; keep = ti[Y[ti] | (rng.random(len(ti)) < .3)]
    m = HGB(max_iter=300, learning_rate=.05, max_leaf_nodes=15, min_samples_leaf=1000, l2_regularization=1., random_state=0).fit(X[keep], Y[keep])
    Pp[te] = m.predict_proba(X[te])[:, 1]; print('fold', f, round(time.time() - t0), 's', flush=True)
n = len(Ii); Xr = X[:, 0].reshape(n, 100); Pr = Pp.reshape(n, 100); Yr = Y.reshape(n, 100); kr = KK.reshape(n, 100)[:, 0]; ly = LY.reshape(n, 100)[:, 0]
base = (np.argsort(Xr, 1, kind='stable')[:, :40] == Yr.argmax(1)[:, None]).any(1)
new = (np.argsort(-Pr, 1, kind='stable')[:, :40] == Yr.argmax(1)[:, None]).any(1)
out = ['# ALL earlier same-day results + SUPREME-40 (2026-12-11)', '', f'{n} dated rounds; second stage trained on OTHER sets, OLDER rounds only; judged on LAST YEAR (since 10 Dec 2025).', '',
       '| set | last-year rounds | SUPREME-40 | + same-day | change |', '|---|---|---|---|---|']
for k in sorted(set(kr)):
    msk = (kr == k) & ly
    if msk.sum(): out.append(f'| {k:02d} {d.NAMES[f"{k:02d}"]} | {msk.sum()} | {100*base[msk].mean():.2f}% | {100*new[msk].mean():.2f}% | {100*(new[msk].mean()-base[msk].mean()):+.2f} |')
out += ['', f'**LAST YEAR all sets used: SUPREME-40 {100*base[ly].mean():.2f}% -> {100*new[ly].mean():.2f}% ({100*(new[ly].mean()-base[ly].mean()):+.2f} pts = {24*(new[ly].mean()-base[ly].mean()):+.2f} passes/day if it held on all 24)**',
        f'OLDER rounds (out-of-fold sets): {100*base[~ly].mean():.2f}% -> {100*new[~ly].mean():.2f}%']
open('/home/khazakhan/DataScinceAnal/spl/sameday_all_test.md', 'w').write('\n'.join(out)); print('\n'.join(out))
