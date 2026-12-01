"""Parked slot-4 test (2026-12-01): drop the EP from slot 4 only when the chart repeats < 0.5% (T=0.005) instead of the
live < 1.0% (T=0.010).  Sets 27-29: no rule or model was built on them.
PASS RULE (written before the first run): change the live page only if, on NEW FINAL 4, all sets pooled, T=0.005 beats
T=0.010 with z >= +2 on the differing rounds AND it is ahead in both halves of the rounds.  Anything else = unchanged.
Other T values are shown for information only and cannot be chosen from this run.
Usage: python3 tools/slot4_newset_test.py > holdout_sets/slot4_newset_results.md"""
import sys, json, math
sys.path.insert(0, 'tools')
from supreme10 import rerank
R = []; bad = 0; chk = [0, 0, 0, 0]; skipped = 0
for k in (27, 28, 29):
    toks = open(f'holdout_sets/set{k}.txt').read().split()
    try: dump = {d['pos']: d for d in map(json.loads, open(f'holdout_sets/set{k}_r12.jsonl'))}
    except FileNotFoundError: dump = {}
    for r in sorted(map(json.loads, open(f'holdout_sets/set{k}_inputs.jsonl')), key=lambda r: r['pos']):
        if not (r['pool'] and r['o'] and r['c']): skipped += 1; continue
        h = [int(t) for t in toks[:r['pos']] if t.isdigit()]
        rate = sum(a == b for a, b in zip(h, h[1:])) / max(len(h) - 1, 1)      # exact past rate
        bad += int(toks[r['pos']]) != r['result'] or abs(rate - (r['rate'] or 0)) > 1e-3
        d = dump.get(r['pos'])
        if d and d['final4']:
            chk[0] += 1; chk[1] += d['final4'][:3] == r['pool'][:3]; chk[2] += d['king'] == h[-1]; chk[3] += d['rank12'] == r['pool'][:12]
        R.append((k, rate, h[-1], r['pool'], rerank(r['pool'], r['o'], r['c']), r['result']))
def new(x, t): return [v for v in x[4] if v != x[2]][:3] + [x[2]] if x[1] >= t else x[4][:4]
def old(x, t): return x[3][:3] + ([x[2]] if x[1] >= t and x[2] not in x[3][:3] else [x[3][3]])
n = len(R)
print(f'# Slot-4 low-repeat test on Sets 27-29 ({n} rounds, {skipped} without a page skipped)\n')
print(f'Checks: input mismatches {bad}; against saved dumps ({chk[0]} rounds): same top 3 {chk[1]}, same EP {chk[2]}, same rank 12 {chk[3]}.\n')
for nm, f in (('NEW FINAL 4 (live)', new), ('old vote FINAL 4', old)):
    print(f'## {nm}\n\n| Set | rounds | <0.5% / 0.5-1% / >=1% | T=0 (EP always) | T=0.005 (parked) | T=0.010 (live) | T=1 (EP never) |\n|---|---|---|---|---|---|---|')
    for s in (27, 28, 29, 'all'):
        L = [x for x in R if s in ('all', x[0])]; z = [sum(x[1] < .005 for x in L), sum(.005 <= x[1] < .01 for x in L)]
        print(f'| {s} | {len(L)} | {z[0]} / {z[1]} / {len(L)-sum(z)} | ' + ' | '.join(f'{h} ({100*h/len(L):.2f}%)' for h in (sum(x[5] in f(x, t) for x in L) for t in (0, .005, .01, 1))) + ' |')
    a = [x[5] in f(x, .005) for x in R]; b = [x[5] in f(x, .01) for x in R]
    g = sum(p and not q for p, q in zip(a, b)); l = sum(q and not p for p, q in zip(a, b)); m = n // 2
    z = (g - l) / math.sqrt(g + l) if g + l else 0
    print(f'\nParked v live: parked-only {g}, live-only {l}, z {z:+.2f}; halves {sum(a[:m])} v {sum(b[:m])} and {sum(a[m:])} v {sum(b[m:])}.')
    e = [x for x in R if .005 <= x[1] < .01]
    if e: print(f'Only {len(e)} rounds (0.5-1%) can differ: EP repeated {sum(x[5] == x[2] for x in e)}, the 4th number instead hit {sum(x[5] == f(x, 1)[3] for x in e)}; chance {len(e)/100:.1f}.')
    if f is new: print('VERDICT: ' + ('PASS' if z >= 2 and sum(a[:m]) > sum(b[:m]) and sum(a[m:]) > sum(b[m:]) else 'FAIL - live page unchanged'))
    h = sum(b); print(f'Live rule v chance 4%: {100*h/n:.2f}%, z {(h-.04*n)/math.sqrt(.0384*n):+.2f}.\n')
