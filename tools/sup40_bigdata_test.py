"""DEEPER SUPREME-40 (user 2026-12-13 'implement supreme40 more deep, increase the performance').  More data: a chart model
(efeats + efeats2 + efeats3, chart-only, 40 features per number) trained on the ~174 dpboss SPL charts (~5x our rounds), charts of
the same market as Sets 01-24 REMOVED (any 25-result run of a set found in the chart).  Control: same features trained on Sets
01-24 only (4 folds by sets, like SUPREME's out-of-fold scores).  Judged on Sets 01-24 rounds (sup40_oof order):
  big model alone, and SUPREME log-score + b x big log-score (b chosen on EARLY half, judged on LATE half + LAST YEAR).
python3 tools/sup40_bigdata_test.py -> spl/sup40_bigdata_test.md"""
import sys, os, glob, pickle, numpy as np, time
sys.path.insert(0, 'tools')
from supreme10 import efeats, efeats2, efeats3
from openclose_study import seq_of, rank_all_of
from slot4_study import load
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
C = os.path.expanduser('~/.cache/datascinceanal'); t0 = time.time()
def F(S, pos): return np.hstack([efeats(S, pos), efeats2(S, pos), efeats3(S, pos)]).astype(np.float32)
# ---- test rounds: exactly the sup40_oof rounds
Z = pickle.load(open(f'{C}/sup40_oof.pkl', 'rb')); P, K, RES = Z['P'], Z['k'].astype(int), Z['res'].astype(int)
cache = f'{C}/bigdata_test_X.npy'
if os.path.exists(cache): XT = np.load(cache)
else:
    XT = []; i = 0
    for k in range(1, 25):
        R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
        for r in R:
            h = [v for v in S[:r['pos']] if v is not None]
            if len(h) < 50 or not r.get('rank_all'): continue
            assert K[i] == k and RES[i] == r['result']; XT.append(F(S, r['pos'])); i += 1
        print('test set', k, i, f'{time.time()-t0:.0f}s', flush=True)
    XT = np.stack(XT); np.save(cache, XT)
n = len(RES); print('test rounds', n, flush=True)
# ---- training charts, same-market charts removed
sets = {k: [v for v in seq_of(k) if v is not None] for k in range(1, 25)}
def toks(f): return [None if t == '**' else int(t) for t in open(f).read().split() if t == '**' or t.isdigit()]
keys = set()
for k, s in sets.items():
    for j in range(0, len(s) - 25, 25): keys.add(tuple(s[j:j + 25]))
train, dropped = [], []
for f in sorted(glob.glob('spl/charts/dp_*.txt')):
    S = toks(f); v = [x for x in S if x is not None]
    if len(v) < 400: continue
    if any(tuple(v[j:j + 25]) in keys for j in range(len(v) - 25)): dropped.append(os.path.basename(f)[3:-4]); continue
    train.append((f, S))
print('train charts', len(train), 'dropped (same market as Sets 01-24)', len(dropped), flush=True)
XB, YB = [], []
for f, S in train:
    pos = [p for p in range(len(S)) if S[p] is not None]
    for p in pos[300::3]:
        XB.append(F(S, p)); y = np.zeros(100, np.int8); y[S[p]] = 1; YB.append(y)
XB = np.concatenate(XB); YB = np.concatenate(YB); print('big rows', len(YB) // 100, 'rounds', f'{time.time()-t0:.0f}s', flush=True)
prm = dict(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=2000, l2_regularization=1.0, early_stopping=True, validation_fraction=0.15, random_state=0)
big = HGB(**prm).fit(XB, YB); print('big trees', big.n_iter_, f'{time.time()-t0:.0f}s', flush=True)
PB = big.predict_proba(XT.reshape(-1, XT.shape[-1]))[:, 1].reshape(n, 100)
# ---- control: same features, Sets 01-24 only, 4 folds by sets
YT = np.zeros((n, 100), np.int8); YT[np.arange(n), RES] = 1; PS = np.zeros((n, 100), np.float32)
for q in range(4):
    te = np.isin(K, range(6 * q + 1, 6 * q + 7))
    m = HGB(**prm).fit(XT[~te].reshape(-1, XT.shape[-1]), YT[~te].ravel()); PS[te] = m.predict_proba(XT[te].reshape(-1, XT.shape[-1]))[:, 1].reshape(-1, 100)
    print('control fold', q, flush=True)
pickle.dump({'PB': PB, 'PS': PS}, open(f'{C}/bigdata_scores.pkl', 'wb'))
# ---- parts
part = np.empty(n, object); ly = np.zeros(n, bool)
for k in range(1, 25):
    ix = np.where(K == k)[0]; m = len(ix); part[ix[:m // 2]] = 'early'; part[ix[m // 2:]] = 'late'; ly[ix[max(0, m - 300):]] = True
def hit(S):
    t = np.argsort(-S, axis=1)[:, :40]; return (t == RES[:, None]).any(1)
lg = lambda x: np.log(x + 1e-9)
cand = {'SUPREME-40 (now)': hit(P), 'chart model, Sets 01-24 only': hit(PS), 'chart model, 174 big charts': hit(PB)}
B = [0, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0]
blend = {b: hit(lg(P) + b * lg(PB)) for b in B}; bb = max(B, key=lambda b: blend[b][part == 'early'].sum())
blendS = {b: hit(lg(P) + b * lg(PS)) for b in B}; bs = max(B, key=lambda b: blendS[b][part == 'early'].sum())
cand[f'SUPREME + big chart model (b={bb}, chosen early)'] = blend[bb]; cand[f'SUPREME + small chart model (b={bs}, chosen early)'] = blendS[bs]
pc = lambda h, m: f'{h[m].mean()*100:.2f}%'
out = ['# DEEPER SUPREME-40: more training data (174 dpboss charts) – fair test', '',
       f'Train: {len(train)} dpboss charts ({len(YB)//100} rounds, every 3rd round); removed {len(dropped)} charts of the same markets as Sets 01-24. '
       f'Judged on {n} rounds of Sets 01-24 (never trained on them; SUPREME = out-of-fold).', '',
       '| List (40 numbers) | early | **late** | **last year** | late v SUPREME (rounds) |', '|---|---|---|---|---|']
base = cand['SUPREME-40 (now)']
for nm, h in cand.items():
    out.append(f"| {nm} | {pc(h, part == 'early')} | {pc(h, part == 'late')} | {pc(h, ly)} | {int(h[part == 'late'].sum() - base[part == 'late'].sum()):+d} |")
out += ['', '| blend b | early | late | last year |', '|---|---|---|---|'] + [f"| {b} | {pc(blend[b], part == 'early')} | {pc(blend[b], part == 'late')} | {pc(blend[b], ly)} |" for b in B]
gl = cand[f'SUPREME + big chart model (b={bb}, chosen early)']
w = int((gl & ~base)[part == 'late'].sum()); l = int((~gl & base)[part == 'late'].sum())
out += ['', f'Late half, blend v SUPREME: only blend passes {w}, only SUPREME passes {l}, z = {(w - l) / max(1, (w + l)) ** .5:+.2f} (|z| ≥ 2 needed).',
        f'Dropped charts: {", ".join(dropped)}', f'Time {time.time()-t0:.0f}s']
open('spl/sup40_bigdata_test.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
