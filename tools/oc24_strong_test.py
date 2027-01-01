"""STRONG OPEN 4 x CLOSE 4 for the 24 sets - heavy fair test (user 2027-01-01: "strong and strong best recommended open and close ...
after confirming heavy test and bulk test find more pass rate with only 4x4").
Every set: newest 150 results = TEST (judged once), the 150 before = VAL (used to choose), the rest = TRAIN.
Models that learn from the 24 sets learn from TRAIN only, so VAL and TEST are both unseen.  Chance: 40% a side, 16% both.
  F24    : the live formula (logistic + boosting, 36 features) trained on the 24-set TRAIN part   (= what the live model does)
  MG     : the frozen Mangal model (tools/oc44mg_model.pkl) - never saw the 24 sets
  DP     : same formula trained on 24-set TRAIN + dpboss charts that are NOT copies of any of the 24 sets
  BIG    : 24-set TRAIN + those dpboss charts + the 15 Mangal charts
  blends : rank sums of the above
Usage: python3 tools/oc24_strong_test.py   -> spl/oc24_strong_test.md + ~/.cache/datascinceanal/edroc/oc24_result.pkl"""
import os, sys, glob, pickle, math, time
import numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
import oc44, oc44_study as o, spl_model
CACHE = os.path.expanduser('~/.cache/datascinceanal/edroc'); TEST, VAL = 150, 150
MGC = 'mangal-morning mangal-day mangal-night milan-morning madhyana subhodaya pushpa pushpa-day pushpa-night mangal-bazar bahubali triveni-morning triveni-day mahalaxmi sitara-bazar'.split()


def scores(mdl, X, side):
    p_lr = mdl['lr'].decision_function(oc44.long_X((X - mdl['mu']) / mdl['sd'], side)).reshape(len(X), 10)
    Xl = X.reshape(-1, X.shape[2]); p_gb = mdl['gb'].predict_proba(np.hstack([Xl, np.repeat(side, 10)[:, None], np.tile(np.arange(10), len(X))[:, None]]))[:, 1].reshape(len(X), 10)
    rk = lambda S: np.argsort(np.argsort(S, 1), 1); return rk(p_lr) + rk(p_gb) + 1e-3 * p_gb


def train(X, Y, side):
    from sklearn.linear_model import LogisticRegression
    o.SIDE = side; mu, sd = X.reshape(-1, X.shape[2]).mean(0), X.reshape(-1, X.shape[2]).std(0) + 1e-9
    lr = LogisticRegression(C=0.05, max_iter=500).fit(oc44.long_X((X - mu) / sd, side), (np.tile(np.arange(10), len(Y)) == np.repeat(Y, 10)).astype(int))
    gb = o.fit_hgb(X, Y, np.arange(len(Y)), **oc44.CFG); return {'mu': mu, 'sd': sd, 'lr': lr, 'gb': gb}


X, Y, M = o.load_feats(); S_side = M[:, 1]; sets = M[:, 0]; pos = M[:, 3] - M[:, 2]        # pos 1 = newest
part = np.where(pos <= TEST, 2, np.where(pos <= TEST + VAL, 1, 0))
print('24-set side-rows', len(Y), flush=True)

# dpboss charts that copy one of the 24 sets are left out (any 25 results in a row shared = same chart)
sig = set()
for s in range(1, 25):
    V = [v for v, _, _ in o.load_set(f'{s:02d}')]
    for i in range(0, len(V) - 25, 5): sig.add(tuple(V[i:i + 25]))
keep, drop = [], []
for f in sorted(glob.glob(f'{CACHE}/*.npz')):
    k = os.path.basename(f)[:-4]
    if k.startswith('mg_') or k.startswith('oc24'): continue
    V = spl_model.load(f'spl/charts/dp_{k}.txt')
    (drop if any(tuple(V[i:i + 25]) in sig for i in range(len(V) - 25)) else keep).append(k)
print('dpboss kept', len(keep), 'left out as copies of the 24 sets:', drop, flush=True)
DX, DY, DS = [], [], []
for k in keep:
    z = np.load(f'{CACHE}/{k}.npz'); DX.append(z['X']); DY.append(z['Y']); DS.append(z['M'][:, 1])
GX, GY, GS = [], [], []
for c in MGC:
    f = f'{CACHE}/mg_{c}.npz'
    if not os.path.exists(f):
        t = open(f'spl/charts/mg_{c}.txt').read().split(); seq = [(int(v), i // 7, i % 7) for i, v in enumerate(t) if v != '**']
        a, b, m = o.build_set('98', seq=seq); np.savez_compressed(f, X=a.astype(np.float32), Y=b, M=m)
    z = np.load(f); GX.append(z['X']); GY.append(z['Y']); GS.append(z['M'][:, 1])
tr = part == 0
t0 = time.time(); MD = {'F24': train(X[tr], Y[tr], S_side[tr])}; print('F24 trained', f'{time.time()-t0:.0f}s', flush=True)
MD['MG'] = pickle.load(open('tools/oc44mg_model.pkl', 'rb'))
MD['DP'] = train(np.concatenate([X[tr]] + DX), np.concatenate([Y[tr]] + DY), np.concatenate([S_side[tr]] + DS)); print('DP trained', flush=True)
MD['BIG'] = train(np.concatenate([X[tr]] + DX + GX), np.concatenate([Y[tr]] + DY + GY), np.concatenate([S_side[tr]] + DS + GS)); print('BIG trained', flush=True)
ev = part > 0; SC = {nm: scores(m, X[ev], S_side[ev]) for nm, m in MD.items()}
SC['F24+MG'] = SC['F24'] + SC['MG']; SC['F24+DP'] = SC['F24'] + SC['DP']; SC['MG+DP'] = SC['MG'] + SC['DP']
SC['F24+MG+DP'] = SC['F24'] + SC['MG'] + SC['DP']; SC['ALL4'] = SC['F24+MG+DP'] + SC['BIG']
FI = o.FEATS.index; SC['FREQ150'] = X[ev][:, :, FI('fr150')]
Ye, Me, Pe = Y[ev], M[ev], part[ev]
R = {}                                                   # R[method][part][set] = [open, close, both, n]
for nm, sc in SC.items():
    top = np.argsort(-sc, 1, kind='stable')[:, :4]; inn = (top == Ye[:, None]).any(1)
    key = {}
    for i, (s, sd, t, n) in enumerate(Me): key.setdefault((s, t), [None, None])[sd] = i
    for (s, t), (a, b) in key.items():
        if a is None or b is None: continue
        r = R.setdefault(nm, {}).setdefault(Pe[a], {}).setdefault(s, [0, 0, 0, 0])
        r[0] += inn[a]; r[1] += inn[b]; r[2] += inn[a] & inn[b]; r[3] += 1
z = lambda h, n, p: (h / n - p) * math.sqrt(n) / math.sqrt(p * (1 - p))
tot = lambda nm, p: np.sum(list(R[nm][p].values()), 0)
out = ['| Method | VAL OPEN 4 | VAL CLOSE 4 | VAL 4x4 | TEST OPEN 4 | TEST CLOSE 4 | TEST 4x4 | TEST z |', '|---|---|---|---|---|---|---|---|']
for nm in R:
    a = {p: tot(nm, p) for p in (1, 2)}
    out.append(f'| {nm} | ' + ' | '.join(f'{100*a[p][i]/a[p][3]:.2f}%' for p in (1, 2) for i in (0, 1, 2)) + f' | {z(a[2][2], a[2][3], .16):+.2f} |')
a2 = tot('F24', 2); out.append(f'\nTEST n = {a2[3]} rounds (24 sets x ~{TEST}); VAL the 150 before; chance 40% a side, 16% 4x4. dpboss charts used: {len(keep)}; left out as copies: {", ".join(drop)}')
best = max((nm for nm in R if nm != 'FREQ150'), key=lambda nm: tot(nm, 1)[2] / tot(nm, 1)[3])
out.append(f'\n**Best on VAL: {best}** (chosen before looking at TEST).')
# per-set strength: VAL rate -> does it hold on TEST?
out += ['', f'## Per set ({best}) - VAL then TEST', '', '| Set | VAL 4x4 | TEST 4x4 | both parts | z (300) |', '|---|---|---|---|---|']
rows = []
for s in range(1, 25):
    v = R[best][1].get(s, [0, 0, 0, 1]); t = R[best][2].get(s, [0, 0, 0, 1]); h = v[2] + t[2]; n = v[3] + t[3]
    rows.append((s, v[2] / v[3], t[2] / t[3], h, n)); out.append(f'| {s:02d} | {v[2]}/{v[3]} {100*v[2]/v[3]:.1f}% | {t[2]}/{t[3]} {100*t[2]/t[3]:.1f}% | {100*h/n:.1f}% | {z(h, n, .16):+.2f} |')
vr = np.array([r[1] for r in rows]); tr_ = np.array([r[2] for r in rows])
topv = np.argsort(-vr)[:6]
out.append(f'\nVAL-to-TEST link of set strength: correlation {np.corrcoef(vr, tr_)[0,1]:+.2f}; the 6 best sets on VAL score {100*tr_[topv].mean():.1f}% on TEST v {100*tr_.mean():.1f}% for all 24.')
open('spl/oc24_strong_test.md', 'w').write('# 24 sets STRONG OC 4x4 heavy test (2027-01-01)\n\n' + '\n'.join(out) + '\n'); print('\n'.join(out))
pickle.dump({'R': R, 'keep': keep, 'drop': drop}, open(f'{CACHE}/oc24_result.pkl', 'wb'))
for nm in ('DP', 'BIG'): pickle.dump(MD[nm], open(f'{CACHE}/oc24_{nm}_part0.pkl', 'wb'))
