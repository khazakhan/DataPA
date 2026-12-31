"""EDRPASS OPEN 4 / CLOSE 4 fair test (user 2026-12-31: "very very strong OPEN and CLOSE for each set ... confirm more pass rate").
Each EDRPASS 20 chart: newest 150 results = TEST (never used to train or choose), the 150 before = VAL (choose method), rest = TRAIN.
Methods scored per side (top 4 digits of 10): chance 40% a side, 16% both.
  F150 / FALL  : most frequent 4 digits in the last 150 / all results
  M24          : the 24-set OC 4x4 model (tools/oc44_model.pkl)            - trained on other charts
  MG           : the Mangal OC model (tools/oc44mg_model.pkl)              - trained on other charts
  EDR          : same formula trained on the TRAIN part of the 20 EDRPASS charts
  DP           : same formula trained on the TRAIN part of the 20 + full history of the other dpboss charts (not overlapping)
Features cached in ~/.cache/datascinceanal/edroc/.  Usage: python3 tools/edr_oc_test.py [ndp_other]"""
import os, sys, glob, pickle, math, time
import numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); sys.argv_ = sys.argv; sys.argv = ['x']
import oc44, oc44_study as o, spl_daily, spl_model
CACHE = os.path.expanduser('~/.cache/datascinceanal/edroc'); os.makedirs(CACHE, exist_ok=True)
NOTH = int(sys.argv_[1]) if len(sys.argv_) > 1 else 60
TEST, VAL = 150, 150


def feats(key):
    f = f'{CACHE}/{key}.npz'
    if os.path.exists(f): z = np.load(f); return z['X'], z['Y'], z['M']
    V = spl_model.load(f'spl/charts/dp_{key}.txt'); seq = [(v, i // 7, i % 7) for i, v in enumerate(V)]
    X, Y, M = o.build_set('99', seq=seq); np.savez_compressed(f, X=X.astype(np.float32), Y=Y, M=M); return X, Y, M


def scores(mdl, X, side):
    p_lr = mdl['lr'].decision_function(oc44.long_X((X - mdl['mu']) / mdl['sd'], side)).reshape(len(X), 10)
    Xl = X.reshape(-1, X.shape[2]); p_gb = mdl['gb'].predict_proba(np.hstack([Xl, np.repeat(side, 10)[:, None], np.tile(np.arange(10), len(X))[:, None]]))[:, 1].reshape(len(X), 10)
    rk = lambda S: np.argsort(np.argsort(S, 1), 1); return rk(p_lr) + rk(p_gb) + 1e-3 * p_gb


def train(X, Y, side):
    from sklearn.linear_model import LogisticRegression
    o.SIDE = side; mu, sd = X.reshape(-1, X.shape[2]).mean(0), X.reshape(-1, X.shape[2]).std(0) + 1e-9
    lr = LogisticRegression(C=0.05, max_iter=500).fit(oc44.long_X((X - mu) / sd, side), (np.tile(np.arange(10), len(Y)) == np.repeat(Y, 10)).astype(int))
    gb = o.fit_hgb(X, Y, np.arange(len(Y)), **oc44.CFG); return {'mu': mu, 'sd': sd, 'lr': lr, 'gb': gb}


ER = spl_daily.EDR('2026-12-31'); FI = o.FEATS.index
D = {}
for k in ER:
    t0 = time.time(); X, Y, M = feats(k); n = M[0, 3]; t = M[:, 2]
    part = np.where(t >= n - TEST, 2, np.where(t >= n - TEST - VAL, 1, 0)); D[k] = (X, Y, M[:, 1], part)
    print(f'{k:20s} {n} results  {time.time()-t0:.0f}s', flush=True)
oth = [os.path.basename(f)[3:-4] for f in sorted(glob.glob('spl/charts/dp_*.txt'))]
oth = [k for k in oth if k not in ER and len(spl_model.load(f'spl/charts/dp_{k}.txt')) >= 400][:NOTH]
OX, OY, OS = [], [], []
for k in oth:
    t0 = time.time(); X, Y, M = feats(k); OX.append(X); OY.append(Y); OS.append(M[:, 1]); print(f'  other {k:20s} {len(Y)//2}  {time.time()-t0:.0f}s', flush=True)

trX = np.concatenate([D[k][0][D[k][3] == 0] for k in ER]); trY = np.concatenate([D[k][1][D[k][3] == 0] for k in ER]); trS = np.concatenate([D[k][2][D[k][3] == 0] for k in ER])
# models chosen on VAL must not see VAL: EDR/DP trained on part 0 only (for VAL and TEST alike - TEST therefore also never seen)
M = {'M24': oc44.load_model(), 'MG': pickle.load(open('tools/oc44mg_model.pkl', 'rb')), 'EDR': train(trX, trY, trS)}
if OX: M['DP'] = train(np.concatenate([trX] + OX), np.concatenate([trY] + OY), np.concatenate([trS] + OS))
print('models ready', list(M), flush=True)
R = {}   # R[method][part] = [open hits, close hits, both hits, n]
for k in ER:
    X, Y, S, P = D[k]; S_ = {}
    for nm, mdl in M.items(): S_[nm] = scores(mdl, X, S)
    S_['ENS3'] = S_['MG'] + S_['EDR'] + S_.get('DP', 0); S_['MG+EDR'] = S_['MG'] + S_['EDR']
    S_['F150'] = X[:, :, FI('fr150')]; S_['FALL'] = X[:, :, FI('frall')]
    for nm, sc in S_.items():
        top = np.argsort(-sc, 1, kind='stable')[:, :4]; inn = (top == Y[:, None]).any(1)
        for part in (1, 2):
            o_ = inn[(S == 0) & (P == part)]; c_ = inn[(S == 1) & (P == part)]; m_ = min(len(o_), len(c_))
            r = R.setdefault(nm, {}).setdefault(part, {}).setdefault(k, [0, 0, 0, 0])
            r[0] += o_[:m_].sum(); r[1] += c_[:m_].sum(); r[2] += (o_[:m_] & c_[:m_]).sum(); r[3] += m_
z = lambda h, n, p: (h / n - p) * math.sqrt(n) / math.sqrt(p * (1 - p))
out = ['| Method | VAL OPEN | VAL CLOSE | VAL both | TEST OPEN | TEST CLOSE | TEST both | TEST z(both) |', '|---|---|---|---|---|---|---|---|']
for nm in R:
    a = {p: np.sum(list(R[nm][p].values()), 0) for p in (1, 2)}
    out.append(f'| {nm} | ' + ' | '.join(f'{100*a[p][i]/a[p][3]:.1f}%' for p in (1, 2) for i in (0, 1, 2)) + f' | {z(a[2][2], a[2][3], .16):+.2f} |')
out.append(f'\nTEST n = {a[2][3]} results ({len(ER)} charts x {TEST}); chance 40% a side, 16% both; other dpboss charts in DP: {len(oth)}')
best = max(R, key=lambda nm: sum(v[2] for v in R[nm][1].values()))
out.append(f'\nBest on VAL (both): {best}.  Per chart on TEST for {best}: ')
for k in ER:
    h = R[best][2][k]; out.append(f'- {k}: OPEN {h[0]}/{h[3]} CLOSE {h[1]}/{h[3]} both {h[2]}/{h[3]}')
open('spl/edr_oc_test.md', 'w').write('# EDRPASS OC 4x4 fair test (2026-12-31)\n\n' + '\n'.join(out) + '\n'); print('\n'.join(out))
pickle.dump({'R': R, 'oth': oth}, open(f'{CACHE}/result.pkl', 'wb'))
if 'DP' in M: pickle.dump(M['DP'], open(f'{CACHE}/dp_model_part0.pkl', 'wb'))
