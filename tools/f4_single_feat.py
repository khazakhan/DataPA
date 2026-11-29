"""Each feature alone on top of the live NEW FINAL 4 rule: weight chosen on Sets 1-12, proved on 13-24."""
import sys, pickle, math
sys.argv = [sys.argv[0], sys.argv[1]]
exec(open('tools/f4_deep_search.py').read().split("W0 = [0.0]")[0])
W0 = [0.0] * len(FN)
B = {p: ev(W0, p) for p in ('learn', 'prove')}
print(f"BASE learn {B['learn'][0]} ({100*B['learn'][0]/B['learn'][2]:.2f}%) prove {B['prove'][0]} ({100*B['prove'][0]/B['prove'][2]:.2f}%) #1 prove {B['prove'][1]}")
for j, name in enumerate(FN):
    bw, bh = 0, B['learn'][0]
    for g in (-4, -2, -1, -0.5, 0.5, 1, 2, 4):
        w = list(W0); w[j] = g; h = ev(w, 'learn')[0]
        if h > bh: bw, bh = g, h
    w = list(W0); w[j] = bw; p = ev(w, 'prove')
    print(f"{name:10s} w={bw:>4}: learn {bh} ({bh-B['learn'][0]:+d}) | prove {p[0]} ({p[0]-B['prove'][0]:+d}) #1 {p[1]} ({p[1]-B['prove'][1]:+d})", flush=True)
