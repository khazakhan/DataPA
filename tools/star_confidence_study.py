"""★ confidence study (user 2026-11-29: 'a strong ... guaranteed number ... only one, mark * in NEW FINAL 4 only when
confident').  For every round of the 24 sets, each NEW FINAL 4 candidate (vote top 4 + FINAL 4) gets agreement signals
made only from data before the round.  We look for a signal level where ONE number hits far above the 1% of a single
number.  Learn Sets 1-12, prove Sets 13-24.  Usage: python3 tools/star_confidence_study.py"""
import sys, itertools, pickle, os
from collections import Counter
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
src = open('DataProcessing.py').read()
a = src.index("            _fl2 = [v for v in (_RRR3_PREV.get('flat') or []) if v is not None]")
b = src.index("            _RRR3_PREV['oc_final2'] = _oc2")
block = '\n'.join(l[12:] for l in src[a:b].splitlines())
rows = []   # (set, idx-half, candidate, features, hit)
for k in range(1, 25):
    R = [r for r in load(f'set{k:02d}')]; rank_all_of(k, R); S = seq_of(k)
    R = [r for r in R if r.get('rank_all')]; h_ = len(R) // 2
    for i, r in enumerate(R):
        h = [v for v in S[:r['pos']] if v is not None]
        if len(h) < 50: continue
        g = {'_RRR3_PREV': {'flat': h}, '_vote_all': r['rank_all']}; exec(block, g)
        o2, c2 = g['_oc2']['open'][:2], g['_oc2']['close'][:2]
        o1, c1 = o2[0], c2[0]
        ra = r['rank_all']; f4 = r['final4']; st = r.get('strong') or []
        last = h[-1]; recent = Counter(h[-30:])
        for v in dict.fromkeys(ra[:4] + f4):
            f = dict(vote1=ra[0] == v, vote_top4=v in ra[:4], f4=v in f4, f4_1=f4[0] == v, king=r.get('king') == v,
                     strong=v in st, strong5=v in st[:5], open2=v // 10 in o2, close2=v % 10 in c2,
                     open1=v // 10 == o1, close1=v % 10 == c1, ep=v == last, hot30=recent[v] >= 1)
            rows.append((k, i < h_, v, f, v == r['result']))
    print(f'set {k} done', file=sys.stderr)
pickle.dump(rows, open(sys.argv[1] if len(sys.argv) > 1 else '/dev/null', 'wb'))
