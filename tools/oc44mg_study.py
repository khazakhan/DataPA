"""Stronger OC 4x4 for the 15 Mangal charts (2026-12-23). Select on VAL (results 300..151 back), report TEST (newest 150) once.
Stages: val | test f36 rank | loco | panna | week | perchart | chart SLUG | boost [val2 | test ...].  Dates assume the chart files end in the week of Mon 21 Dec 2026 (MON below)."""
import os, sys, json, math, datetime, numpy as np, warnings
warnings.filterwarnings('ignore')
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'tools')
import oc44, oc44_study as o
from sklearn.linear_model import LogisticRegression
C = 'mangal-morning mangal-day mangal-night milan-morning madhyana subhodaya pushpa pushpa-day pushpa-night mangal-bazar bahubali triveni-morning triveni-day mahalaxmi sitara-bazar'.split()
K = 150; MON = datetime.date(2026, 12, 21)
# ---- per chart features + dates
XS, YS, MS, DATES = [], [], [], []
famd = {}                                                       # date -> list of (open, close) of all charts
seqs = {}
for ci, c in enumerate(C):
    t = open(f'spl/charts/mg_{c}.txt').read().split(); L = len(t) - 1; base = L - L % 7
    seq = [(int(v), i // 7, i % 7) for i, v in enumerate(t) if v != '**']
    dts = [MON + datetime.timedelta(i - base) for i, v in enumerate(t) if v != '**']
    seqs[c] = (seq, dts)
    for (v, _, _), d in zip(seq, dts): famd.setdefault(d, []).append((v // 10, v % 10))
for ci, c in enumerate(C):
    seq, dts = seqs[c]
    X, Y, M = o.build_set(str(ci + 1), seq=seq, extra=True)
    F = []
    for side, tt in zip(M[:, 1], M[:, 2]):
        d0 = dts[tt]; y = famd.get(d0 - datetime.timedelta(1), [])
        w7 = [p for k in range(1, 8) for p in famd.get(d0 - datetime.timedelta(k), [])]
        same = np.bincount([p[side] for p in y], minlength=10) / max(1, len(y)); oth = np.bincount([p[1 - side] for p in y], minlength=10) / max(1, len(y))
        f7 = np.bincount([p[side] for p in w7], minlength=10) / max(1, len(w7))
        F.append(np.stack([same, oth, f7, o.rank_desc(same), o.rank_desc(f7)], 1))
    X = np.concatenate([X, np.array(F)], 2)
    M = np.hstack([M, np.full((len(M), 1), ci)])
    XS.append(X); YS.append(Y); MS.append(M)
X = np.concatenate(XS); Y = np.concatenate(YS); M = np.concatenate(MS)        # M: s, side, t, n, chart
pos = M[:, 3] - M[:, 2]                                                          # 1 = newest
TEST = pos <= K; VAL = (pos > K) & (pos <= 2 * K)
o.SIDE = M[:, 1]
n36, n54 = len(o.FEATS), len(o.FEATS) + len(o.FEATS2)
SETS = {'f36': list(range(n36)), 'f54': list(range(n54)), 'f36fam': list(range(n36)) + list(range(n54, n54 + 5)), 'f54fam': list(range(n54 + 5))}
P = o.pair_rows(np.stack([M[:, 4], M[:, 1], M[:, 2], M[:, 3]], 1))
rk = lambda S: np.argsort(np.argsort(S, 1), 1)
def grid(S, mask):
    top = np.argsort(-S, 1, kind='stable')[:, :4]; ins = (top == Y[:, None]).any(1)
    oo, cc = ins[P[:, 0]], ins[P[:, 1]]; m = mask[P[:, 0]]
    return (oo & cc)[m].mean(), oo[m].mean(), cc[m].mean(), int(m.sum())
def fit_pred(cols, tr, te, cfg=oc44.CFG, C_=0.05):
    Xc = X[:, :, cols]; mu = Xc[tr].reshape(-1, len(cols)).mean(0); sd = Xc[tr].reshape(-1, len(cols)).std(0) + 1e-9
    lr = LogisticRegression(C=C_, max_iter=500).fit(oc44.long_X((Xc[tr] - mu) / sd, M[tr, 1]), (np.tile(np.arange(10), tr.sum()) == np.repeat(Y[tr], 10)).astype(int))
    pl = lr.decision_function(oc44.long_X((Xc - mu) / sd, M[:, 1])).reshape(-1, 10)
    gb = o.fit_hgb(Xc, Y, np.where(tr)[0], **cfg); pg = o.pred_hgb(gb, Xc, np.arange(len(Y)))
    return pl, pg
def report(tag, S, mask): g = grid(S, mask); print(f'{tag:34s} grid {g[0]:.2%}  open4 {g[1]:.1%} close4 {g[2]:.1%}  n={g[3]}', flush=True); return g[0]
# baselines on the full X
mdl = oc44.load_model()
Xc = X[:, :, :n36]
pl0 = mdl['lr'].decision_function(oc44.long_X((Xc - mdl['mu']) / mdl['sd'], M[:, 1])).reshape(-1, 10)
Xl = Xc.reshape(-1, n36); pg0 = mdl['gb'].predict_proba(np.hstack([Xl, np.repeat(M[:, 1], 10)[:, None], np.tile(np.arange(10), len(Y))[:, None]]))[:, 1].reshape(-1, 10)
S0 = rk(pl0) + rk(pg0) + 1e-3 * pg0
fr = X[:, :, o.FEATS.index('fr150')]
stage = sys.argv[1]
if stage == 'val':
    report('CURRENT model (24 sets)', S0, VAL); report('frequency 150', fr, VAL)
    tr = pos > 2 * K
    for nm, cols in SETS.items():
        pl, pg = fit_pred(cols, tr, None)
        report(f'MANGAL {nm} rank-avg', rk(pl) + rk(pg) + 1e-3 * pg, VAL); report(f'MANGAL {nm} LR only', pl, VAL); report(f'MANGAL {nm} GB only', pg, VAL)
        report(f'MANGAL {nm} + CURRENT (4-way)', rk(pl) + rk(pg) + rk(pl0) + rk(pg0) + 1e-3 * pg, VAL)
elif stage == 'test':
    cols = SETS[sys.argv[2]]; mode = sys.argv[3]
    report('CURRENT model (24 sets)', S0, TEST); report('frequency 150', fr, TEST)
    report('own chart all-history top 4 (frall)', X[:, :, o.FEATS.index('frall')], TEST)
    tr0 = pos > K; pool = np.zeros((2, 10))
    for sd in (0, 1): pool[sd] = np.bincount(Y[tr0 & (M[:, 1] == sd)], minlength=10)
    report('FIXED Mangal-pool top 4 digits', pool[M[:, 1]] + 0.0, TEST); print('pool open', np.argsort(-pool[0])[:4], 'close', np.argsort(-pool[1])[:4])
    pl, pg = fit_pred(cols, pos > K, None)
    S = {'rank': rk(pl) + rk(pg) + 1e-3 * pg, 'lr': pl, 'gb': pg, '4way': rk(pl) + rk(pg) + rk(pl0) + rk(pg0) + 1e-3 * pg}[mode]
    g = report(f'NEW {sys.argv[2]} {mode}', S, TEST); n = TEST[P[:, 0]].sum()
    print(f'z v 16%: {o.zval(g, n):+.2f}  | current z {o.zval(grid(S0, TEST)[0], n):+.2f}')
    top = lambda S: np.argsort(-S, 1, kind="stable")[:, :4]; ins = lambda S: (top(S) == Y[:, None]).any(1)
    a = (ins(S)[P[:, 0]] & ins(S)[P[:, 1]]); b = (ins(S0)[P[:, 0]] & ins(S0)[P[:, 1]]); m = TEST[P[:, 0]]
    print('new-only hits', int((a & ~b)[m].sum()), 'current-only hits', int((b & ~a)[m].sum()))
    for ci, c in enumerate(C):
        mm = m & (M[P[:, 0], 4] == ci); print(f'  {c:16s} new {a[mm].mean():.1%}  current {b[mm].mean():.1%}')
    halves = [m & (pos[P[:, 0]] > 75), m & (pos[P[:, 0]] <= 75)]
    print('halves new', [f'{a[h].mean():.1%}' for h in halves], 'current', [f'{b[h].mean():.1%}' for h in halves])
if stage == 'loco':
    cols = SETS['f36']; m = TEST[P[:, 0]]; a = np.zeros(len(P), bool)
    for ci, c in enumerate(C):
        tr = (pos > K) & (M[:, 4] != ci)
        pl, pg = fit_pred(cols, tr, None); S = rk(pl) + rk(pg) + 1e-3 * pg
        top = np.argsort(-S, 1, kind='stable')[:, :4]; ins = (top == Y[:, None]).any(1)
        h = ins[P[:, 0]] & ins[P[:, 1]]; mm = m & (M[P[:, 0], 4] == ci); a[mm] = h[mm]
        print(f'  {c:16s} trained on the other 14: {h[mm].mean():.1%}', flush=True)
    print(f'LEAVE-ONE-CHART-OUT grid {a[m].mean():.2%} n={m.sum()} z {o.zval(a[m].mean(), m.sum()):+.2f}')
if stage == 'panna':
    PF = json.load(open('spl/mg_panna_freq.json')); m = TEST[P[:, 0]]
    pl, pg = fit_pred(SETS['f36'], pos > K, None); S1 = rk(pl) + rk(pg) + 1e-3 * pg
    rec = {}
    for c in C:
        for d, op, j, cp in json.load(open(f'spl/charts/mgp_{c}.json'))['records']: rec[(c, d)] = (op, j, cp)
    out = {'cur': [0, 0, 0], 'new': [0, 0, 0]}; wk = {'cur': [0, 0], 'new': [0, 0]}
    for k in np.where(m)[0]:
        io, ic = P[k]; ci = M[io, 4]; c = C[ci]; tt = M[io, 2]; d = seqs[c][1][tt]; y = seqs[c][0][tt][0]
        for tag, S in (('cur', S0), ('new', S1)):
            od = np.argsort(-S[io], kind='stable')[:4]; cd = np.argsort(-S[ic], kind='stable')[:4]
            if d >= datetime.date(2026, 12, 16): wk[tag][0] += (y // 10 in od and y % 10 in cd); wk[tag][1] += 1
            r = rec.get((c, d.isoformat()))
            if not r or r[1] != f'{y:02d}': continue
            out[tag][0] += r[0] in [p for x in od for p in PF['open'][str(x)]]; out[tag][1] += r[2] in [p for x in cd for p in PF['close'][str(x)]]; out[tag][2] += 1
    for tag in out: print(tag, 'OPEN panna %.2f%%  CLOSE panna %.2f%%  n=%d' % (100 * out[tag][0] / out[tag][2], 100 * out[tag][1] / out[tag][2], out[tag][2]), '| OC 4x4 16-22 Dec', wk[tag])
if stage == 'week':
    pl, pg = fit_pred(SETS['f36'], pos > K, None); S1 = rk(pl) + rk(pg) + 1e-3 * pg
    m = TEST[P[:, 0]]; T = {}
    for k in np.where(m)[0]:
        io, ic = P[k]; c = C[M[io, 4]]; tt = M[io, 2]; d = seqs[c][1][tt]; y = seqs[c][0][tt][0]
        if d < datetime.date(2026, 12, 16): continue
        for tag, S in (('NEW', S1), ('OLD', S0)):
            od = np.argsort(-S[io], kind='stable')[:4]; cd = np.argsort(-S[ic], kind='stable')[:4]
            r = T.setdefault((tag, d), [0, 0, 0, 0]); a, b = y // 10 in od, y % 10 in cd; r[0] += a; r[1] += b; r[2] += a and b; r[3] += 1
    for tag in ('NEW', 'OLD'):
        tot = [0, 0, 0, 0]; print(tag)
        for d in sorted(x[1] for x in T if x[0] == tag):
            r = T[(tag, d)]; tot = [p + q for p, q in zip(tot, r)]; print(f'  {d:%a %d}  OPEN {r[0]}/{r[3]}  CLOSE {r[1]}/{r[3]}  JODI {r[2]}')
        print(f'  TOTAL OPEN {tot[0]}/{tot[3]} ({tot[0]/tot[3]:.0%})  CLOSE {tot[1]}/{tot[3]} ({tot[1]/tot[3]:.0%})  JODI {tot[2]}')
if stage == 'perchart':
    pl, pg = fit_pred(SETS['f36'], pos > K, None); S1 = rk(pl) + rk(pg) + 1e-3 * pg
    m = TEST[P[:, 0]]; out = []
    for k in np.where(m)[0]:
        io, ic = P[k]; c = C[M[io, 4]]; tt = M[io, 2]; d = seqs[c][1][tt]; y = seqs[c][0][tt][0]
        od = np.argsort(-S1[io], kind='stable')[:4]; cd = np.argsort(-S1[ic], kind='stable')[:4]
        out.append([d.isoformat(), c, int(y), bool(y // 10 in od), bool(y % 10 in cd)])
    json.dump(out, open('/tmp/claude-1000/s/261987418315/scratchpad/new7.json', 'w')); print(len(out))
if stage == 'chart':
    pl, pg = fit_pred(SETS['f36'], pos > K, None); S1 = rk(pl) + rk(pg) + 1e-3 * pg; ci = C.index(sys.argv[2])
    for k in np.where(TEST[P[:, 0]] & (M[P[:, 0], 4] == ci))[0]:
        io, ic = P[k]; tt = M[io, 2]; d = seqs[C[ci]][1][tt]; y = seqs[C[ci]][0][tt][0]
        if d >= datetime.date(2026, 12, 15): print(d, y, sorted(np.argsort(-S1[io], kind='stable')[:4].tolist()), sorted(np.argsort(-S1[ic], kind='stable')[:4].tolist()))
if stage == 'boost':
    ORDER = ['subhodaya', 'mangal-morning', 'triveni-morning', 'milan-morning', 'bahubali', 'mahalaxmi', 'pushpa', 'madhyana', 'triveni-day',
             'pushpa-day', 'mangal-day', 'mangal-night', 'pushpa-night', 'sitara-bazar', 'mangal-bazar']
    byd = {}
    for c in C:
        for (v, _, _), d in zip(*seqs[c]): byd.setdefault(d, {})[c] = v
    SDF = []
    for i in range(len(Y)):
        c = C[M[i, 4]]; side = M[i, 1]; d = seqs[c][1][M[i, 2]]; e = [byd[d][x] for x in ORDER[:ORDER.index(c)] if x in byd.get(d, {})]
        sm_ = np.bincount([(v // 10 if side == 0 else v % 10) for v in e], minlength=10) / max(1, len(e))
        ot = np.bincount([(v % 10 if side == 0 else v // 10) for v in e], minlength=10) / max(1, len(e))
        jd = np.bincount([d_ for v in e for d_ in (v // 10, v % 10)], minlength=10) / max(1, 2 * len(e))
        SDF.append(np.stack([sm_, ot, jd, np.full(10, len(e) / 14)], 1))
    X = np.concatenate([X, np.array(SDF)], 2); base = SETS['f36']; sdc = list(range(n54 + 5, n54 + 9))
    if len(sys.argv) > 2 and sys.argv[2] == 'val2':
        VAL2 = (pos > 2 * K) & (pos <= 3 * K); tr = pos > 3 * K; c3 = dict(it=100, lr=0.05, leaves=5, msl=1500); c2 = dict(it=300, lr=0.05, leaves=15, msl=400)
        for tag, cols, cfg in (('B0 baseline', base, oc44.CFG), ('B3 small GB', base, c3), ('B2 big GB', base, c2), ('B1 same-day', base + sdc, oc44.CFG), ('B3+B1', base + sdc, c3)):
            pl, pg = fit_pred(cols, tr, None, cfg=cfg); report('VAL2 ' + tag, rk(pl) + rk(pg) + 1e-3 * pg, VAL2)
        sys.exit()
    if len(sys.argv) > 2 and sys.argv[2] == 'test':
        c3 = dict(it=100, lr=0.05, leaves=5, msl=1500); tr = pos > K; m = TEST[P[:, 0]]
        R = {}
        for tag, cols, cfg in (('BASE (live now)', base, oc44.CFG), (sys.argv[3], eval(sys.argv[4]), eval(sys.argv[5]))):
            pl, pg = fit_pred(cols, tr, None, cfg=cfg); S = rk(pl) + rk(pg) + 1e-3 * pg; R[tag] = report('TEST ' + tag, S, TEST)
            ins = (np.argsort(-S, 1, kind='stable')[:, :4] == Y[:, None]).any(1); R[tag + 'h'] = ins[P[:, 0]] & ins[P[:, 1]]
        a_, b_ = R[sys.argv[3] + 'h'][m], R['BASE (live now)h'][m]; print('new-only', int((a_ & ~b_).sum()), 'base-only', int((b_ & ~a_).sum()))
        sys.exit()
    tr = pos > 2 * K
    def show(tag, pl, pg):
        report(tag + ' rank-avg', rk(pl) + rk(pg) + 1e-3 * pg, VAL)
    show('B0 baseline f36', *fit_pred(base, tr, None))
    show('B1 f36 + SAME-DAY earlier charts', *fit_pred(base + sdc, tr, None))
    show('B2 f36 GB 300 trees 15 leaves', *fit_pred(base, tr, None, cfg=dict(it=300, lr=0.05, leaves=15, msl=400)))
    show('B3 f36 GB 100 trees 5 leaves', *fit_pred(base, tr, None, cfg=dict(it=100, lr=0.05, leaves=5, msl=1500)))
    show('B4 f36 LR C=0.01', *fit_pred(base, tr, None, C_=0.01))
    show('B5 f36 LR C=0.5', *fit_pred(base, tr, None, C_=0.5))
    # B6: recent-only training (last 400 results per chart before VAL)
    show('B6 f36 recent 400 only', *fit_pred(base, tr & (pos <= 2 * K + 400), None))
    # B7: 3 seeds GB averaged (row subsample via different random 80% of training rows)
    rng = np.random.default_rng(0); P_ = []; L_ = []
    for sd in range(3):
        sub = tr & (rng.random(len(Y)) < 0.8); a, b = fit_pred(base, sub, None); L_.append(a); P_.append(b)
    show('B7 f36 bagged x3', np.mean(L_, 0), np.mean(P_, 0))
