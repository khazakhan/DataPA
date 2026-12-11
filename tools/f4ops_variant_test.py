"""NEW FINAL 4 operation-variant test (user 2026-12-11: 'from new ocjp final 4 pick the suitable x operation and y operation
from 4 ... I checked sign change, cut / non-cut, inc and dec - result came from these only').
For every round: NEW FINAL 4 (rows 1-4) -> each row's op on EP and op on ROOT (per digit shift).  Variants per digit:
orig, flip sign, cut toggle, step +1, step -1 (5 x 5 = 25 per row per base).  200 single rules (4 rows x 2 bases x 25):
chosen on the EARLY half of each set's rounds, judged on the LATE half (chance 1%).  Also small lists:
  MIX 4x4 = the 4 rows' x-ops x the 4 rows' y-ops on EP (and on ROOT);  ALL VARIANTS of row 1 (25 on EP).
53k rounds from f4deep.pkl, exact alignment.  Never sure hits."""
import pickle, sys, collections, numpy as np
sys.path.insert(0, 'tools')
from openclose_study import seq_of
D = pickle.load(open('/home/khazakhan/.cache/datascinceanal/f4deep.pkl', 'rb'))
by = collections.defaultdict(list)
for x in D: by[x['k']].append(x)
VN = ['orig', 'flip', 'cut±', 'step+1', 'step-1']
VAR = [lambda s: s, lambda s: (10 - s) % 10, lambda s: (s + 5) % 10, lambda s: (s + 1) % 10, lambda s: (s - 1) % 10]
def new4(x):
    o, c, pool, ep = x['o'], x['c'], list(x['pool'])[:40], int(x['ep'])
    op = {d: i for i, d in enumerate(o)}; cp = {d: i for i, d in enumerate(c)}
    s = sorted(pool, key=lambda v: (pool.index(v) / 39 * 10 + 2 * op[v // 10] + 2 * cp[v % 10], pool.index(v)))
    return [v for v in s if v != ep][:3] + [ep] if x['rate'] >= 0.01 else s[:4]
H = collections.defaultdict(lambda: [0, 0]); L = collections.defaultdict(lambda: [0, 0, 0])
for k, R in by.items():
    S = [v for v in seq_of(int(k)) if v is not None]; rs = [int(x['res']) for x in R]
    off = next((o for o in range(len(S) - len(rs) + 1) if S[o:o + len(rs)] == rs), None)
    if off is None: continue
    n = len(R)
    for i, x in enumerate(R):
        h = S[:off + i]; ep = h[-1]; res = rs[i]
        j = max((t for t in range(len(h) - 1) if h[t] == ep), default=None)
        if j is None: continue
        root = h[j + 1]; F = new4(x)
        half = 'late' if i >= n // 2 else 'early'; ly = i >= n - 300
        for b, base in (('EP', ep), ('ROOT', root)):
            bt, bu = base // 10, base % 10
            for r, m in enumerate(F):
                st, su = (m // 10 - bt) % 10, (m % 10 - bu) % 10
                for a, fa in enumerate(VAR):
                    for c_, fc in enumerate(VAR):
                        v = (bt + fa(st)) % 10 * 10 + (bu + fc(su)) % 10
                        for p in (half,) + (('ly',) if ly else ()):
                            z = H[(b, r, a, c_, p)]; z[0] += v == res; z[1] += 1
            xs = [(m // 10 - bt) % 10 for m in F]; ys = [(m % 10 - bu) % 10 for m in F]
            mix = {(bt + p) % 10 * 10 + (bu + q) % 10 for p in xs for q in ys}
            r1 = {(bt + fa((F[0] // 10 - bt) % 10)) % 10 * 10 + (bu + fc((F[0] % 10 - bu) % 10)) % 10 for fa in VAR for fc in VAR}
            for name, Ls in ((f'MIX 4x4 on {b}', mix), (f'row 1 all 25 variants on {b}', r1)):
                for p in (half,) + (('ly',) if ly else ()):
                    z = L[(name, p)]; z[0] += res in Ls; z[1] += 1; z[2] += len(Ls)
rules = sorted({k[:4] for k in H})
rate = lambda k, p: H[k + (p,)][0] / max(1, H[k + (p,)][1]) * 100
best = sorted(rules, key=lambda k: -rate(k, 'early'))[:10]
nm = lambda k: f'{k[0]} row {k[1]+1}: x {VN[k[2]]}, y {VN[k[3]]}'
out = ['# NEW FINAL 4 operation variants (sign flip / cut toggle / step ±1) – fair test', '',
       f'{len(rules)} single-number rules. Chosen on EARLY half, judged on LATE half and LAST YEAR. Chance 1% each.', '',
       '| Rule (top 10 on early half) | early | **late** | **last year** |', '|---|---|---|---|']
out += [f'| {nm(k)} | {rate(k, "early"):.2f}% | {rate(k, "late"):.2f}% | {rate(k, "ly"):.2f}% |' for k in best]
lr = [rate(k, 'late') for k in rules]
out += ['', f'All {len(rules)} rules on the late half: mean {np.mean(lr):.2f}%, best {max(lr):.2f}%, worst {min(lr):.2f}% (pure luck spread for one rule ~ ±0.13).',
        f'Original rows (x orig, y orig) on EP, late half: ' + ', '.join(f'row {r+1} {rate(("EP", r, 0, 0), "late"):.2f}%' for r in range(4)), '',
        '| Small list | early | late | last year | avg size | chance (size) |', '|---|---|---|---|---|---|']
for name in sorted({k[0] for k in L}):
    e, l, y = (L[(name, p)] for p in ('early', 'late', 'ly'))
    out.append(f'| {name} | {e[0]/e[1]*100:.2f}% | {l[0]/l[1]*100:.2f}% | {y[0]/y[1]*100:.2f}% | {l[2]/l[1]:.1f} | {l[2]/l[1]:.2f}% |')
open('spl/f4ops_variant_test.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
