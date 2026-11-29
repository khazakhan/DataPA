"""Build a feature cache for NEW FINAL 4 rule search (user 2026-11-29 'make more strong New Final 4').
Per round: vote top 40, FINAL 2 OPEN / CLOSE orders, EP, repeat rate, result, and for each pool number:
gap since last seen, count in last 30 / 100, times it followed the EP, times it followed the ROOT,
STRONG 20 membership, family (same digit set / cut) count inside the pool top 12.  Output: pickle."""
import sys, json, pickle
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
src = open('DataProcessing.py').read()
a = src.index("            _fl2 = [v for v in (_RRR3_PREV.get('flat') or []) if v is not None]")
b = src.index("            _RRR3_PREV['oc_final2'] = _oc2")
block = '\n'.join(l[12:] for l in src[a:b].splitlines())
cut = lambda d: (d + 5) % 10
def fam(v):
    t, u = divmod(v, 10); return frozenset({t, u, cut(t), cut(u)})
out = []
for k in range(1, 25):
    R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
    strong = {}
    try:
        for l in open(f'holdout_sets/set{k:02d}_r40.jsonl'):
            j = json.loads(l); strong[j['pos']] = j.get('strong') or []
    except FileNotFoundError:
        pass
    for r in R:
        h = [v for v in S[:r['pos']] if v is not None]
        if len(h) < 50 or not r.get('rank_all'): continue
        g = {'_RRR3_PREV': {'flat': h}, '_vote_all': r['rank_all']}; exec(block, g)
        ep = h[-1]; pool = r['rank_all'][:40]
        last = {}
        for i, v in enumerate(h): last[v] = i
        L = len(h); r30 = h[-30:]; r100 = h[-100:]
        fol = {}; 
        for x, y in zip(h, h[1:]):
            if x == ep: fol[y] = fol.get(y, 0) + 1
        # ROOT = follower of the previous occurrence of EP
        root = None
        for i in range(L - 2, -1, -1):
            if h[i] == ep: root = h[i + 1]; break
        folr = {}
        if root is not None:
            for x, y in zip(h, h[1:]):
                if x == root: folr[y] = folr.get(y, 0) + 1
        top12f = [fam(v) for v in pool[:12]]
        st = set(strong.get(r['pos'], []))
        feats = [(L - 1 - last[v] if v in last else 999, r30.count(v), r100.count(v), fol.get(v, 0), folr.get(v, 0),
                  int(v in st), sum(f == fam(v) for f in top12f)) for v in pool]
        out.append(dict(k=k, pool=pool, o=g['_oc2']['open'], c=g['_oc2']['close'], ep=ep, rate=r['rate'],
                        res=r['result'], f=feats, hasst=bool(st)))
    print('set', k, len(out), file=sys.stderr, flush=True)
pickle.dump(out, open(sys.argv[1], 'wb'))
