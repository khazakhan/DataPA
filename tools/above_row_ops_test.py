"""LAST ABOVE ROW-OPERATIONS test (user 2026-12-11: 'print the above of last row number and its operations ... then operate
these row operations with the ROOT element; check all cut, non-cut, sign change, inc/dec; test for our SUPREME-40').
Chart = rows of the set's real width (7, 6 or 5).  EP = last number, ABOVE = number directly above EP (W back), ABOVE-NEXT = the number after ABOVE (the cell
above the next result).  Last Above Row-Operation = per-digit op ABOVE -> ABOVE-NEXT (tens = x, units = y).
Rules (each 1 number, chance 1%):  that op on ROOT (user), on EP, on ABOVE-NEXT; vertical op ABOVE -> EP on ROOT.
Each with 5 x 5 digit variants: orig, sign flip, cut toggle, step +1, step -1.  Also lists: all 6 ops of the above row on ROOT,
all 25 variants on ROOT.  SUPREME-40 = fair out-of-fold scores (sup40_oof.pkl, 54k rounds).  Rules are chosen on the
EARLY half of every set and judged on the LATE half + last year (300 rounds/set).  Never sure hits.
python3 tools/above_row_ops_test.py  -> spl/above_row_ops_test.md"""
import pickle, os, collections, numpy as np
Z = pickle.load(open(os.path.expanduser('~/.cache/datascinceanal/sup40_oof.pkl'), 'rb'))
P, K, RES, H = Z['P'], Z['k'].astype(int), Z['res'].astype(int), Z['H']
VN = ['orig', 'flip', 'cut±', 'step+1', 'step-1']
VAR = [lambda s: s, lambda s: (10 - s) % 10, lambda s: (s + 5) % 10, lambda s: (s + 1) % 10, lambda s: (s - 1) % 10]
OPN = {0: 'nc', 1: '+1', 2: '+2', 9: '-1', 8: '-2', 5: 'cut', 6: 'c+1', 7: 'c+2', 4: 'c-1', 3: 'c-2'}
def sh(a, b): return ((b // 10 - a // 10) % 10, (b % 10 - a % 10) % 10)
def app(base, s, fa=0, fc=0): return (base // 10 + VAR[fa](s[0])) % 10 * 10 + (base % 10 + VAR[fc](s[1])) % 10
def opname(s): return f'{OPN[s[0]]}/{OPN[s[1]]}'

def width(k):
    import collections
    f = f'holdout_sets/set{k:02d}_live.txt' if os.path.exists(f'holdout_sets/set{k:02d}_live.txt') else f'holdout_sets/set{k:02d}.txt'
    rw = [l.split() for l in open(f) if l.strip()]
    return collections.Counter(len(r) for r in rw[:-1]).most_common(1)[0][0]

def parts(h, W=7):
    h = [int(v) for v in h]
    if len(h) < 2 * W + 1: return None
    ep = h[-1]; j = max((t for t in range(len(h) - 1) if h[t] == ep), default=None)
    if j is None: return None
    root = h[j + 1]; above, anext = h[-W - 1], h[-W]
    r = (len(h) - 1) // W; arow = h[(r - 1) * W: r * W]
    return dict(ep=ep, root=root, above=above, anext=anext, op=sh(above, anext), vop=sh(above, ep),
                rowops=[sh(arow[t], arow[t + 1]) for t in range(len(arow) - 1)])

if __name__ == '__main__':
    BASES = {'op on ROOT (user)': ('op', 'root'), 'op on EP': ('op', 'ep'), 'op on ABOVE-NEXT': ('op', 'anext'),
             'vertical op (ABOVE->EP) on ROOT': ('vop', 'root')}
    Hh = collections.defaultdict(lambda: [0, 0, 0])   # hits, n, hits outside SUP40
    L = collections.defaultdict(lambda: [0, 0, 0, 0])  # hits, n, size, hits outside SUP40
    sw = collections.defaultdict(lambda: [0, 0])      # swap test: base SUP40 hits vs swapped
    pos = collections.defaultdict(list)
    for i, k in enumerate(K): pos[k].append(i)
    for k, idx in pos.items():
        n = len(idx); W = width(int(k))
        for q, i in enumerate(idx):
            x = parts(H[i], W)
            if x is None: continue
            res = int(RES[i]); order = np.argsort(-P[i]); s40 = set(order[:40].tolist())
            per = ['late' if q >= n // 2 else 'early'] + (['ly'] if q >= n - 300 else [])
            for nm, (o, b) in BASES.items():
                for a in range(5):
                    for c in range(5):
                        v = app(x[b], x[o], a, c)
                        for p in per:
                            z = Hh[(nm, a, c, p)]; z[0] += v == res; z[1] += 1; z[2] += (v == res and res not in s40)
                        if a == 0 and c == 0 and nm == 'op on ROOT (user)':
                            for p in per:   # swap: put v in place of SUP40 #40 if missing
                                new = s40 if v in s40 else (s40 - {int(order[39])}) | {v}
                                z = sw[p]; z[0] += res in s40; z[1] += res in new
            lists = {'all 6 above-row ops on ROOT': {app(x['root'], s) for s in x['rowops']},
                     'all 25 variants of the op on ROOT': {app(x['root'], x['op'], a, c) for a in range(5) for c in range(5)},
                     'op on ROOT + op on EP (2)': {app(x['root'], x['op']), app(x['ep'], x['op'])}}
            for nm, S in lists.items():
                for p in per:
                    z = L[(nm, p)]; z[0] += res in S; z[1] += 1; z[2] += len(S); z[3] += (res in S and res not in s40)
    rt = lambda z: z[0] / max(1, z[1]) * 100
    rules = sorted({kk[:3] for kk in Hh})
    best = sorted(rules, key=lambda kk: -rt(Hh[kk + ('early',)]))[:10]
    out = ['# LAST ABOVE ROW-OPERATIONS on ROOT – fair test for SUPREME-40', '',
           'ABOVE = number directly above EP in the chart (real width per set: 7, 6 or 5 columns); op = ABOVE -> next number in that row (per digit).',
           f'{sum(Hh[(rules[0][0], 0, 0, p)][1] for p in ("early", "late"))} rounds, Sets 01-24. One number per rule, chance 1%.', '',
           '## Original op (no variant)', '', '| Rule | early | late | last year | hits outside SUPREME-40 (late) |', '|---|---|---|---|---|']
    for nm in BASES:
        e, l_, y = (Hh[(nm, 0, 0, p)] for p in ('early', 'late', 'ly'))
        out.append(f'| {nm} | {rt(e):.2f}% | {rt(l_):.2f}% | {rt(y):.2f}% | {l_[2]} of {l_[0]} |')
    out += ['', f'## All {len(rules)} variant rules (cut / non-cut / sign / inc-dec) – top 10 picked on EARLY, judged on LATE', '',
            '| Rule | x | y | early | **late** | **last year** |', '|---|---|---|---|---|---|']
    out += [f'| {kk[0]} | {VN[kk[1]]} | {VN[kk[2]]} | {rt(Hh[kk + ("early",)]):.2f}% | {rt(Hh[kk + ("late",)]):.2f}% | {rt(Hh[kk + ("ly",)]):.2f}% |' for kk in best]
    lr = [rt(Hh[kk + ('late',)]) for kk in rules]
    out += ['', f'All {len(rules)} rules, late half: mean {np.mean(lr):.2f}%, best {max(lr):.2f}%, worst {min(lr):.2f}% (chance 1%).', '',
            '## Lists', '', '| List | late | last year | avg size | chance (size) | late hits outside SUP-40 |', '|---|---|---|---|---|---|']
    for nm in sorted({kk[0] for kk in L}):
        l_, y = L[(nm, 'late')], L[(nm, 'ly')]
        out.append(f'| {nm} | {rt(l_):.2f}% | {rt(y):.2f}% | {l_[2]/l_[1]:.1f} | {l_[2]/l_[1]:.1f}% | {l_[3]} of {l_[0]} |')
    out += ['', '## Put it inside SUPREME-40 (replace #40 with the ROOT pick when missing, size stays 40)', '',
            '| Part | SUPREME-40 now | with ROOT pick | change |', '|---|---|---|---|']
    for p in ('early', 'late', 'ly'):
        a, b = sw[p]; n_ = Hh[('op on ROOT (user)', 0, 0, p)][1]
        out.append(f'| {p} | {a/n_*100:.2f}% | {b/n_*100:.2f}% | {b-a:+d} rounds |')
    open('spl/above_row_ops_test.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
