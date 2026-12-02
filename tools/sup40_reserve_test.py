"""RESERVE confirmation of the new SUPREME-40 team A (rule: holdout_sets/reserve_rule.md, written before scoring).
Charts 29-43 (clean copies: every row holding a 4-piece already seen in Sets 1-29, new charts 1-28 or an earlier reserve
row is cut).  Live team (tools/supreme40_model.pkl) v team A (~/.cache/datascinceanal/newcharts_team_A.pkl), top 40, once.
GO LIVE if team A holds the result at least as often as live on all reserve rounds together (z >= 0); else live stays.
Usage: python3 tools/sup40_reserve_test.py <reserve dir> <team A pkl> <out.md>"""
import sys, os, json, math, pickle, glob, numpy as np
sys.path.insert(0, 'tools')
from supreme10 import feats, efeats
D, PKL, OUT = sys.argv[1:4]
LIVE = pickle.load(open('tools/supreme40_model.pkl', 'rb')); NEW = pickle.load(open(PKL, 'rb'))
def top40(M, X):
    s = M['A'].predict_proba(X)[:, 1].reshape(-1, 100) / M['ma'] + np.mean([m.predict_proba(X)[:, 1].reshape(-1, 100) for m in M['C']], 0) / M['mc']
    return np.argsort(-s, 1, kind='stable')[:, :40]
out = open(OUT, 'w')
def say(s=''): print(s, flush=True); out.write(s + '\n'); out.flush()
say('# Reserve confirmation: live SUPREME-40 v new team A (scored once)\n')
say('| Chart | rounds | live | team A | only A / only live | z |\n|---|---|---|---|---|---|')
W, A_ = [], []
for f in sorted(glob.glob(f'{D}/res*.txt'), key=lambda x: int(x.split('res')[-1][:-4])):
    k = int(f.split('res')[-1][:-4]); S = [int(t) if t.isdigit() else None for t in open(f).read().split()]
    X, R = [], []
    for r in sorted(map(json.loads, open(f[:-4] + '_inputs.jsonl')), key=lambda r: r['j']):
        if not (r['pool'] and r['o'] and r['c'] and len(r['pool']) >= 40): continue
        p = r['pos']; assert S[p] == r['result']; h = [v for v in S[:p] if v is not None]
        X.append(np.hstack([feats(h, r['pool'], r['o'], r['c'], r['rate']), efeats(S, p)])); R.append(r['result'])
    X = np.vstack(X); R = np.array(R)
    w = (top40(LIVE, X) == R[:, None]).any(1); a = (top40(NEW, X) == R[:, None]).any(1); W.append(w); A_.append(a)
    b, c = int((a & ~w).sum()), int((w & ~a).sum())
    say(f'| {k} | {len(R)} | {100*w.mean():.2f}% | {100*a.mean():.2f}% | {b} / {c} | {(b - c) / math.sqrt(max(1, b + c)):+.2f} |')
w, a = np.concatenate(W), np.concatenate(A_); b, c = int((a & ~w).sum()), int((w & ~a).sum()); z = (b - c) / math.sqrt(max(1, b + c))
say(f'| **all** | {len(w)} | {100*w.mean():.2f}% | {100*a.mean():.2f}% | {b} / {c} | {z:+.2f} |')
say(f'\nPasses per day over 24 sets: live {24*w.mean():.2f}, team A {24*a.mean():.2f} (chance 9.60).  Live v chance: z {(w.mean()-.4)/math.sqrt(.24/len(w)):+.2f}.')
say('\nDECISION: ' + ('GO LIVE with team A (not worse on the reserve charts)' if z >= 0 else 'LIVE STAYS (team A worse on the reserve charts)'))
