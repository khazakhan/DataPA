"""SUPREME-40 strong-idea study 3 (user 2026-11-30 'check with any strong idea to give boost to supreme-40'):
  DIGIT HELPERS: two extra models on the same 40 features, labels 'result tens == this number's tens' and
  'result units == this number's units' (10x more positives than the number label, less noise).
  LINEAR: logistic regression on standardised features (very different model, averaged in).
Final score = log(team) + a*log(P tens) + b*log(P units) + c*log(P linear); a, b, c chosen on Sets 1-12 (OOF),
proved on Sets 13-24 against the live team.  Every set scored by models that never saw it (4 folds).
Usage: python3 tools/sup40_digit_helpers.py <f4deep.pkl> <sup.npz> <extra.npz> <oofAC.npy> <out.npz>"""
import sys, pickle, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
D = pickle.load(open(sys.argv[1], 'rb')); Z = np.load(sys.argv[2]); K, y = Z['k'], Z['y']
X = np.hstack([Z['X'], np.load(sys.argv[3])['E']]); PT = np.load(sys.argv[4])
n = len(D); rk = np.array([d['k'] for d in D]); res = np.array([d['res'] for d in D])
V = np.tile(np.arange(100), n); R = np.repeat(res, 100)
yt = (V // 10 == R // 10).astype(int); yu = (V % 10 == R % 10).astype(int)
Pt = np.zeros((n, 100), np.float32); Pu = np.zeros((n, 100), np.float32); Pl = np.zeros((n, 100), np.float32)
mk = lambda: HGB(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=2000, l2_regularization=1.0,
                 early_stopping=True, validation_fraction=0.15, random_state=0)
Xl = np.clip(X, -1e3, 1e3)
for q in range(4):
    te = list(range(6 * q + 1, 6 * q + 7)); tr = ~np.isin(K, te); ri = np.isin(rk, te); ts = np.isin(K, te)
    Pt[ri] = mk().fit(X[tr], yt[tr]).predict_proba(X[ts])[:, 1].reshape(-1, 100)
    Pu[ri] = mk().fit(X[tr], yu[tr]).predict_proba(X[ts])[:, 1].reshape(-1, 100)
    sc = StandardScaler().fit(Xl[tr][::5]); sub = np.where(tr)[0][::3]
    lr = LogisticRegression(max_iter=300, C=0.1).fit(sc.transform(Xl[sub]), y[sub])
    Pl[ri] = lr.predict_proba(sc.transform(Xl[ts]))[:, 1].reshape(-1, 100)
    print('fold', q, file=sys.stderr, flush=True)
np.savez_compressed(sys.argv[5], Pt=Pt, Pu=Pu, Pl=Pl)
L0 = np.log(PT / PT.mean()); lt, lu, ll = np.log(Pt + 1e-9), np.log(Pu + 1e-9), np.log(Pl + 1e-9)
top = lambda S: (np.argsort(-S, axis=1, kind='stable')[:, :40] == res[:, None]).any(1)
learn = rk <= 12; h0 = top(L0)
print(f'| variant | Sets 1-12 (learn) | Sets 13-24 (prove) | z 13-24 | all 24 |\n|---|---|---|---|---|')
print(f'| team now | {100*h0[learn].mean():.2f}% | {100*h0[~learn].mean():.2f}% | | {100*h0.mean():.2f}% |')
z = lambda h: (int((h & ~h0)[~learn].sum()) - int((h0 & ~h)[~learn].sum())) / np.sqrt(max(1, int((h ^ h0)[~learn].sum())))
for nm, S in (('tens helper alone', lt), ('units helper alone', lu), ('digit product alone', lt + lu), ('linear alone', ll)):
    h = top(S); print(f'| {nm} | {100*h[learn].mean():.2f}% | {100*h[~learn].mean():.2f}% | {z(h):+.2f} | {100*h.mean():.2f}% |')
best = (0, 0, 0, h0[learn].mean())
for a in (0, 0.25, 0.5, 1.0):
    for b in (0, 0.25, 0.5, 1.0):
        for c in (0, 0.25, 0.5):
            if a == b == c == 0: continue
            m = top(L0 + a * lt + b * lu + c * ll)[learn].mean()
            if m > best[3]: best = (a, b, c, m)
a, b, c, _ = best; h = top(L0 + a * lt + b * lu + c * ll)
print(f'| **team + helpers (a={a}, b={b}, c={c}, chosen on 1-12)** | {100*h[learn].mean():.2f}% | {100*h[~learn].mean():.2f}% | {z(h):+.2f} | {100*h.mean():.2f}% |')
by = {k: np.where(rk == k)[0] for k in range(1, 25)}; ND = min(len(v) for v in by.values())
for nm, hh in (('team now', h0), ('team + helpers', h)):
    d = np.array([sum(int(hh[by[k][-j]]) for k in by) for j in range(1, ND + 1)])
    print(f'\n{nm}: sets/day {d.mean():.2f}, 12+ {(d>=12).sum()}, 15+ {(d>=15).sum()}, 18+ {(d>=18).sum()}; last 10 days {list(map(int, d[:10]))} = {d[:10].sum()}/240')
print('\nRule: implement only if the 1-12-chosen blend wins on Sets 13-24 with z >= +2.')
