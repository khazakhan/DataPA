"""Live SUPREME-40 v frozen slow chart learner (.003) on held-back data (user 2026-12-01 'keep the future data, then decide').
PRIMARY: Sets 25 + 26 (never used to train, choose or test any SUPREME-40 model).  Frozen, looked at once.
DECISION RULE (written before Sets 25-26 were scored): paired z over both sets >= +2 and both sets up -> learner better on
fresh data (ask the user before live); z <= -2 -> live better, idea closed; between -> NOT DECIDED, live stays.
SECONDARY (description only, these sets were seen before): each of Sets 1-24, 27-29 cut in time, first 80% / future 20%.
Usage: python3 tools/sup40_future_test.py <f4deep.pkl> <sup.npz> <extra.npz> <new.npz> <fullscan.npz> <newways.npz> <dir of sNN.txt, sNN_inputs.jsonl>"""
import sys, json, pickle, math, numpy as np
sys.path.insert(0, 'tools'); from supreme10 import feats, efeats
src = open('tools/sup40_newways.py').read(); exec(compile(src[:src.index("C = {nm:")], 'nw', 'exec'))
def cmpr(nm, x, w):
    b, c = int((x & ~w).sum()), int((w & ~x).sum()); z = (b - c) / math.sqrt(max(1, b + c))
    print(f'| {nm} | {len(x)} | {w.sum()} ({100*w.mean():.2f}%) | {x.sum()} ({100*x.mean():.2f}%) | {b} / {c} | {z:+.2f} |'); return z, b - c
HD = '| Rounds | n | live | slow learner | only learner / only live | z |\n|---|---|---|---|---|---|'
main = (rank(team) <= 40, rank(learner(.003)) <= 40); keep_rk = rk
m = rk > 25; print(f'check: 27-29 live {100*main[0][m].mean():.2f} learner {100*main[1][m].mean():.2f} (must be 43.60 / 45.32)\n')
B = pickle.load(open('tools/supreme40_model.pkl', 'rb')); XF, kk, rr_, bad = [], [], [], 0
for k in (25, 26):
    Q = [int(t) if t.isdigit() else None for t in open(f'{a[7]}/s{k}.txt').read().split()]
    for r in sorted(map(json.loads, open(f'{a[7]}/s{k}_inputs.jsonl')), key=lambda r: r['j']):
        assert Q[r['pos']] == r['result']
        if not (r['pool'] and r['o'] and r['c'] and len(r['pool']) >= 40): bad += 1; continue
        XF.append(np.hstack([feats([v for v in Q[:r['pos']] if v is not None], r['pool'], r['o'], r['c'], r['rate']), efeats(Q, r['pos'])])); kk.append(k); rr_.append(r['result'])
X = np.vstack(XF); rk, res = np.array(kk), np.array(rr_)
pr = lambda mm: mm.predict_proba(X)[:, 1].reshape(-1, 100)
team = pr(B['A']) / B['ma'] + np.mean([pr(x) for x in B['C']], 0) / B['mc']
R0, R1 = rank(team), rank(learner(.003)); w, x = R0 <= 40, R1 <= 40
print(f'# PRIMARY: fresh Sets 25-26 (no page: {bad})\n\n{HD}'); Z = []
for k in (25, 26): Z.append(cmpr(f'Set {k}', x[rk == k], w[rk == k]))
z = cmpr('**both**', x, w)[0]
for k in (25, 26): mm = np.where(rk == k)[0]; print(f'\nSet {k} last result {res[mm[-1]]:02d}: live rank {R0[mm[-1]]}, learner rank {R1[mm[-1]]}; last 24 rounds: live {w[mm[-24:]].sum()}, learner {x[mm[-24:]].sum()}', end='')
print('\n\n| Top | live | learner |\n|---|---|---|')
for t in (1, 5, 10, 20): print(f'| {t} | {100*(R0<=t).mean():.2f}% | {100*(R1<=t).mean():.2f}% |')
print('\nDECISION: ' + ('LEARNER BETTER on fresh data' if z >= 2 and all(v[1] > 0 for v in Z) else 'LIVE BETTER - idea closed' if z <= -2 else 'NOT DECIDED - live stays'))
print(f'\n# SECONDARY: first 80% / future 20% of each chart\n\n{HD}'); fut = np.zeros(len(keep_rk), bool); up = dn = eq = 0
for k in np.unique(keep_rk):
    J = np.where(keep_rk == k)[0]; J = J[int(.8 * len(J)):]; fut[J] = 1; d = int(main[1][J].sum()) - int(main[0][J].sum()); up += d > 0; dn += d < 0; eq += d == 0
for nm, g in (('1-24', keep_rk < 25), ('27-29', keep_rk > 25)):
    for l, f in (('first 80%', ~fut), ('future 20%', fut)): cmpr(f'{nm} {l}', main[1][g & f], main[0][g & f])
print(f'\nFuture 20% per chart: learner ahead {up}, live ahead {dn}, equal {eq}')
