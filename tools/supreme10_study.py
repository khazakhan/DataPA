"""SUPREME 10 study: gradient-boosted trees (sklearn HistGradientBoosting) score all 100 numbers per round
from tools/supreme10_build.py features; top 10 per round.  Trained on Sets 1-12 ONLY, proved on Sets 13-24
against the live 🚀 NEW FINAL 10 (paired z); per-day sets passing and 7-result-block sets passing on 13-24.
Also the reverse (train 13-24, test 1-12) and 4 quarter folds (train 18 sets, test 6).  --save: train on all
24 sets and write tools/supreme10_model.pkl.  Usage: supreme10_study.py <f4deep.pkl> <sup.npz> [--save]"""
import sys, pickle, math, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
D = pickle.load(open(sys.argv[1], 'rb')); Z = np.load(sys.argv[2]); X, y, K, RID = Z['X'], Z['y'], Z['k'], Z['rid']
live = np.zeros(len(D), bool)
for i, d in enumerate(D):
    op = {x: j for j, x in enumerate(d['o'])}; cp = {x: j for j, x in enumerate(d['c'])}; pool = d['pool']
    s = sorted(pool, key=lambda v: (pool.index(v) / 39 * 10 + 2 * op[v // 10] + 2 * cp[v % 10], pool.index(v)))
    f4 = [x for x in s if x != d['ep']][:3] + [d['ep']] if d['rate'] >= 0.01 else s[:4]
    live[i] = d['res'] in f4 + [x for x in (t * 10 + u for t in d['o'][:2] for u in d['c'][:5]) if x not in f4][:6]
rk = np.array([d['k'] for d in D])
def model():
    return HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=2000,
                                       l2_regularization=1.0, early_stopping=True, validation_fraction=0.15, random_state=0)
def run(train_sets, test_sets, tag, detail=True):
    tr = np.isin(K, train_sets); te = np.isin(K, test_sets)
    m = model(); m.fit(X[tr], y[tr])
    p = m.predict_proba(X[te])[:, 1].reshape(-1, 100); yt = y[te].reshape(-1, 100); rids = RID[te].reshape(-1, 100)[:, 0]
    top = np.argsort(-p, axis=1)[:, :10]; hit = yt[np.arange(len(yt))[:, None], top].sum(1) > 0
    lv = live[rids]; w = int((hit & ~lv).sum()); l = int((lv & ~hit).sum())
    print(f'{tag}: SUPREME 10 {100*hit.mean():.2f}%  live NEW FINAL 10 {100*lv.mean():.2f}%  (chance 10%)  paired +{w}/-{l} z={(w-l)/math.sqrt(w+l):.2f}  iters {m.n_iter_}')
    if not detail: return hit, lv
    # per day / per block on the test sets
    ks = rk[rids]; dh = {}; 
    for kk in np.unique(ks):
        dh[kk] = (hit[ks == kk], lv[ks == kk])
    for nm, j in (('SUPREME', 0), ('live', 1)):
        days = [sum(v[j][-b] for v in dh.values()) for b in range(1, 101)]
        blk = [sum(v[j][-7 * b:len(v[j]) - 7 * (b - 1)].any() for v in dh.values()) for b in range(1, 21)]
        print(f'   {nm}: sets per day (last 100 days, of {len(dh)}) avg {np.mean(days):.2f} max {max(days)}; per 7-block avg {np.mean(blk):.1f}')
    return hit, lv
run(list(range(1, 13)), list(range(13, 25)), 'train 1-12 -> test 13-24')
run(list(range(13, 25)), list(range(1, 13)), 'train 13-24 -> test 1-12')
H = []; Lv = []
for q in range(4):
    te = list(range(6 * q + 1, 6 * q + 7)); h, l = run([k for k in range(1, 25) if k not in te], te, f'quarter fold: test Sets {te[0]}-{te[-1]}', False)
    H.append(h); Lv.append(l)
h = np.concatenate(H); l = np.concatenate(Lv)
print(f'ALL 24 sets, every set tested unseen (quarter folds): SUPREME 10 {100*h.mean():.2f}% vs live {100*l.mean():.2f}%')
if '--save' in sys.argv:
    m = model(); m.fit(X, y); pickle.dump(m, open('tools/supreme10_model.pkl', 'wb')); print('saved tools/supreme10_model.pkl, iters', m.n_iter_)
