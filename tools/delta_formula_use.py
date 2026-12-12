"""Can the DELTA FORMULAS help SUPREME-40 in any other way? (user 2026-12-13 'investigating these 2 days - how can we use them')
1 AGREEMENT: SUPREME-40 numbers that are also formula numbers v the other SUPREME-40 numbers (hit rate per number).
2 CONSENSUS: numbers given by k+ of the 134 formulas – hit rate per number (chance 1%).
3 LEARNED BLEND: logistic model on [SUPREME score, SUPREME rank, formula votes, votes of the 20 best formulas, in EP-Res, in ROOT-Res],
  trained on the EARLY half, judged on LATE half + LAST YEAR as a new 40 v SUPREME-40.  Also per set (does any set gain on both?).
python3 tools/delta_formula_use.py -> spl/delta_formula_use.md"""
import sys, numpy as np, collections
sys.path.insert(0, 'tools')
from delta_formula_test import rounds, nums, make_D, FORMS, P, RES, K
from sklearn.linear_model import LogisticRegression
D = make_D({'nc': 'nc', 'c1': 'cut+nc', 'c2': 'as is'})          # Delta chosen on the early half in delta_formula_test
R = list(rounds()); print(len(R), 'rounds', flush=True)
# formula order by early efficiency (as in the test) for "best 20"
st = collections.defaultdict(lambda: [0, 0])
for i, part, ly, ep, root, ops in R:
    if part != 'early': continue
    res = int(RES[i])
    for f in FORMS:
        S = nums(f, ep, root, ops, D); z = st[f]; z[0] += res in S; z[1] += len(S)
best20 = set(sorted(FORMS, key=lambda f: -st[f][0] / max(1, st[f][1]))[:20])
X = {p: [] for p in ('early', 'late', 'ly')}; Y = {p: [] for p in X}; G = {p: [] for p in X}; S40 = {p: [] for p in X}
agree = {p: [0, 0, 0, 0] for p in X}; cons = {p: collections.defaultdict(lambda: [0, 0]) for p in X}
for i, part, ly, ep, root, ops in R:
    res = int(RES[i]); v = np.zeros(100); vb = np.zeros(100); e = np.zeros(100); r = np.zeros(100)
    for f in FORMS:
        for n in nums(f, ep, root, ops, D):
            v[n] += 1; vb[n] += f in best20
            if f[0] == 'EP': e[n] = 1
            else: r[n] = 1
    p = P[i]; rk = np.empty(100); rk[np.argsort(-p)] = np.arange(100); top = rk < 40
    y = np.zeros(100); y[res] = 1
    F = np.stack([np.log(p + 1e-9), rk / 99, v, vb, e, r, v * (rk / 99)], 1)
    for q in (part, 'ly') if ly else (part,):
        X[q].append(F); Y[q].append(y); G[q].append(int(K[i])); S40[q].append(top)
        a = agree[q]; m = top & (v > 0); a[0] += y[m].sum(); a[1] += m.sum(); m2 = top & (v == 0); a[2] += y[m2].sum(); a[3] += m2.sum()
        for k in (1, 3, 5, 8, 12):
            m = v >= k; cons[q][k][0] += y[m].sum(); cons[q][k][1] += m.sum()
Xe = np.concatenate(X['early']); Ye = np.concatenate(Y['early'])
base = LogisticRegression(max_iter=500).fit(Xe[:, :2], Ye); full = LogisticRegression(max_iter=500).fit(Xe, Ye)
def score(q, mdl, cols):
    h = hs = 0; per = collections.defaultdict(lambda: [0, 0, 0])
    for F, y, g, top in zip(X[q], Y[q], G[q], S40[q]):
        s = mdl.predict_proba(F[:, cols])[:, 1]; t40 = np.argsort(-s)[:40]; hit = y[t40].sum(); sup = y[top].sum()
        h += hit; hs += sup; z = per[g]; z[0] += hit; z[1] += sup; z[2] += 1
    return h, hs, len(X[q]), per
out = ['# Can the Delta formulas help SUPREME-40 another way? – fair checks', '', f'{len(R)} rounds, Sets 01-24, 134 formulas. EARLY half = learn, LATE half + LAST YEAR = judge.', '',
       '## 1. Agreement: SUPREME-40 numbers that formulas also give', '', '| part | in SUPREME-40 AND a formula: hit per number | in SUPREME-40, no formula: hit per number |', '|---|---|---|']
for q in ('early', 'late', 'ly'):
    a = agree[q]; out.append(f'| {q} | {a[0]/a[1]*100:.3f}% ({int(a[1]/len(X[q]))} numbers/round) | {a[2]/a[3]*100:.3f}% |')
out += ['', '## 2. Consensus: numbers given by many formulas (chance = 1% per number)', '', '| votes ≥ | early | late | last year | numbers/round (late) |', '|---|---|---|---|---|']
for k in (1, 3, 5, 8, 12):
    c = [cons[q][k] for q in ('early', 'late', 'ly')]
    out.append(f'| {k} | {c[0][0]/max(1,c[0][1])*100:.3f}% | {c[1][0]/max(1,c[1][1])*100:.3f}% | {c[2][0]/max(1,c[2][1])*100:.3f}% | {c[1][1]/len(X["late"]):.1f} |')
out += ['', '## 3. Learned blend (SUPREME score + formula signals), new 40 v SUPREME-40', '', '| part | SUPREME-40 | SUPREME score only (re-fit) | SUPREME + formulas | change v SUPREME-40 |', '|---|---|---|---|---|']
for q in ('early', 'late', 'ly'):
    hb, hs, n, _ = score(q, base, [0, 1]); hf, _, _, per = score(q, full, list(range(7)))
    out.append(f'| {q} | {hs/n*100:.2f}% | {hb/n*100:.2f}% | {hf/n*100:.2f}% | {int(hf-hs):+d} rounds |')
    if q == 'late': perL = per
    if q == 'ly': perY = per
both = [g for g in perL if perL[g][0] > perL[g][1] and perY[g][0] > perY[g][1]]
out += ['', f'Sets that gain on BOTH late half and last year with the blend: {", ".join(f"{g:02d}" for g in sorted(both)) or "none"} '
        f'(by luck alone about 6 of 24 would).', '', 'Blend weights (standardised direction): ' + ', '.join(f'{n} {w:+.3f}' for n, w in zip(['log score', 'rank', 'votes', 'best-20 votes', 'in EP Res', 'in ROOT Res', 'votes×rank'], full.coef_[0]))]
open('spl/delta_formula_use.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
