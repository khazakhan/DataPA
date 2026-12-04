"""SPL learned scorer: for every round, 100 candidates with features from earlier results only; model trained on DEV rounds
(older 70% of each chart), top-1 judged on TEST rounds (newer 30%).  Saves spl/spl_model.pkl.  Usage: python3 tools/spl_model.py"""
import os, sys, glob, math, pickle, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REV = np.array([v % 10 * 10 + v // 10 for v in range(100)]); CUT = np.array([(v // 10 + 5) % 10 * 10 + (v % 10 + 5) % 10 for v in range(100)])
O = np.arange(100) // 10; C = np.arange(100) % 10; WIN = (20, 50, 100, 200, 500)
RULES = ('foll', 'oc', 'tot', 'w500', 'cutrev')
NAMES = ['tot', *[f'w{w}' for w in WIN], 'foll', 'foll_n', 'od', 'cd', 'od100', 'cd100', 'gap', 'rep', 'rev', 'cut', 'cutrev', 'reprate', 'rep_x', 'oc', 'oc100'] + [f'pick_{r}' for r in RULES] + [f'trail_{r}' for r in RULES]
def load(f):
    return [int(x.split()[-1]) for x in open(f).read().split('\n') if x.strip() and x.split()[-1].isdigit()]
def feats(seq, start=100):
    """yield (t, X[100, F]) for t >= start; X uses seq[:t] only"""
    n = len(seq); tot = np.zeros(100); last = np.full(100, -1.0); win = {w: np.zeros(100) for w in WIN}; tr = np.zeros((100, 100))
    odt = np.zeros(10); cdt = np.zeros(10); od1 = np.zeros(10); cd1 = np.zeros(10); reps = 0
    hits = {r: [] for r in RULES}; cur = None
    for t in range(n + 1):
        if t >= start:
            e = seq[t - 1]; X = np.empty((100, len(NAMES)))
            X[:, 0] = tot / t
            for i, w in enumerate(WIN): X[:, 1 + i] = win[w] / min(w, t)
            fe = tr[e].sum(); X[:, 6] = tr[e] / max(fe, 1); X[:, 7] = fe / t
            X[:, 8] = (odt / t)[O]; X[:, 9] = (cdt / t)[C]; X[:, 10] = (od1 / min(100, t))[O]; X[:, 11] = (cd1 / min(100, t))[C]
            X[:, 12] = np.log1p(np.where(last < 0, t, t - last)); X[:, 13] = np.arange(100) == e; X[:, 14] = np.arange(100) == REV[e]
            X[:, 15] = np.arange(100) == CUT[e]; X[:, 16] = np.arange(100) == REV[CUT[e]]; X[:, 17] = reps / t; X[:, 18] = X[:, 13] * X[:, 17]
            X[:, 19] = X[:, 8] * X[:, 9]; X[:, 20] = X[:, 10] * X[:, 11]
            rec = last / (t + 1); cur = {'foll': int(np.argmax(X[:, 6] * 10 + X[:, 0] + rec * 1e-3)), 'oc': int(np.argmax(X[:, 19] + rec * 1e-6)),
                   'tot': int(np.argmax(tot + rec)), 'w500': int(np.argmax(win[500] + rec)), 'cutrev': int(REV[CUT[e]])}
            for i, r in enumerate(RULES):
                X[:, 21 + i] = np.arange(100) == cur[r]; hh = hits[r][-300:]; X[:, 26 + i] = X[:, 21 + i] * (sum(hh) / len(hh) if hh else 0.01)
            yield t, X
        if t == n: break
        v = seq[t]
        if cur:
            for r in RULES: hits[r].append(cur[r] == v)
        tot[v] += 1; reps += t > 0 and seq[t - 1] == v; last[v] = t
        if t: tr[seq[t - 1], v] += 1
        odt[v // 10] += 1; cdt[v % 10] += 1; od1[v // 10] += 1; cd1[v % 10] += 1
        if t >= 100: od1[seq[t - 100] // 10] -= 1; cd1[seq[t - 100] % 10] -= 1
        for w in WIN:
            win[w][v] += 1
            if t - w >= 0: win[w][seq[t - w]] -= 1
if __name__ == '__main__':
    from sklearn.linear_model import LogisticRegression
    from sklearn.ensemble import HistGradientBoostingClassifier
    rng = np.random.default_rng(7); Xd, yd, TEST = [], [], []
    for f in sorted(glob.glob('spl/charts/dp_*.txt')):
        seq = load(f)
        if len(seq) < 300: continue
        A, B = (float(x) for x in os.environ.get('SPL_SPLIT', '0.7,1.0').split(','))
        cut = len(seq) + 1 if '--final' in sys.argv else 100 + int((len(seq) - 100) * A); stop = 100 + int((len(seq) - 100) * B)
        for t, X in feats(seq):
            if t >= len(seq): break
            if t < cut:
                if rng.random() < 0.25: Xd.append(X); yd.append(np.arange(100) == seq[t])
            elif t < stop: TEST.append((X, seq[t]))
    if '--final' in sys.argv:
        Xd = np.vstack(Xd); yd = np.concatenate(yd); m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=500, random_state=1).fit(Xd, yd)
        pickle.dump(m, open('spl/spl_final.pkl', 'wb')); print('final model saved, rows', len(yd)); sys.exit()
    Xd = np.vstack(Xd); yd = np.concatenate(yd); print('train rows', len(yd), 'test rounds', len(TEST), flush=True)
    z = lambda h, n: (h - 0.01 * n) / math.sqrt(n * 0.0099)
    res = {}
    for name, m in (('HGB', HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=500, random_state=1)),):
        m.fit(Xd, yd); h = h5 = 0
        for X, y in TEST:
            s = m.predict_proba(X)[:, 1]; o = np.argsort(-s); h += o[0] == y; h5 += y in o[:5]
        n = len(TEST); res[name] = m; print(f'{name}: TEST top-1 {100*h/n:.3f}% (z {z(h, n):+.1f})  top-5 {100*h5/n:.2f}% (chance 5%)', flush=True)
    pickle.dump(res, open(os.environ.get('SPL_OUT', 'spl/spl_model.pkl'), 'wb'))
