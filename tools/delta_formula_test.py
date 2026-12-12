"""DELTA FORMULAS (user 2026-12-13): EP / ROOT operations combined into formulas with Delta changes.
EP op = step (per digit) from the number before EP to EP; ROOT op = step from EP to ROOT (ROOT = follower of the earlier EP).
User examples: EP(Δy)/EP(Δx), Root(Δy)/EP(y), EP(x)/Root(Δx), EP(Δy)/Root(Δx), EP(Δx)/Root(Δy), EP(x)/EP(Δy), merged EP+ROOT.
User's Delta: -1 -> nc or cut (both), -2 -> +2, cut -> cut and nc; the rest (nc, c±1, c±2) "your best picker" -> chosen on the EARLY
half only.  ALL combinations: OPEN shift from {EP x, EP y, ROOT x, ROOT y} x {as is, Δ}, CLOSE the same, on base EP or ROOT
(128) + 6 merged.  Fair: SUPREME-40 = out-of-fold scores (sup40_oof.pkl); every choice on EARLY half of each set, judged on LATE
half + last year (last 300 rounds of each set).  Pass = result inside the list.  python3 tools/delta_formula_test.py"""
import pickle, os, collections, itertools, numpy as np
Z = pickle.load(open(os.path.expanduser('~/.cache/datascinceanal/sup40_oof.pkl'), 'rb'))
P, K, RES, H = Z['P'], Z['k'].astype(int), Z['res'].astype(int), Z['H']
OPN = {0: 'nc', 1: '+1', 2: '+2', 9: '-1', 8: '-2', 5: 'cut', 6: 'c+1', 7: 'c+2', 4: 'c-1', 3: 'c-2'}
GRP = {0: 'nc', 5: 'cut', 1: 'pm1', 9: 'pm1', 2: 'pm2', 8: 'pm2', 4: 'c1', 6: 'c1', 3: 'c2', 7: 'c2'}
FIXED = {'pm1': lambda s: [0, 5], 'pm2': lambda s: [(10 - s) % 10], 'cut': lambda s: [5, 0]}     # user's rules
OPTS = {'nc': {'nc': lambda s: [0], 'nc+cut': lambda s: [0, 5]},
        'c1': {'flip': lambda s: [(10 - s) % 10], 'both c±1': lambda s: [4, 6], 'cut+nc': lambda s: [5, 0], 'uncut (±1)': lambda s: [(s + 5) % 10], 'as is': lambda s: [s]},
        'c2': {'flip': lambda s: [(10 - s) % 10], 'both c±2': lambda s: [3, 7], 'uncut (±2)': lambda s: [(s + 5) % 10], 'as is': lambda s: [s]}}
SRC = ['EP x', 'EP y', 'ROOT x', 'ROOT y']
FORMS = [(b, so, mo, sc, mc) for b in ('EP', 'ROOT') for so in range(4) for mo in (0, 1) for sc in range(4) for mc in (0, 1)]
FORMS += [(b, 'merge', m) for b in ('EP', 'ROOT') for m in ('sum', 'sum+split', 'cancel+split')]
def fname(f):
    if f[1] == 'merge': return f'{f[0]} Res: merged EP+ROOT ({f[2]})'
    b, so, mo, sc, mc = f; t = lambda s, m: f"{SRC[s].split()[0].title().replace('Ep', 'EP')}({'Δ' if m else ''}{SRC[s].split()[1]})"
    return f'{b} Res: OPEN {t(so, mo)} · CLOSE {t(sc, mc)}'
def split(s): return [5, 0, (s + 5) % 10] if GRP[s] in ('c1', 'c2') else ([5, 0] if s == 5 else [s])
def sh(a, b): return ((b // 10 - a // 10) % 10, (b % 10 - a % 10) % 10)

def rounds():
    pos = collections.defaultdict(list)
    for i, k in enumerate(K): pos[k].append(i)
    for k, idx in pos.items():
        n = len(idx)
        for q, i in enumerate(idx):
            h = [int(v) for v in H[i]]
            if len(h) < 3: continue
            ep = h[-1]; j = max((t for t in range(len(h) - 1) if h[t] == ep), default=None)
            if j is None: continue
            root = h[j + 1]; e, r = sh(h[-2], ep), sh(ep, root)
            yield i, ('late' if q >= n // 2 else 'early'), q >= n - 300, ep, root, (e[0], e[1], r[0], r[1])

def nums(f, ep, root, ops, D):
    base = ep if f[0] == 'EP' else root; bt, bu = base // 10, base % 10
    if f[1] == 'merge':
        sides = []
        for a, c in ((ops[0], ops[2]), (ops[1], ops[3])):
            if f[2] == 'sum': sides.append([(a + c) % 10])
            elif f[2] == 'sum+split': sides.append(split((a + c) % 10))
            else:                                          # opposite ops cancel (keep the + one), the rest split into cut / step
                keep = [a] if (a + c) % 10 == 0 and a != 0 and a in (1, 2, 6, 7) else [c] if (a + c) % 10 == 0 and c != 0 else [a, c]
                sides.append(sorted({x for s in keep for x in split(s)}))
        O, C = sides
    else:
        _, so, mo, sc, mc = f
        O = D(ops[so]) if mo else [ops[so]]; C = D(ops[sc]) if mc else [ops[sc]]
    return {(bt + o) % 10 * 10 + (bu + c) % 10 for o in O for c in C}

def make_D(choice):
    def D(s):
        g = GRP[s]; return FIXED[g](s) if g in FIXED else OPTS[g][choice[g]](s)
    return D

if __name__ == '__main__':
    R = list(rounds()); print(len(R), 'rounds')
    # 1) Delta choice for nc / c±1 / c±2 on the EARLY half: hits per number over all formulas that use a Δ of that group
    choice = {'nc': 'nc', 'c1': 'flip', 'c2': 'flip'}; why = []
    for g in ('nc', 'c1', 'c2'):
        best = None
        for o in OPTS[g]:
            D = make_D(dict(choice, **{g: o})); h = m = 0
            for i, part, ly, ep, root, ops in R:
                if part != 'early': continue
                res = int(RES[i])
                for f in FORMS:
                    if f[1] == 'merge' or not ((f[2] and GRP[ops[f[1]]] == g) or (f[4] and GRP[ops[f[3]]] == g)): continue
                    S = nums(f, ep, root, ops, D); h += res in S; m += len(S)
            rate = h / max(1, m) * 100; why.append((g, o, rate)); print(g, o, f'{rate:.3f}% per number'); 
            if best is None or rate > best[1]: best = (o, rate)
        choice[g] = best[0]
    D = make_D(choice); print('chosen', choice)
    # 2) every formula: hits, sizes per part
    st = {f: {p: [0, 0, 0] for p in ('early', 'late', 'ly')} for f in FORMS}
    for i, part, ly, ep, root, ops in R:
        res = int(RES[i])
        for f in FORMS:
            S = nums(f, ep, root, ops, D)
            for p in (part, 'ly') if ly else (part,):
                z = st[f][p]; z[0] += res in S; z[1] += 1; z[2] += len(S)
    eff = lambda f, p: (st[f][p][0] / st[f][p][1]) / (st[f][p][2] / st[f][p][1] / 100) if st[f][p][1] else 0   # hit rate / chance
    rank = sorted(FORMS, key=lambda f: -eff(f, 'early'))
    # 3) lists: union of the top-N formulas (by EARLY), cut at 40; SUPREME at the same size; SUPREME-40 + votes (size 40)
    tops = (1, 3, 5, 10, 20, len(FORMS)); sel = {n: rank[:n] for n in tops}
    U = {n: {p: [0, 0, 0, 0] for p in ('early', 'late', 'ly')} for n in tops}         # union hits, rounds, size, SUP same-size hits
    W = (0, 0.002, 0.005, 0.01, 0.02, 0.05); V = {w: {p: [0, 0] for p in ('early', 'late', 'ly')} for w in W}
    rnk = {f: r for r, f in enumerate(rank)}
    for i, part, ly, ep, root, ops in R:
        res = int(RES[i]); order = np.argsort(-P[i]); allS = {f: nums(f, ep, root, ops, D) for f in rank[:20]}
        votes = np.zeros(100)
        for f in rank[:20]:
            for v in allS[f]: votes[v] += 1
        parts = (part, 'ly') if ly else (part,)
        for n in tops:
            L = []
            for f in sel[n]:
                for v in sorted(allS[f]) if f in allS else sorted(nums(f, ep, root, ops, D)):
                    if v not in L and len(L) < 40: L.append(v)
            supN = set(order[:len(L)].tolist())
            for p in parts:
                z = U[n][p]; z[0] += res in L; z[1] += 1; z[2] += len(L); z[3] += res in supN
        for w in W:
            top = set(np.argsort(-(P[i] + w * votes))[:40].tolist())
            for p in parts: V[w][p][0] += res in top; V[w][p][1] += 1
    pc = lambda a, b: a / max(1, b) * 100
    out = ['# DELTA FORMULAS (EP / ROOT operations with Delta changes) – fair test v SUPREME-40', '',
           f'{len(R)} rounds, Sets 01-24. {len(FORMS)} formulas (all OPEN/CLOSE combinations of EP x, EP y, ROOT x, ROOT y, as is or Δ, on EP or ROOT, + 6 merged).',
           "User's Delta: -1 → nc or cut, +1 → nc or cut, -2 → +2, +2 → -2, cut → cut or nc. Chosen on the EARLY half for the rest: "
           + ', '.join(f'{g} → {o}' for g, o in choice.items()) + '.', '',
           'Every choice (Delta, best formulas, weights) is made on the EARLY half of each set and judged on the LATE half + LAST YEAR. "× chance" = hit rate ÷ (list size %).', '',
           '## Your example formulas', '', '| Formula | avg size | late hit | late × chance | last year × chance |', '|---|---|---|---|---|']
    EX = [('EP', 0, 1, 1, 1), ('EP', 1, 0, 3, 1), ('EP', 2, 1, 0, 0), ('EP', 2, 1, 1, 1), ('EP', 3, 1, 0, 1), ('EP', 1, 1, 0, 0), ('EP', 'merge', 'cancel+split')]
    for f in EX:
        z = st[f]['late']; out.append(f"| {fname(f)} | {z[2]/z[1]:.2f} | {pc(z[0], z[1]):.2f}% | {eff(f, 'late'):.2f} | {eff(f, 'ly'):.2f} |")
    out += ['', '## Top 10 of all formulas (picked on EARLY, judged on LATE / LAST YEAR)', '',
            '| # | Formula | avg size | early × chance | **late × chance** | **last year × chance** |', '|---|---|---|---|---|---|']
    for r, f in enumerate(rank[:10], 1):
        z = st[f]['late']; out.append(f"| {r} | {fname(f)} | {z[2]/z[1]:.2f} | {eff(f, 'early'):.2f} | {eff(f, 'late'):.2f} | {eff(f, 'ly'):.2f} |")
    le = [eff(f, 'late') for f in FORMS]
    out += ['', f'All {len(FORMS)} formulas on the LATE half: mean {np.mean(le):.3f} × chance, best {max(le):.2f}, worst {min(le):.2f} (1.00 = pure chance).', '',
            '## Lists from the best formulas v SUPREME-40 at the SAME size', '',
            '| Formulas used (top N on early) | avg size | late: formulas | late: SUPREME same size | last year: formulas | last year: SUPREME same size |', '|---|---|---|---|---|---|']
    for n in tops:
        a, b = U[n]['late'], U[n]['ly']
        out.append(f"| top {n} | {a[2]/a[1]:.1f} | {pc(a[0], a[1]):.2f}% | {pc(a[3], a[1]):.2f}% | {pc(b[0], b[1]):.2f}% | {pc(b[3], b[1]):.2f}% |")
    out += ['', '## SUPREME-40 + formula votes (top 20 formulas push their numbers up; size stays 40)', '',
            '| vote weight | early | **late** | **last year** |', '|---|---|---|---|']
    for w in W:
        out.append(f"| {'SUPREME-40 as now' if w == 0 else w} | {pc(*V[w]['early']):.2f}% | {pc(*V[w]['late']):.2f}% | {pc(*V[w]['ly']):.2f}% |")
    bw = max(W, key=lambda w: V[w]['early'][0]); g_late = V[bw]['late'][0] - V[0]['late'][0]; g_ly = V[bw]['ly'][0] - V[0]['ly'][0]
    out += ['', f'Best weight on EARLY = {bw}: LATE {g_late:+d} rounds, LAST YEAR {g_ly:+d} rounds v SUPREME-40 as now.',
            '', '## Delta choice (early half, hits per number)', ''] + [f'- {g} → {o}: {r:.3f}%' for g, o, r in why]
    open('spl/delta_formula_test.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
