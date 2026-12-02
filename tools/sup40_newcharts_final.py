"""New charts, final step (rule: holdout_sets/new_charts_rule.md, amendments 1-4).  Runs by itself after the build.
1. leak check on the clean copies: rows of a LEARN chart with a 4-piece also in Sets 1-29 or a LOCKED chart are not trained on;
   rows of a LOCKED chart with a 4-piece also in Sets 1-29 are not scored (history only).
2. features for every new round (supreme10.feats + efeats, the live page code); B = efeats on rows padded to 7 (true column).
3. choose A or B on 4 folds of Sets 1-24 + LEARN (single fast model, amendment 4), never looking at LOCKED charts.
4. train the chosen 4-model team on Sets 1-24 + 27-29 + LEARN; score the 10 LOCKED charts ONCE: live team v chosen team.
Usage: python3 tools/sup40_newcharts_final.py <cache dir> <new dir> <out.md> [--dry]   (--dry: learn charts only, no LOCKED)"""
import sys, os, json, pickle, math, glob, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
sys.path.insert(0, 'tools')
from supreme10 import feats, efeats
from slot4_study import load
from openclose_study import rank_all_of, seq_of
C, N, OUT = sys.argv[1:4]; DRY = '--dry' in sys.argv
LOCKED = [2, 3, 11, 12, 13, 14, 15, 16, 18, 19]; LEARN = [1, 4, 5, 6, 8, 9, 10, 17, 20, 21, 22, 23, 24, 25, 26, 27, 28]
NOTREP = {13, 14, 15}                                     # almost never repeat: shown with and without
out = open(OUT, 'w')
def say(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); out.write(s + '\n'); out.flush()
def rows_of(path):                                        # token list (None = blank), row of each token, padded index
    L = [l.split() for l in open(path) if l.strip()]; S, row, pad = [], [], []
    for i, r in enumerate(L):
        for c, t in enumerate(r):
            S.append(int(t) if t.isdigit() and len(t) <= 2 else None); row.append(i); pad.append(7 * i + c)
    P = [None] * (7 * len(L))
    for t, p in zip(S, pad): P[p] = t
    return L, S, row, pad, P
def g4(L): return {tuple(r[c:c + 4]) for r in L for c in range(len(r) - 3) if '**' not in r[c:c + 4]}
def bad_rows(L, ref):
    return {i for i, r in enumerate(L) if any(tuple(r[c:c + 4]) in ref for c in range(len(r) - 3))}
# ---- 1. leak check
SETS = {f'set{k:02d}': [l.split() for l in open(f'holdout_sets/set{k:02d}.txt') if l.strip()] for k in list(range(1, 25)) + [27, 28, 29]}
for k in (25, 26):
    if os.path.exists(f'{C}/s{k}.txt'): SETS[f'set{k}'] = [l.split() for l in open(f'{C}/s{k}.txt') if l.strip()]
REFS = set().union(*[g4(L) for L in SETS.values()])
CH = {k: rows_of(f'{N}/new{k:02d}.txt') for k in LEARN + LOCKED}
LOCK4 = set().union(*[g4(CH[k][0]) for k in LOCKED])
DROP = {k: bad_rows(CH[k][0], REFS | LOCK4) for k in LEARN}
NOSCORE = {k: bad_rows(CH[k][0], REFS) for k in LOCKED}
say('# New charts: final step\n'); say('## 1. Leak check (4 results in a row, same row)\n')
say('| Chart | group | rows | rows not used |\n|---|---|---|---|')
for k in LEARN + LOCKED:
    b = DROP.get(k, NOSCORE.get(k)); say(f'| {k} | {"LOCKED" if k in LOCKED else "learn"} | {len(CH[k][0])} | {len(b)}{" (" + str(min(b) + 1) + "-" + str(max(b) + 1) + ")" if b else ""} |')
# ---- 2. features
def chart_rounds(k, which):
    L, S, row, pad, P = CH[k]; f = f'{N}/new{k:02d}_inputs.jsonl'
    if not os.path.exists(f): return None
    XA, XB, Y, keep = [], [], [], []
    skip = DROP[k] if which == 'learn' else NOSCORE[k]
    for r in sorted(map(json.loads, open(f)), key=lambda r: r['j']):
        if not (r['pool'] and r['o'] and r['c'] and len(r['pool']) >= 40): continue
        p = r['pos']; assert S[p] == r['result'], (k, p)
        if row[p] in skip: continue
        h = [v for v in S[:p] if v is not None]; base = feats(h, r['pool'], r['o'], r['c'], r['rate'])
        XA.append(np.hstack([base, efeats(S, p)])); XB.append(np.hstack([base, efeats(P, pad[p])]))
        t = np.zeros(100, int); t[r['result']] = 1; Y.append(t); keep.append(p)
    return np.vstack(XA), np.vstack(XB), np.concatenate(Y), len(keep)
Z = np.load(f'{C}/sup.npz'); K, y = Z['k'], Z['y']; X24 = Z['X']; E24 = np.load(f'{C}/extra.npz')['E']
D = pickle.load(open(f'{C}/f4deep.pkl', 'rb'))
EB = E24.copy(); i = 0                                    # B: efeats on padded rows for the 5 / 6 column sets
for k in range(1, 25):
    R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
    L = [l.split() for l in open(f'holdout_sets/set{k:02d}.txt') if l.strip()]
    pad = [7 * a + c for a, r in enumerate(L) for c, _ in enumerate(r)]; P = [None] * (7 * len(L))
    for t, q in zip(S, pad): P[q] = t
    narrow = any(len(r) < 7 for r in L[:-1])
    for r in R:
        h = [v for v in S[:r['pos']] if v is not None]
        if len(h) < 50 or not r.get('rank_all'): continue
        assert D[i]['k'] == k and D[i]['res'] == r['result']
        if narrow: EB[100 * i:100 * i + 100] = efeats(P, pad[r['pos']])
        i += 1
assert 100 * i == len(y)
say(f'\nSets 1-24: {i} rounds; B changed the column features of the narrow sets')
W = np.load(f'{C}/new.npz'); XN, yN = W['X'], W['y']    # Sets 27-29 (7 columns: A = B)
LA, LB, LY, LK = [], [], [], []
for k in LEARN:
    r = chart_rounds(k, 'learn')
    if r is None: say(f'learn chart {k}: not built, left out'); continue
    LA.append(r[0]); LB.append(r[1]); LY.append(r[2]); LK.append(np.full(len(r[2]), k)); say(f'learn chart {k}: {r[3]} rounds')
LA, LB, LY, LK = np.vstack(LA), np.vstack(LB), np.concatenate(LY), np.concatenate(LK)
say(f'LEARN rounds used: {len(LY) // 100}')
def top40(M, X):
    s = M['A'].predict_proba(X)[:, 1].reshape(-1, 100) / M['ma'] + np.mean([m.predict_proba(X)[:, 1].reshape(-1, 100) for m in M['C']], 0) / M['mc']
    return np.argsort(-s, 1, kind='stable')[:, :40]
# ---- 3. choose A or B (amendment 4): one fast model per fold, every round scored by a model that did not see its chart
Q = os.environ.get('QUICK') == '1'
fast = lambda: HGB(max_iter=3 if Q else 300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=2000, l2_regularization=1.0,
                   early_stopping=True, validation_fraction=0.15, random_state=0)
lf = {k: j % 4 for j, k in enumerate(sorted(set(LK.tolist())))}; LF = np.array([lf[k] for k in LK])
def cv(Xs, Xl):
    hit = []
    for q in range(4):
        ts = np.isin(K, range(6 * q + 1, 6 * q + 7)); tl = LF == q
        m = fast().fit(np.vstack([Xs[~ts], Xl[~tl], np.hstack([XN[:, :23], XN[:, 23:]])]), np.concatenate([y[~ts], LY[~tl], yN]))
        for Xt, yt in ((Xs[ts], y[ts]), (Xl[tl], LY[tl])):
            p = m.predict_proba(Xt)[:, 1].reshape(-1, 100); r = yt.reshape(-1, 100).argmax(1)
            hit.append((np.argsort(-p, 1, kind='stable')[:, :40] == r[:, None]).any(1))
        say(f'fold {q} done')
    return np.concatenate(hit)
XA24, XB24 = np.hstack([X24, E24]), np.hstack([X24, EB])
if not DRY or '--cv' in sys.argv:
    hA = cv(XA24, LA); hB = cv(XB24, LB); b, c = int((hB & ~hA).sum()), int((hA & ~hB).sum())
    say(f'\n## 2. A or B (4 folds, Sets 1-24 + LEARN, {len(hA)} rounds)\n\n| A (more data) | B (+ true column) | only B / only A | z |\n|---|---|---|---|')
    say(f'| {100*hA.mean():.2f}% | {100*hB.mean():.2f}% | {b} / {c} | {(b - c) / math.sqrt(max(1, b + c)):+.2f} |')
    pick = 'B' if hB.sum() > hA.sum() else 'A'; say(f'\nChosen for the locked test: **{pick}**')
else: pick = 'A'
if DRY and not Q: say('\nDRY RUN: no locked chart touched.'); sys.exit()
if DRY:                                                   # code check on learn data only (QUICK=1), never on LOCKED
    sel = np.arange(min(len(LY), 50000)); M = {'A': fast().fit(LA[sel], LY[sel]), 'C': [fast().fit(LA[sel], LY[sel])], 'ma': 1., 'mc': 1.}
    r = LY.reshape(-1, 100).argmax(1)[:300]; t = top40(M, LA[:30000]); say('code check top40 on learn:', (t == r[:, None]).any(1).mean()); sys.exit()
# ---- 4. train the chosen team on everything allowed, score LOCKED once
Xs, Xl = (XB24, LB) if pick == 'B' else (XA24, LA)
XT = np.vstack([Xs, XN, Xl]); YT = np.concatenate([y, yN, LY]); base = dict(l2_regularization=1.0, early_stopping=True, validation_fraction=0.15)
A_ = HGB(max_iter=3 if Q else 1500, learning_rate=0.02, max_leaf_nodes=31, min_samples_leaf=2000, random_state=0, **base).fit(XT, YT); say('team A model trained')
C_ = [HGB(max_iter=3 if Q else 300, learning_rate=0.05, max_leaf_nodes=ml, min_samples_leaf=msl, random_state=s, **base).fit(XT, YT)
      for s, ml, msl in ((1, 31, 2000), (2, 15, 4000), (3, 47, 1000))]
sub = np.random.default_rng(0).choice(len(YT), 500000, replace=False)
ma = A_.predict_proba(XT[sub])[:, 1].mean(); mc = np.mean([m.predict_proba(XT[sub])[:, 1] for m in C_], 0).mean()
NEWM = {'A': A_, 'C': C_, 'ma': float(ma), 'mc': float(mc)}; pickle.dump(NEWM, open(f'{C}/newcharts_team_{pick}.pkl', 'wb'))
LIVE = pickle.load(open('tools/supreme40_model.pkl', 'rb'))
say(f'\n## 3. LOCKED TEST (scored once): live SUPREME-40 v new team {pick}\n')
say('| Chart | rounds | live | new | only new / only live | z |\n|---|---|---|---|---|---|'); allw, alln, ks, up = [], [], [], 0
for k in LOCKED:
    r = chart_rounds(k, 'locked')
    if r is None: say(f'| {k} | NOT BUILT | | | | |'); continue
    XA_, XB_, Yk, n = r; res = Yk.reshape(-1, 100).argmax(1)
    w = (top40(LIVE, XA_) == res[:, None]).any(1); x = (top40(NEWM, XB_ if pick == 'B' else XA_) == res[:, None]).any(1)
    b, c = int((x & ~w).sum()), int((w & ~x).sum()); up += x.sum() > w.sum(); allw.append(w); alln.append(x); ks.append(np.full(n, k))
    say(f'| {k} | {n} | {100*w.mean():.2f}% | {100*x.mean():.2f}% | {b} / {c} | {(b - c) / math.sqrt(max(1, b + c)):+.2f} |')
w, x, ks = np.concatenate(allw), np.concatenate(alln), np.concatenate(ks)
def row(nm, m):
    b, c = int((x[m] & ~w[m]).sum()), int((w[m] & ~x[m]).sum()); z = (b - c) / math.sqrt(max(1, b + c))
    say(f'| **{nm}** | {m.sum()} | {100*w[m].mean():.2f}% | {100*x[m].mean():.2f}% | {b} / {c} | {z:+.2f} |'); return z
z = row('all 10', np.ones(len(w), bool)); row('without 13 14 15', ~np.isin(ks, list(NOTREP)))
zl = (w.mean() - .4) / math.sqrt(.24 / len(w)); say(f'\nLive v chance 40%: z {zl:+.2f}.  Charts where new is ahead: {up} of {len(set(ks.tolist()))}.')
say('\nDECISION: ' + ('NEW TEAM BETTER - ask the user before it goes live' if z >= 2 and up >= 6 else 'NEW TEAM WORSE - closed' if z <= -2 else 'NOT DECIDED - live stays'))
