"""Full scan of SUPREME-40 on every round that can be predicted (user 2026-12-01 '0th to nth rounds, all sets') + the
family-count test.  Rounds: 54,709 known (cell 100 on) + the skipped early ones (50 results before, cell < 100).
Round 1-49 cannot be predicted by the live code (OPEN / CLOSE orders need 50 results); Set 24 cells < 574 = Set 13.
Folds of 6 sets: every round scored by a team that never saw its set.  Family test = same team without features 38-39.
PASS RULE (written before the run): drop the family features only if, paired v the live team, all 24-set rounds z >= +2
AND Sets 13-24 up AND new Sets 27-29 up.  Anything else = page unchanged.
Usage: python3 tools/sup40_fullscan.py <f4deep.pkl> <sup.npz> <extra.npz> <new.npz> <early dir> <cache.npz>"""
import sys, os, json, pickle, math, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
sys.path.insert(0, 'tools'); from supreme10 import feats, efeats; from openclose_study import seq_of
a = sys.argv; Z = np.load(a[2]); K, y = Z['k'], Z['y']; X = np.hstack([Z['X'], np.load(a[3])['E']]); n = len(y) // 100
D = pickle.load(open(a[1], 'rb')); rk = K[::100]; res = y.reshape(n, 100).argmax(1); assert len(D) == n and (res == [d['res'] for d in D]).all()
W = np.load(a[4]); XN = W['X']; rn = W['y'].reshape(-1, 100).argmax(1); kn = W['k'][::100]
XE, re_, ke, bad = [], [], [], 0
for k in range(1, 24):
    S = seq_of(k)
    for r in sorted(map(json.loads, open(f'{a[5]}/set{k:02d}.jsonl')), key=lambda r: r['j']):
        if not (r['pool'] and r['o'] and r['c'] and len(r['pool']) >= 40): bad += 1; continue
        assert S[r['pos']] == r['result'] and r['pos'] < 100
        h = [v for v in S[:r['pos']] if v is not None]
        XE.append(np.hstack([feats(h, r['pool'], r['o'], r['c'], r['rate']), efeats(S, r['pos'])])); re_.append(r['result']); ke.append(k)
XE = np.vstack(XE); re_, ke = np.array(re_), np.array(ke)
keep = [i for i in range(X.shape[1]) if i not in (38, 39)]
def team(Xt, yt, Ps):
    base = dict(l2_regularization=1.0, early_stopping=True, validation_fraction=0.15); ms = [HGB(max_iter=1500, learning_rate=0.02, max_leaf_nodes=31, min_samples_leaf=2000, random_state=0, **base)] + [
        HGB(max_iter=300, learning_rate=0.05, max_leaf_nodes=l, min_samples_leaf=m, random_state=s, **base) for s, l, m in ((1, 31, 2000), (2, 15, 4000), (3, 47, 1000))]
    for m in ms: m.fit(Xt, yt)
    return [np.stack([m.predict_proba(P)[:, 1].reshape(-1, 100) for m in ms]).astype(np.float32) for P in Ps]
if os.path.exists(a[6]): z = np.load(a[6]); P = {k: z[k] for k in z.files}
else:
    P = {f'{v}_{w}': np.zeros((4, m, 100), np.float32) for v in ('full', 'nofam') for w, m in (('main', n), ('early', len(re_)))}
    for q in range(4):
        te = list(range(6 * q + 1, 6 * q + 7)); t = np.isin(K, te); e = np.repeat(np.isin(ke, te), 100)
        for v, c in (('full', list(range(X.shape[1]))), ('nofam', keep)):
            pm, pe = team(X[~t][:, c], y[~t], [X[t][:, c], XE[e][:, c]]); P[v + '_main'][:, np.isin(rk, te)] = pm; P[v + '_early'][:, np.isin(ke, te)] = pe
            print('fold', q, v, file=sys.stderr, flush=True)
    P['nofam_new'] = team(X[:, keep], y, [XN[:, keep]])[0]; M = pickle.load(open('tools/supreme40_model.pkl', 'rb'))
    P['full_new'] = np.stack([m.predict_proba(XN)[:, 1].reshape(-1, 100) for m in [M['A']] + M['C']])
    np.savez_compressed(a[6], **P)
def hit(p, r): return (np.argsort(-(p[0] / p[0].mean() + p[1:].mean(0) / p[1:].mean()), 1, kind='stable')[:, :40] == r[:, None]).any(1)
H = {v: {w: hit(P[f'{v}_{w}'], r) for w, r in (('main', res), ('early', re_), ('new', rn))} for v in ('full', 'nofam')}
zc = lambda h: (h.sum() - .4 * len(h)) / math.sqrt(.24 * len(h)) if len(h) else 0
print('# SUPREME-40 full scan (every predictable round)\n\nEarly rounds added: %d (no page: %d)\n' % (len(re_), bad))
print('| Set | rounds | hits | rate | z v 40% | early part |\n|---|---|---|---|---|---|')
for k in range(1, 25):
    h = np.r_[H['full']['early'][ke == k], H['full']['main'][rk == k]]; e = H['full']['early'][ke == k]
    print(f'| {k:02d} | {len(h)} | {h.sum()} | {100*h.mean():.2f}% | {zc(h):+.2f} | {e.sum()} of {len(e)} |')
for nm, h in (('early rounds only', H['full']['early']), ('rounds used before', H['full']['main']), ('ALL 24 sets', np.r_[H['full']['early'], H['full']['main']])):
    print(f'| {nm} | {len(h)} | {h.sum()} | {100*h.mean():.2f}% | {zc(h):+.2f} | |')
print('\n## Family-count test\n\n| Rounds | with family (live) | without | z |\n|---|---|---|---|')
V = [('all 24 (incl. early)', [('early', ke > 0), ('main', rk > 0)]), ('Sets 1-12', [('early', ke <= 12), ('main', rk <= 12)]), ('Sets 13-24', [('early', ke > 12), ('main', rk > 12)]), ('new 27-29', [('new', kn > 0)])]
zs = []
for nm, L in V:
    f = np.concatenate([H['full'][w][m] for w, m in L]); g = np.concatenate([H['nofam'][w][m] for w, m in L])
    b, c = (g & ~f).sum(), (f & ~g).sum(); zs.append((b - c) / math.sqrt(b + c)); print(f'| {nm} ({len(f)}) | {100*f.mean():.2f}% | {100*g.mean():.2f}% | {zs[-1]:+.2f} |')
print('\nVERDICT: ' + ('PASS' if zs[0] >= 2 and zs[2] > 0 and zs[3] > 0 else 'FAIL - page unchanged'))
