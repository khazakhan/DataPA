"""User 2026-11-29 idea: 'CLOSE 4 holds both OPEN and CLOSE of the result' (97 with CLOSE 4 = 6 4 7 9; 80 with 2 8 0 9).
Tests on every round of the 24 sets (live code block, walk-forward): result tens AND units both in CLOSE 4
(16 numbers, chance 16%), against OPEN 4 x CLOSE 4 (16 numbers) and OPEN 4 x OPEN 4.  Learn 1-12 / prove 13-24.
Usage: python3 tools/close4_both_study.py"""
import sys, math
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
src = open('DataProcessing.py').read()
a = src.index("            _fl2 = [v for v in (_RRR3_PREV.get('flat') or []) if v is not None]")
b = src.index("            _RRR3_PREV['oc_final2'] = _oc2")
block = '\n'.join(l[12:] for l in src[a:b].splitlines())
R_ = {}
for k in range(1, 25):
    R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k); h_ = len(R) // 2
    for i, r in enumerate(R):
        h = [v for v in S[:r['pos']] if v is not None]
        if len(h) < 50 or not r.get('rank_all'): continue
        g = {'_RRR3_PREV': {'flat': h}, '_vote_all': r['rank_all']}; exec(block, g)
        o4, c4 = g['_oc2']['open'][:4], g['_oc2']['close'][:4]; t, u = divmod(r['result'], 10)
        tests = {'CLOSE 4 x CLOSE 4 (both digits in CLOSE 4)': t in c4 and u in c4,
                 'OPEN 4 x CLOSE 4 (tens in OPEN 4, units in CLOSE 4)': t in o4 and u in c4,
                 'OPEN 4 x OPEN 4 (both digits in OPEN 4)': t in o4 and u in o4,
                 'tens in CLOSE 4 (chance 40%)': t in c4}
        for nm, hit in tests.items():
            x = R_.setdefault(nm, {}).setdefault(k, [0, 0]); x[0] += hit; x[1] += 1
for nm, per in R_.items():
    ch = 0.4 if 'chance 40' in nm else 0.16
    L = [sum(per[k][j] for k in range(1, 13)) for j in (0, 1)]; P = [sum(per[k][j] for k in range(13, 25)) for j in (0, 1)]
    A = [L[0] + P[0], L[1] + P[1]]; z = (A[0] - A[1] * ch) / math.sqrt(A[1] * ch * (1 - ch))
    above = sum(1 for k in range(13, 25) if per[k][0] / per[k][1] > ch)
    print(f'| {nm} | {100*L[0]/L[1]:.2f}% | {100*P[0]/P[1]:.2f}% | {100*A[0]/A[1]:.2f}% ({A[0]} of {A[1]}) | {100*ch:.0f}% | z {z:.2f} | {above} of 12 |')
