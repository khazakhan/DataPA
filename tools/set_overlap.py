"""Share of 5-result runs (any column order kept) in Sets 27-29 that also stand in the 24 training sets (1e10 space: chance about 0)."""
S = {k: [t for t in open(f'holdout_sets/set{k:02d}.txt').read().split() if t.isdigit()] for k in list(range(1, 25)) + [27, 28, 29]}
g = {k: {tuple(v[i:i+5]) for i in range(len(v)-4)} for k, v in S.items()}
for a in (27, 28, 29):
    print(f'Set {a}:', len(g[a]), 'runs; shared:', {b: len(g[a] & g[b]) for b in g if b != a and g[a] & g[b]} or 'none')
