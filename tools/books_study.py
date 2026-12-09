"""BOOKS study (user 2026-12-10: 'row wise, column wise, day to day, column up and down, history, cut and nc, operations,
matka guessing books - apply here').  Every traditional idea becomes a feature of each candidate number 00-99; a second-stage
model learns from them TOGETHER WITH the fair SUPREME-40 score; trained on Sets 1-12 and judged on Sets 13-24, and the reverse.
Pass = result inside the top 40.  Baseline = SUPREME-40 out-of-fold (~/.cache/datascinceanal/sup40_oof.pkl).
Feature groups (per candidate x, from the history before the round only):
  COLUMN  same weekday: x / its digits / its family in the last 4, 8, 16 results of this weekday column; column-up (1 week ago) and
          2 weeks ago: equal, +-1, cut, reverse; column digit totals
  ROW     this week so far: x / its open / close digit seen in the current row; last week's row
  DAY     last result L and the one before (EP / ROOT): x in family of L (cut/nc digits, 8 jodis), digit ops +-1 +-2, reverse, cut
  BOOK    matka-book tricks: open = (L open + L close) % 10, close = same, 'total' digit sum of x == that of L / cut of it,
          open/close = cut of L digits, x digits taken from the last 3 results, jodi of the last open + last close
  HISTORY overall / recent frequency, gap since last seen, family frequency
Usage: python3 tools/books_study.py  -> spl/books_study.md"""
import os, sys, pickle, collections, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
Z = pickle.load(open(os.path.expanduser('~/.cache/datascinceanal/sup40_oof.pkl'), 'rb')); P, RES, K = Z['P'], Z['res'], Z['k']
x = np.arange(100); XT, XU = x // 10, x % 10
cut = lambda d: (d + 5) % 10
FAM = np.array([[((t * 10 + u) // 10 % 5 == (v // 10) % 5) and (u % 5 == v % 10 % 5) for v in x] for t, u in (divmod(i, 10) for i in x)])  # same cut-family
W6, W5 = {9, 12, 15, 18, 19}, {20, 21, 23}          # open days per week (user + chart check 2026-12-10); others 7
def width(k): return 6 if k in W6 else 5 if k in W5 else 7
NAMES = []
def feats(S, pos, w):
    """features [100, F] for the round at position pos of S (None = closed), using S[:pos] only"""
    H = [v for v in S[:pos] if v is not None]; L, L2, L3 = H[-1], H[-2], H[-3]
    col = [S[p] for p in range(pos - w, -1, -w) if S[p] is not None][:16]
    F = []; nm = []
    def add(n, v): F.append(np.asarray(v, float)); nm.append(n)
    for k in (4, 8, 16):
        c = col[:k]; add(f'col{k}_x', [c.count(v) for v in x])
        add(f'col{k}_open', [sum(t == v // 10 for v in c) for t in XT]); add(f'col{k}_close', [sum(u == v % 10 for v in c) for u in XU])
        add(f'col{k}_fam', FAM[:, c].sum(1) if c else np.zeros(100))
    for j, nmj in ((0, 'up1'), (1, 'up2')):
        if len(col) > j:
            c = col[j]; ct, cu = divmod(c, 10)
            add(f'{nmj}_eq', x == c); add(f'{nmj}_pm1', (abs(x - c) == 1)); add(f'{nmj}_rev', x == cu * 10 + ct)
            add(f'{nmj}_cutopen', XT == cut(ct)); add(f'{nmj}_cutclose', XU == cut(cu)); add(f'{nmj}_fam', FAM[:, c])
            add(f'{nmj}_open', XT == ct); add(f'{nmj}_close', XU == cu)
        else:
            for s in ('eq', 'pm1', 'rev', 'cutopen', 'cutclose', 'fam', 'open', 'close'): add(f'{nmj}_{s}', np.zeros(100))
    rs = pos - pos % w; row = [v for v in S[rs:pos] if v is not None]; prow = [v for v in S[max(0, rs - w):rs] if v is not None]
    add('row_x', [row.count(v) for v in x]); add('row_open', [sum(t == v // 10 for v in row) for t in XT]); add('row_close', [sum(u == v % 10 for v in row) for u in XU])
    add('prow_x', [prow.count(v) for v in x]); add('prow_fam', FAM[:, prow].sum(1) if prow else np.zeros(100)); add('day', np.full(100, pos % w))
    for nmL, V in (('EP', L), ('ROOT', L2)):
        t, u = divmod(V, 10)
        add(f'{nmL}_fam', FAM[:, V]); add(f'{nmL}_rev', x == u * 10 + t)
        for dt in (-2, -1, 1, 2): add(f'{nmL}_open{dt:+}', XT == (t + dt) % 10); add(f'{nmL}_close{dt:+}', XU == (u + dt) % 10)
        add(f'{nmL}_open_eq', XT == t); add(f'{nmL}_close_eq', XU == u); add(f'{nmL}_opencut', XT == cut(t)); add(f'{nmL}_closecut', XU == cut(u))
        add(f'{nmL}_cross_o', XT == u); add(f'{nmL}_cross_c', XU == t)
    t, u = divmod(L, 10); tot = (t + u) % 10
    add('book_open_total', XT == tot); add('book_close_total', XU == tot); add('book_total_eq', (XT + XU) % 10 == tot)
    add('book_total_cut', (XT + XU) % 10 == cut(tot)); add('book_jodi_last_oc', x == (L2 // 10) * 10 + L % 10)
    dig = {d for v in (L, L2, L3) for d in divmod(v, 10)}
    add('book_digits_last3', [(a in dig) + (b in dig) for a, b in zip(XT, XU)])
    add('book_open_sum2', XT == (L // 10 + L2 // 10) % 10); add('book_close_sum2', XU == (L % 10 + L2 % 10) % 10)
    h = np.array(H[-400:]); add('hist_all', np.bincount(h, minlength=100)); add('hist_30', np.bincount(h[-30:], minlength=100))
    last = np.full(100, 400.0)
    for i, v in enumerate(h[::-1]):
        if last[v] == 400: last[v] = i
    add('gap', last); add('hist_fam30', FAM[:, h[-30:]].sum(1))
    if not NAMES: NAMES.extend(nm)
    return np.stack(F, 1)
if __name__ == '__main__':
    X = []; i = 0; KS = []
    for k in range(1, 25):
        R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k); w = width(k)
        for r in R:
            h = [v for v in S[:r['pos']] if v is not None]
            if len(h) < 50 or not r.get('rank_all'): continue
            assert RES[i] == r['result']; X.append(feats(S, r['pos'], w).astype(np.float32)); i += 1
        print('set', k, 'width', w, 'rounds', i, flush=True)
    X = np.stack(X); n = len(RES)
    Pr = np.argsort(np.argsort(-P, 1), 1).astype(np.float32)
    XX = np.concatenate([P[:, :, None].astype(np.float32), Pr[:, :, None], X], 2)
    Y = (x[None, :] == RES[:, None])
    A1, A2 = np.where(K <= 12)[0], np.where(K > 12)[0]
    pas = lambda S, idx: (np.argsort(-S, 1)[:, :40] == RES[idx, None]).any(1).mean()
    out = ['# BOOKS study: row / column / day-to-day / cut-nc / operations / matka-book tricks + SUPREME-40 score', '',
           f'{n} rounds of Sets 1-24, {X.shape[2]} traditional features per number.', '', '| trained on | judged on | SUPREME-40 | + all traditional features | traditional features ONLY |', '|---|---|---|---|---|']
    imp = collections.Counter()
    for (tr, te, a, b) in ((A1, A2, '1-12', '13-24'), (A2, A1, '13-24', '1-12')):
        res = []
        for use in ('all', 'trad'):
            Xa = XX if use == 'all' else XX[:, :, 2:]
            m = HGB(max_iter=250, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=2000, random_state=0).fit(Xa[tr].reshape(-1, Xa.shape[2]), Y[tr].reshape(-1))
            Sx = m.predict_proba(Xa[te].reshape(-1, Xa.shape[2]))[:, 1].reshape(-1, 100); res.append(pas(Sx, te))
        out.append(f'| Sets {a} | Sets {b} | {100 * pas(P[te], te):.2f}% | {100 * res[0]:.2f}% | {100 * res[1]:.2f}% |'); print(out[-1], flush=True)
    # single-feature check: which traditional ideas beat chance on their own (top 40 by that feature, ties broken by SUPREME)
    out += ['', '## Each idea alone (top 40 by the feature, ties by SUPREME score), all 54,709 rounds; chance 40%', '', '| idea | pass rate |', '|---|---|']
    rows = []
    for j, nmj in enumerate(NAMES):
        for sgn in (1, -1):
            S_ = sgn * X[:, :, j] + 1e-3 * P; rows.append((pas(S_, np.arange(n)), nmj + ('' if sgn > 0 else ' (low first)')))
    for v, nmj in sorted(rows, reverse=True)[:25]: out.append(f'| {nmj} | {100 * v:.2f}% |')
    open('spl/books_study.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out[-30:]))
