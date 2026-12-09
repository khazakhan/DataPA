"""NEAR-1 deep dive (user 2026-12-09: 'most sets missed by just 1 ... fix these, deep dive until reach').
Uses the fair SUPREME-40 out-of-fold scores (~/.cache/datascinceanal/sup40_oof.pkl, each set scored by a model that never saw it).
Part A: are misses 1 away from the list MORE often than the list's shape alone gives?  (observed vs expected per round)
Part B: neighbour-aware 40: p' = p + a * (sum of p over a neighbour kind); a tuned on sets 1-12, judged on sets 13-24 and the reverse.
Neighbour kinds: num+-1, num+-10, OPEN+-1 (same CLOSE), CLOSE+-1 (same OPEN), reverse (xy->yx), cut (+5 on a digit), all 1-step digit moves.
Part C: 'move toward the last miss': numbers 1 away from the chart's previous result boosted.
Usage: python3 tools/near1_study.py   -> spl/near1_study.md"""
import os, pickle, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
Z = pickle.load(open(os.path.expanduser('~/.cache/datascinceanal/sup40_oof.pkl'), 'rb'))
P, K, RES, H = Z['P'].astype(float), Z['k'], Z['res'], Z['H']
n = len(RES); x = np.arange(100); T, U = x // 10, x % 10
def nb(kind):
    A = np.zeros((100, 100))
    for v in range(100):
        t, u = divmod(v, 10)
        if kind == 'num1': L = [v - 1, v + 1]
        elif kind == 'num10': L = [v - 10, v + 10]
        elif kind == 'open1': L = [((t + d) % 10) * 10 + u for d in (-1, 1)]
        elif kind == 'close1': L = [t * 10 + (u + d) % 10 for d in (-1, 1)]
        elif kind == 'rev': L = [u * 10 + t] if t != u else []
        elif kind == 'cut': L = [((t + 5) % 10) * 10 + u, t * 10 + (u + 5) % 10]
        elif kind == 'digit1': L = [((t + d) % 10) * 10 + u for d in (-1, 1)] + [t * 10 + (u + d) % 10 for d in (-1, 1)]
        for w in L:
            if 0 <= w < 100: A[v, w] = 1
    return A
KINDS = ['num1', 'num10', 'open1', 'close1', 'digit1', 'rev', 'cut']
NB = {k: nb(k) for k in KINDS}
def top40(S): return np.argsort(-S, 1)[:, :40]
def passes(S, idx):
    t = top40(S[idx]); return (t == RES[idx, None]).any(1)
out = ['# NEAR-1 deep dive (fair SUPREME-40 out-of-fold scores, Sets 1-24)', '']
base_all = passes(P, np.arange(n)); out.append(f'Rounds: {n}. SUPREME-40 pass rate: {100 * base_all.mean():.2f}% ({24 * base_all.mean():.2f} sets/day).')
# Part A
out += ['', '## A. Are misses really "1 away" more than chance?', '', '| Neighbour kind | misses 1 away (observed) | expected from list shape | ratio |', '|---|---|---|---|']
t40 = top40(P); inl = np.zeros((n, 100), bool); inl[np.arange(n)[:, None], t40] = True; miss = ~base_all
for k in KINDS:
    near = (inl.astype(float) @ NB[k].T) > 0            # number has a neighbour (of this kind) in the list
    obs = near[np.arange(n), RES][miss].mean()
    exp = np.mean([(near[i] & ~inl[i]).sum() / (~inl[i]).sum() for i in np.where(miss)[0]])
    out.append(f'| {k} | {100 * obs:.1f}% | {100 * exp:.1f}% | {obs / exp:.3f} |')
# Part B
out += ['', '## B. Neighbour-aware 40 (tuned on one half of the sets, judged on the other)', '',
        '| kind | best a (1-12) | sets 13-24: base -> new | best a (13-24) | sets 1-12: base -> new | both halves change (pts) |', '|---|---|---|---|---|---|']
A1, A2 = np.where(K <= 12)[0], np.where(K > 12)[0]; GRID = [-0.3, -0.2, -0.1, -0.05, 0.05, 0.1, 0.2, 0.3, 0.5]
best = {}
for k in KINDS:
    NS = P @ NB[k].T; row = [k]; ch = 0
    for tr, te in ((A1, A2), (A2, A1)):
        sc = {a: passes(P + a * NS, tr).mean() for a in GRID}; a = max(sc, key=sc.get)
        b0, b1 = passes(P, te).mean(), passes(P + a * NS, te).mean(); ch += b1 - b0
        row += [f'{a:+}', f'{100 * b0:.2f} -> {100 * b1:.2f}']
    row.append(f'{100 * ch / 2:+.2f}'); best[k] = ch / 2; out.append('| ' + ' | '.join(row) + ' |')
# Part C: previous result neighbours
out += ['', '## C. Boost numbers 1 away from the previous result', '', '| kind | boost b (tuned 1-12) | 13-24 base -> new | boost (tuned 13-24) | 1-12 base -> new |', '|---|---|---|---|---|']
prev = np.array([h[-1] for h in H])
for k in ['num1', 'digit1']:
    M = NB[k][prev]; row = [k]
    for tr, te in ((A1, A2), (A2, A1)):
        sc = {b: passes(P + b * M * P.mean(1, keepdims=True), tr).mean() for b in GRID}; b = max(sc, key=sc.get)
        row += [f'{b:+}', f'{100 * passes(P, te).mean():.2f} -> {100 * passes(P + b * M * P.mean(1, keepdims=True), te).mean():.2f}']
    out.append('| ' + ' | '.join(row) + ' |')
# exact: how often the result was 1 away from the LIST, and what a full 'cover' of misses would need
out += ['', '## D. What it would take', '']
near1 = ((inl.astype(float) @ NB['num1'].T) > 0)[np.arange(n), RES] & miss
out.append(f'Misses with the result 1 away (num+-1) from a list number: {near1.sum()} of {miss.sum()} misses ({100 * near1.sum() / miss.sum():.1f}%).')
out.append(f'To also hold every +-1 neighbour of the 40 you need on average {np.mean([(inl[i] | ((inl[i].astype(float) @ NB["num1"].T) > 0)).sum() for i in range(n)]):.0f} numbers (cap is 40).')
open('spl/near1_study.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
# Part E (added): second-stage model learns from each number's own score + its neighbours' scores, rank, previous-result distance
if __name__ == '__main__':
    from sklearn.ensemble import HistGradientBoostingClassifier as HGB
    R = np.argsort(np.argsort(-P, 1), 1)
    F = [P, R] + [P @ NB[k].T for k in ('num1', 'num10', 'open1', 'close1', 'rev', 'cut')]
    dprev = np.abs(x[None, :] - prev[:, None]); F += [dprev, (T[None, :] == (prev // 10)[:, None]) * 1.0, (U[None, :] == (prev % 10)[:, None]) * 1.0]
    X = np.stack(F, 2).reshape(-1, len(F)); Y = (x[None, :] == RES[:, None]).reshape(-1)
    rows = lambda idx: (idx[:, None] * 100 + x[None, :]).reshape(-1)
    res = []
    for tr, te in ((A1, A2), (A2, A1)):
        m = HGB(max_iter=200, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=2000).fit(X[rows(tr)], Y[rows(tr)])
        S = m.predict_proba(X[rows(te)])[:, 1].reshape(-1, 100)
        res.append((passes(P, te).mean(), (np.argsort(-S, 1)[:, :40] == RES[te, None]).any(1).mean()))
    line = 'E. Second-stage model with neighbour features: ' + ' | '.join(f'{100 * a:.2f} -> {100 * b:.2f}' for a, b in res)
    open('spl/near1_study.md', 'a').write('\n## E. Second-stage model (own + neighbour scores)\n\n' + line + '\n'); print(line)
