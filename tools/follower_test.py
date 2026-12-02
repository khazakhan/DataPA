"""FOLLOWER LOGIC test (user 2026-12-02: 'what came after that number before, how many times -> the next result').
RULE (written before scoring; holdout_sets/new_charts_rule.md amendment 5):
- Charts: the 10 LOCKED new charts (clean copies).  Rounds: every round the build made a page for (50+ results before it);
  rows of a LOCKED chart that hold a 4-piece of Sets 1-29 are not scored (same as the main test).
- For round t, EP = the last result before t.  Look back over the chart's own results before t: every time EP came,
  note the next result (blanks skipped).  Rank numbers by how many times they followed EP; ties: the one that followed EP
  most recently first, then the lower number.  If fewer than k numbers ever followed EP, fill with the numbers seen
  most often in the chart so far (same tie rule).  Picks = top 1 / top 4 / top 10.
- Main score: top 4.  PASS = top-4 hits above 4% with z >= +2 on all 10 charts together AND above 4% on at least 6 of 10.
- Shown beside it (description only): top 1 / top 10 v chance, and the live SHARP PICK (EP repeat when the chart
  repeats >= 1%, else NEW FINAL 4 #1) on the same rounds.
Usage: python3 tools/follower_test.py <new dir> <out.md> [--learn]   (--learn: code check on LEARN charts only)"""
import sys, os, json, math, numpy as np
sys.path.insert(0, 'tools')
from supreme10 import rerank
N, OUT = sys.argv[1:3]; LEARNRUN = '--learn' in sys.argv
LOCKED = [2, 3, 11, 12, 13, 14, 15, 16, 18, 19]; CHARTS = [1, 4, 5, 6] if LEARNRUN else LOCKED
SETS = [f'holdout_sets/set{k:02d}.txt' for k in list(range(1, 25)) + [27, 28, 29]]
SETS += [os.path.expanduser(f'~/.cache/datascinceanal/s{k}.txt') for k in (25, 26)]
ref = set()
for f in SETS:
    if os.path.exists(f):
        for r in (l.split() for l in open(f) if l.strip()):
            ref |= {tuple(r[c:c + 4]) for c in range(len(r) - 3) if '**' not in r[c:c + 4]}
out = open(OUT, 'w')
def say(s=''): print(s, flush=True); out.write(s + '\n'); out.flush()
def pick(cnt, last, k, freq, lastf):
    order = sorted(range(100), key=lambda v: (-cnt[v], -last[v], v)); top = [v for v in order if cnt[v] > 0][:k]
    for v in sorted(range(100), key=lambda v: (-freq[v], -lastf[v], v)):
        if len(top) >= k: break
        if v not in top: top.append(v)
    return top
say('# Follower logic test (rule written before scoring)\n')
say('| Chart | rounds | top 1 | top 4 | top 10 | SHARP PICK |\n|---|---|---|---|---|---|')
H = {1: 0, 4: 0, 10: 0}; SH = 0; T = 0; up = 0
for ch in CHARTS:
    L = [l.split() for l in open(f'{N}/new{ch:02d}.txt') if l.strip()]
    toks, row = [], []
    for i, r in enumerate(L):
        for t in r: toks.append(int(t) if t.isdigit() and len(t) <= 2 else None); row.append(i)
    bad = {i for i, r in enumerate(L) if any(tuple(r[c:c + 4]) in ref for c in range(len(r) - 3))}
    J = {r['pos']: r for r in map(json.loads, open(f'{N}/new{ch:02d}_inputs.jsonl'))}
    seq = [(p, v) for p, v in enumerate(toks) if v is not None]
    cnt = np.zeros((100, 100), int); last = np.full((100, 100), -1); freq = np.zeros(100, int); lastf = np.full(100, -1)
    h = {1: 0, 4: 0, 10: 0}; sh = 0; n = 0
    for i, (p, v) in enumerate(seq):
        r = J.get(p)
        if i >= 1 and r is not None and r['pool'] and r['o'] and r['c'] and len(r['pool']) >= 40 and row[p] not in bad:
            ep = seq[i - 1][1]; top = pick(cnt[ep], last[ep], 10, freq, lastf)
            for k in h: h[k] += v in top[:k]
            s = rerank(r['pool'], r['o'], r['c']); sp = ep if r['rate'] >= 0.01 else s[0]; sh += v == sp; n += 1
        if i >= 1: e = seq[i - 1][1]; cnt[e][v] += 1; last[e][v] = i
        freq[v] += 1; lastf[v] = i
    T += n; SH += sh; up += h[4] > 0.04 * n
    for k in H: H[k] += h[k]
    say(f'| {ch} | {n} | {100*h[1]/n:.2f}% | {100*h[4]/n:.2f}% | {100*h[10]/n:.2f}% | {100*sh/n:.2f}% |')
z = lambda hits, p: (hits / T - p) / math.sqrt(p * (1 - p) / T)
say(f'| **all** | {T} | {100*H[1]/T:.2f}% (z {z(H[1], .01):+.2f}) | **{100*H[4]/T:.2f}% (z {z(H[4], .04):+.2f})** | {100*H[10]/T:.2f}% (z {z(H[10], .10):+.2f}) | {100*SH/T:.2f}% (z {z(SH, .01):+.2f}) |')
say(f'| chance | | 1% | 4% | 10% | 1% |')
say(f'\nCharts with top 4 above 4%: {up} of {len(CHARTS)}')
say('\nVERDICT: ' + ('PASS - the follower logic beats chance on fresh charts' if z(H[4], .04) >= 2 and up >= 6 else 'FAIL - no clear edge over chance on fresh charts'))
if LEARNRUN: say('\n(code check on LEARN charts only, not the test)')
