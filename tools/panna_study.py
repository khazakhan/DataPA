"""PANNA study (user 2026-12-20): which of the 22 pannas behind an OPEN / CLOSE digit comes next.  Data spl/panel/setNN.json
(tools/panel_fetch.py).  Every panna predicted from its own chart's past only; learn first 65%, tune 65-90%, FINAL newest 10%.
Usage: python3 tools/panna_study.py facts | base"""
import os, sys, json, itertools, collections, math
import numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SETS = [f'{k:02d}' for k in range(1, 25)]
def valid(p): return len(p) == 3 and [(10 if c == '0' else int(c)) for c in p] == sorted((10 if c == '0' else int(c)) for c in p)
ALLP = sorted({''.join(sorted(c, key=lambda x: 10 if x == '0' else int(x))) for c in itertools.combinations_with_replacement('1234567890', 3)})
ank = lambda p: sum(int(x) for x in p) % 10
BYANK = {a: [p for p in ALLP if ank(p) == a] for a in range(10)}
ptype = lambda p: 'triple' if len(set(p)) == 1 else ('double' if len(set(p)) == 2 else 'single')
def seqs():
    S = {}
    for s in SETS:
        R = json.load(open(f'spl/panel/set{s}.json'))['records']
        S[s] = [(o, c) for ws, dd, o, j, c in R if o and c and valid(o) and valid(c) and j == f'{ank(o)}{ank(c)}'
                and not (s == '24' and ws <= '2022-11-20')]   # 2026-12-20 audit: copied from Maharani Day before this
    return S
if __name__ == '__main__':
    S = seqs(); cmd = sys.argv[1]
    if cmd == 'facts':
        print('valid pannas', len(ALLP), 'per ank', {a: len(v) for a, v in BYANK.items()})
        allp = [p for s in S for oc in S[s] for p in oc]; n = len(allp); print('sets', len(S), 'days', sum(len(v) for v in S.values()), 'pannas', n)
        t = collections.Counter(ptype(p) for p in allp); print('type share:', {k: f'{100*v/n:.1f}% (if uniform {100*{"single":120,"double":90,"triple":10}[k]/220:.1f}%)' for k, v in t.items()})
        c = collections.Counter(allp); top = c.most_common(8); low = c.most_common()[-5:]
        print('most common:', [(p, f'{100*v/n:.2f}%') for p, v in top]); print('least common:', [(p, f'{100*v/n:.3f}%') for p, v in low])
        # within-ank: share of the most common panna of each ank
        for a in range(3): 
            cc = sorted(((c[p], p) for p in BYANK[a]), reverse=True); tot = sum(x for x, _ in cc)
            print(f'ank {a}: top3 {[(p, round(100*x/tot,1)) for x, p in cc[:3]]} ... bottom {[(p, round(100*x/tot,1)) for x, p in cc[-2:]]} (uniform {100/22:.1f}%)')

PF = ['g_freq', 'own_all', 'own_200', 'own_50', 'gap_side', 'gap_any', 'share_last_same', 'share_last_other', 'eq_last_same', 'eq_last_other',
      'share_last2_same', 'type_single', 'type_double', 'type_triple', 'wk_same', 'sum_raw', 'has0', 'rk_own_all', 'rk_g', 'other_side_freq']
def build(gfreq):
    """rows: for every position of every set and side, the 22 pannas of the TRUE ank (within-ank ranking task)."""
    S = seqs(); X, Y, META = [], [], []
    for s in SETS:
        seq = S[s]; n = len(seq)
        for side in (0, 1):
            cnt = collections.Counter(); oth = collections.Counter(); last = {}; lastany = {}; hist = []
            for t in range(n):
                p = seq[t][side]
                if t >= 100:
                    a = ank(p); cands = BYANK[a]; lp, lo = seq[t - 1][side], seq[t - 1][1 - side]; lp2 = seq[t - 2][side]
                    wk = seq[t - 7][side] if t >= 7 else ''
                    h200 = collections.Counter(hist[-200:]); h50 = collections.Counter(hist[-50:])
                    F = []
                    for q in cands:
                        sh = lambda r: len(set(q) & set(r))
                        F.append([gfreq.get(q, 0), cnt[q] / t, h200[q] / 200, h50[q] / 50,
                                  math.log1p(t - last[q]) if q in last else 7.0, math.log1p(t - lastany[q]) if q in lastany else 7.0,
                                  sh(lp), sh(lo), float(q == lp), float(q == lo), sh(lp2),
                                  float(ptype(q) == 'single'), float(ptype(q) == 'double'), float(ptype(q) == 'triple'),
                                  float(q == wk), sum(int(x) for x in q) / 27, float('0' in q), 0.0, 0.0, oth[q] / t])
                    F = np.array(F); F[:, 17] = np.argsort(np.argsort(-F[:, 1])); F[:, 18] = np.argsort(np.argsort(-F[:, 0]))
                    X.append(F); Y.append(cands.index(p)); META.append((int(s), side, t, n))
                cnt[p] += 1; oth[seq[t][1 - side]] += 1; last[p] = t; lastany[p] = t; lastany[seq[t][1 - side]] = t; hist.append(p)
    return np.array(X), np.array(Y), np.array(META)
