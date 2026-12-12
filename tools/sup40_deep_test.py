"""DEEPER SUPREME-40, final check (user 2026-12-13).  The LIVE team recipe (A slow-learner + C bag-3, scores divided by their mean)
rebuilt in 4 folds by sets (each 6 sets predicted by a team trained on the other 18):
  LIVE  = team on the live 40 features (23 SUPREME + 17 efeats)
  DEEP  = team on 63 features (+ efeats2 14 + efeats3 9 chart features)
  LIVE+CHART = LIVE log-score + 0.5 x chart-model log-score (chart model = 40 chart features, same folds; b=0.5 chosen earlier on EARLY half)
Judged on all rounds, late half, last year; paired z.  python3 tools/sup40_deep_test.py -> spl/sup40_deep_test.md"""
import os, pickle, time, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
C = os.path.expanduser('~/.cache/datascinceanal'); t0 = time.time()
Z = np.load(f'{C}/sup.npz'); X, y, Kr = Z['X'], Z['y'], Z['k']; E = np.load(f'{C}/extra.npz')['E']
XT = np.load(f'{C}/bigdata_test_X.npy'); E23 = XT[:, :, 17:].reshape(-1, 23)
O = pickle.load(open(f'{C}/sup40_oof.pkl', 'rb')); K, RES = O['k'].astype(int), O['res'].astype(int); n = len(RES)
PS = pickle.load(open(f'{C}/bigdata_scores.pkl', 'rb'))['PS']
FE = {'LIVE': np.hstack([X, E]).astype(np.float32), 'DEEP': np.hstack([X, E, E23]).astype(np.float32)}
base = dict(l2_regularization=1.0, early_stopping=True, validation_fraction=0.15)
def team(Xtr, ytr, Xte):
    A = HGB(max_iter=1500, learning_rate=0.02, max_leaf_nodes=31, min_samples_leaf=2000, random_state=0, **base).fit(Xtr, ytr)
    Cs = [HGB(max_iter=300, learning_rate=0.05, max_leaf_nodes=ml, min_samples_leaf=msl, random_state=s, **base).fit(Xtr, ytr)
          for s, ml, msl in ((1, 31, 2000), (2, 15, 4000), (3, 47, 1000))]
    a = A.predict_proba(Xte)[:, 1]; c = np.mean([m.predict_proba(Xte)[:, 1] for m in Cs], 0)
    return a / a.mean() + c / c.mean()
out_f = f'{C}/sup40_deep_scores.pkl'; S = pickle.load(open(out_f, 'rb')) if os.path.exists(out_f) else {}
for nm, XF in FE.items():
    if nm in S: continue
    Pn = np.zeros((n, 100), np.float32)
    for q in range(4):
        te_sets = list(range(6 * q + 1, 6 * q + 7)); tr = ~np.isin(Kr, te_sets); te = np.isin(Kr, te_sets)
        Pn[np.isin(K, te_sets)] = team(XF[tr], y[tr], XF[te]).reshape(-1, 100); print(nm, 'fold', q, f'{time.time()-t0:.0f}s', flush=True)
    S[nm] = Pn; pickle.dump(S, open(out_f, 'wb'))                      # resumable
part = np.empty(n, object); ly = np.zeros(n, bool)
for k in range(1, 25):
    ix = np.where(K == k)[0]; m = len(ix); part[ix[:m // 2]] = 'early'; part[ix[m // 2:]] = 'late'; ly[ix[max(0, m - 300):]] = True
hit = lambda Sc: (np.argsort(-Sc, 1)[:, :40] == RES[:, None]).any(1); lg = lambda x: np.log(np.maximum(x, 1e-9))
L = hit(S['LIVE']); cand = {'LIVE team (as now)': L, 'DEEP team (+23 chart features)': hit(S['DEEP']),
                            'LIVE team + chart model (b 0.5)': hit(lg(S['LIVE']) + 0.5 * lg(PS)), 'DEEP team + chart model (b 0.5)': hit(lg(S['DEEP']) + 0.5 * lg(PS))}
out = ['# DEEPER SUPREME-40 – final check with the LIVE team recipe (4 folds by sets)', '', f'{n} rounds, Sets 01-24.', '',
       '| List (40 numbers) | all | late half | last year | z v LIVE (all) | z (last year) | per day (×24) |', '|---|---|---|---|---|---|---|']
for nm, h in cand.items():
    z = lambda m: ((h & ~L)[m].sum() - (~h & L)[m].sum()) / max(1, ((h ^ L)[m].sum())) ** .5
    al = np.ones(n, bool)
    out.append(f'| {nm} | {h.mean()*100:.2f}% | {h[part=="late"].mean()*100:.2f}% | {h[ly].mean()*100:.2f}% | {z(al):+.2f} | {z(ly):+.2f} | {h.mean()*24:.2f} |')
for nm in list(cand)[1:]:
    per = [int((cand[nm] & (K == k)).sum() - (L & (K == k)).sum()) for k in range(1, 25)]
    out.append(f'\n{nm}: sets gaining {sum(p > 0 for p in per)}, losing {sum(p < 0 for p in per)}: ' + ' '.join(f'{k:02d}{p:+d}' for k, p in zip(range(1, 25), per)))
out.append(f'\nTime {time.time()-t0:.0f}s'); open('spl/sup40_deep_test.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
