"""OC 4x4 study (user 2026-12-19): find a better OPEN 4 x CLOSE 4 grid (16 numbers, chance 16%) on the 24 DAY-24 charts.
Every result of every set is predicted from its own past only (no look-ahead).  Features per (position, side, digit);
a ranker is learned on some sets / early time and judged on unseen sets and the last 25% of time.
Usage: python3 tools/oc44_study.py build      -> spl/oc44_feats.npz
       python3 tools/oc44_study.py test       -> spl/oc44_study.md"""
import sys, os, math, re, json, time
import numpy as np
sys.path.insert(0, 'tools')
OUT = 'spl'
FEATS2 = ['step2c', 'xstep', 'colall', 'summk', 'difmk', 'ewm10', 'ewm40', 'fr400', 'lag8_14', 'rk_fr20', 'rk_step_cond', 'rk_mk2',
          'rk_ewm10', 'rk_xstep', 'rk_colall', 'rel_fr50', 'rel_step_all', 'rel_ewm40']
FEATS = ['fr5', 'fr10', 'fr20', 'fr50', 'fr150', 'frall', 'gap', 'gap2', 'step_all', 'step_cond', 'step_50', 'mk1', 'mk2',
         'xmk', 'jmk', 'lag1', 'lag2', 'lag3', 'lag4', 'lag5', 'lag6', 'lag7', 'oth1', 'oth2', 'cut_s', 'cut_o', 'nb_s',
         'wk1', 'wk2', 'col20', 'ofr20', 'cutfr20', 'rk_fr50', 'rk_step', 'rk_mk1', 'rk_gap']


SKIP_FIRST = {'24': 569}   # 2026-12-20 audit: Maharani Night's first 569 results (Apr 2021 - 20 Nov 2022) are Maharani Day's copied (569 identical panna days)


def load_set(s):
    """flat results of chart s with row/column; '**' days dropped (as the live code does); copied stretches left out (SKIP_FIRST)."""
    seq = []
    for ri, l in enumerate(open(f'day24/charts/set{s}.txt')):
        for ci, t in enumerate(l.split()):
            if re.fullmatch(r'\d\d', t): seq.append((int(t), ri, ci))
    return seq[SKIP_FIRST.get(s, 0):]


def rank_desc(x):
    r = np.empty(10); r[np.argsort(-x, kind='stable')] = np.arange(10); return r


def build_set(s, warm=60, seq=None, last_only=False, extra=False):
    seq = seq or load_set(s); V = [v for v, _, _ in seq]; n = len(V)
    by_cell = {(ri, ci): v for v, ri, ci in seq}
    X, Y, META = [], [], []
    for side in (0, 1):
        D = [v // 10 if side == 0 else v % 10 for v in V]
        O = [v % 10 if side == 0 else v // 10 for v in V]
        st = np.zeros(10); m1 = np.ones((10, 10)); m2 = np.ones((10, 10, 10)); xm = np.ones((10, 10)); jm = np.ones((100, 10))
        sc = np.zeros((10, 10)); last = np.full(10, -1); last2 = np.full(10, -1); tot = np.zeros(10)
        s2c = {}; xst = np.zeros(10); colc = {}; smk = np.ones((10, 10)); dmk = np.ones((10, 10)); ew10 = np.full(10, 0.1); ew40 = np.full(10, 0.1)
        for t in range(n):
            if t >= warm and (not last_only or t == n - 1):
                d = np.arange(10)
                hist = np.array(D[:t])
                f = {}
                for w in (5, 10, 20, 50, 150):
                    f[f'fr{w}'] = np.bincount(hist[-w:], minlength=10) / min(w, t)
                f['frall'] = tot / t
                f['gap'] = np.log1p(np.where(last >= 0, t - last, 300))
                f['gap2'] = np.log1p(np.where(last2 >= 0, t - last2, 300))
                f['step_all'] = st[(d - D[t - 1]) % 10] / max(1, st.sum())
                ps = (D[t - 1] - D[t - 2]) % 10
                f['step_cond'] = (sc[ps][(d - D[t - 1]) % 10] + 0.1) / (sc[ps].sum() + 1)
                h50 = hist[-51:]; s50 = np.bincount((h50[1:] - h50[:-1]) % 10, minlength=10)
                f['step_50'] = s50[(d - D[t - 1]) % 10] / 50
                f['mk1'] = m1[D[t - 1]] / m1[D[t - 1]].sum()
                f['mk2'] = m2[D[t - 2], D[t - 1]] / m2[D[t - 2], D[t - 1]].sum()
                f['xmk'] = xm[O[t - 1]] / xm[O[t - 1]].sum()
                jj = V[t - 1]; f['jmk'] = jm[jj] / jm[jj].sum()
                for k in range(1, 8): f[f'lag{k}'] = (d == D[t - k]).astype(float)
                f['oth1'] = (d == O[t - 1]).astype(float); f['oth2'] = (d == O[t - 2]).astype(float)
                f['cut_s'] = (d == (D[t - 1] + 5) % 10).astype(float); f['cut_o'] = (d == (O[t - 1] + 5) % 10).astype(float)
                f['nb_s'] = ((d == (D[t - 1] + 1) % 10) | (d == (D[t - 1] - 1) % 10)).astype(float)
                _, ri, ci = seq[t]
                for k, nm in ((1, 'wk1'), (2, 'wk2')):
                    v = by_cell.get((ri - k, ci)); f[nm] = np.zeros(10) if v is None else (d == (v // 10 if side == 0 else v % 10)).astype(float)
                cv = [by_cell.get((ri - k, ci)) for k in range(1, 21)]; cv = [(x // 10 if side == 0 else x % 10) for x in cv if x is not None]
                f['col20'] = np.bincount(cv, minlength=10) / max(1, len(cv)) if cv else np.zeros(10)
                oh = np.array(O[max(0, t - 20):t]); f['ofr20'] = np.bincount(oh, minlength=10) / len(oh)
                f['cutfr20'] = f['fr20'][(d + 5) % 10]
                f['rk_fr50'] = rank_desc(f['fr50']); f['rk_step'] = rank_desc(f['step_all']); f['rk_mk1'] = rank_desc(f['mk1']); f['rk_gap'] = rank_desc(-f['gap'])
                if extra:   # round-2 features (2026-12-20), off for the live model
                    p2 = ((D[t - 2] - D[t - 3]) % 10, ps)
                    f['step2c'] = (s2c.get(p2, np.zeros(10))[(d - D[t - 1]) % 10] + 0.1) / (s2c.get(p2, np.zeros(10)).sum() + 1)
                    f['xstep'] = xst[(d - O[t - 1]) % 10] / max(1, xst.sum())
                    f['colall'] = colc.get(ci, np.ones(10)) / colc.get(ci, np.ones(10)).sum()
                    f['summk'] = smk[(D[t - 1] + O[t - 1]) % 10] / smk[(D[t - 1] + O[t - 1]) % 10].sum()
                    f['difmk'] = dmk[(D[t - 1] - O[t - 1]) % 10] / dmk[(D[t - 1] - O[t - 1]) % 10].sum()
                    f['ewm10'] = ew10.copy(); f['ewm40'] = ew40.copy()
                    f['fr400'] = np.bincount(hist[-400:], minlength=10) / min(400, t)
                    f['lag8_14'] = np.bincount(hist[-14:-7], minlength=10) / 7.0
                    for nm in ('fr20', 'step_cond', 'mk2', 'ewm10', 'xstep', 'colall'): f['rk_' + nm] = rank_desc(f[nm])
                    for nm in ('fr50', 'step_all', 'ewm40'): f['rel_' + nm] = f[nm] - f[nm].mean()
                X.append(np.stack([f[k] for k in (FEATS + FEATS2 if extra else FEATS)], 1)); Y.append(D[t]); META.append((int(s), side, t, n))
            # update counters with result t
            x = D[t]
            if t >= 1: st[(x - D[t - 1]) % 10] += 1; m1[D[t - 1], x] += 1; xm[O[t - 1], x] += 1; jm[V[t - 1], x] += 1
            if t >= 2: m2[D[t - 2], D[t - 1], x] += 1; sc[(D[t - 1] - D[t - 2]) % 10][(x - D[t - 1]) % 10] += 1
            last2[x] = last[x]; last[x] = t; tot[x] += 1
            if extra:
                if t >= 3: k2 = ((D[t - 2] - D[t - 3]) % 10, (D[t - 1] - D[t - 2]) % 10); s2c.setdefault(k2, np.zeros(10))[(x - D[t - 1]) % 10] += 1
                if t >= 1: xst[(x - O[t - 1]) % 10] += 1; smk[(D[t - 1] + O[t - 1]) % 10, x] += 1; dmk[(D[t - 1] - O[t - 1]) % 10, x] += 1
                colc.setdefault(seq[t][2], np.ones(10))[x] += 1
                e = np.zeros(10); e[x] = 1; ew10 = 0.9 * ew10 + 0.1 * e; ew40 = 0.975 * ew40 + 0.025 * e
    return np.array(X), np.array(Y), np.array(META)


def build(extra=False):
    XS, YS, MS = [], [], []
    for k in range(1, 25):
        t0 = time.time(); X, Y, M = build_set(f'{k:02d}', extra=extra); XS.append(X); YS.append(Y); MS.append(M)
        print(f'set {k:02d}: {len(Y)} side-rows {time.time()-t0:.1f}s', flush=True)
    np.savez_compressed(f'{OUT}/oc44_feats{"2" if extra else ""}.npz', X=np.concatenate(XS), Y=np.concatenate(YS), M=np.concatenate(MS))
    print('saved', f'{OUT}/oc44_feats{"2" if extra else ""}.npz')


if __name__ == '__main__':
    if sys.argv[1] == 'build': build()
    if sys.argv[1] == 'build2': build(extra=True)


# ---------------- testing ----------------
def load_feats():
    z = np.load(f'{OUT}/oc44_feats.npz'); return z['X'], z['Y'], z['M']


def pair_rows(M):
    """index of open row and close row for each (set, t) present on both sides."""
    key = {}
    for i, (s, side, t, n) in enumerate(M): key.setdefault((s, t), [None, None])[side] = i
    P = np.array([v for v in key.values() if None not in v]); return P


def grid_rate(S, Y, P, mask):
    """S: (rows,10) scores -> top 4 per side; hit = both sides in their top 4."""
    top = np.argsort(-S, 1, kind='stable')[:, :4]
    inside = (top == Y[:, None]).any(1)
    o, c = inside[P[:, 0]], inside[P[:, 1]]; m = mask[P[:, 0]]
    g = (o & c)[m]; return g.mean(), o[m].mean(), c[m].mean(), m.sum()


def zval(p, n, ch=0.16): return (p - ch) * math.sqrt(n) / math.sqrt(ch * (1 - ch))


def fit_hgb(X, Y, rows, seed=0, **kw):
    from sklearn.ensemble import HistGradientBoostingClassifier
    Xl = X[rows].reshape(-1, X.shape[2]); side = np.repeat(SIDE[rows], 10)[:, None]; dg = np.tile(np.arange(10), len(rows))[:, None]
    yl = (np.tile(np.arange(10), len(rows)) == np.repeat(Y[rows], 10)).astype(int)
    m = HistGradientBoostingClassifier(max_iter=kw.get('it', 200), learning_rate=kw.get('lr', 0.05), max_leaf_nodes=kw.get('leaves', 15),
                                       min_samples_leaf=kw.get('msl', 400), l2_regularization=1.0, random_state=seed)
    m.fit(np.hstack([Xl, side, dg]), yl); return m


def pred_hgb(m, X, rows):
    Xl = X[rows].reshape(-1, X.shape[2]); side = np.repeat(SIDE[rows], 10)[:, None]; dg = np.tile(np.arange(10), len(rows))[:, None]
    return m.predict_proba(np.hstack([Xl, side, dg]))[:, 1].reshape(len(rows), 10)


def test():
    global SIDE
    X, Y, M = load_feats(); SIDE = M[:, 1]; P = pair_rows(M); N = len(Y)
    sets = M[:, 0]; frac = M[:, 2] / M[:, 3]
    splits = {'A: learn sets 1-12 -> judge sets 13-24': (sets <= 12, sets > 12),
              'B: learn sets 13-24 -> judge sets 1-12': (sets > 12, sets <= 12),
              'C: learn first 75% (all sets) -> judge last 25%': (frac < 0.75, frac >= 0.75)}
    out = ['# OC 4x4 study (OPEN 4 x CLOSE 4 = 16 numbers, chance 16%)', '', f'DAY-24 charts, {len(P)} rounds, built {time.strftime("%Y-%m-%d %H:%M")}', '']
    res = {}
    for sn, (lm, jm) in splits.items():
        out += [f'## {sn}', '', '| method | chosen on learn | learn grid | JUDGE grid | judge OPEN 4 | judge CLOSE 4 | judge rounds | z |', '|---|---|---|---|---|---|---|---|']
        # single features, either sign, chosen on learn
        best = []
        for j, nm in enumerate(FEATS):
            for sg in (1, -1):
                g, _, _, _ = grid_rate(sg * X[:, :, j] + 1e-6 * np.random.RandomState(0).rand(N, 10), Y, P, lm); best.append((g, nm, sg, j))
        best.sort(reverse=True)
        for g, nm, sg, j in best[:3]:
            S = sg * X[:, :, j] + 1e-6 * np.random.RandomState(0).rand(N, 10); jg, jo, jc, jn = grid_rate(S, Y, P, jm)
            out.append(f'| single {"+" if sg > 0 else "-"}{nm} | rank {best.index((g, nm, sg, j))+1} | {100*g:.2f}% | {100*jg:.2f}% | {100*jo:.1f}% | {100*jc:.1f}% | {jn} | {zval(jg, jn):.2f} |')
        j = FEATS.index('step_all'); S = X[:, :, j] + 1e-6 * np.random.RandomState(0).rand(N, 10)
        g = grid_rate(S, Y, P, lm)[0]; jg, jo, jc, jn = grid_rate(S, Y, P, jm)
        out.append(f'| live-style step order (step_all) | fixed | {100*g:.2f}% | {100*jg:.2f}% | {100*jo:.1f}% | {100*jc:.1f}% | {jn} | {zval(jg, jn):.2f} |')
        rows_l = np.where(lm)[0]; rows_j = np.where(jm)[0]
        t0 = time.time(); m = fit_hgb(X, Y, rows_l); S = np.zeros((N, 10)); S[rows_j] = pred_hgb(m, X, rows_j); S[rows_l] = pred_hgb(m, X, rows_l)
        g = grid_rate(S, Y, P, lm)[0]; jg, jo, jc, jn = grid_rate(S, Y, P, jm); res[sn] = (jg, jn)
        out.append(f'| ML ranker (gradient boosting, all {len(FEATS)} features) | trained on learn | {100*g:.2f}% | **{100*jg:.2f}%** | {100*jo:.1f}% | {100*jc:.1f}% | {jn} | {zval(jg, jn):.2f} |')
        print(sn, f'ML judge {100*jg:.2f}% ({time.time()-t0:.0f}s)', flush=True)
        out.append('')
    open(f'{OUT}/oc44_study.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))


if __name__ == '__main__' and sys.argv[1] == 'test': test()
