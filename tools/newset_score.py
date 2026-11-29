"""Score NEW sets (never used to build any rule or the SUPREME model) on their walk-forward rounds
(user 2026-11-29 'send completely new sets, check 200 rounds from each set').  Per round: NEW FINAL 4,
🎯 SHARP PICK (+ level), 🏆 SUPREME 10, 👑 SUPREME-KING-20, 🚀 NEW FINAL 10 - all with the live code / model.
Usage: python3 tools/newset_score.py 27 [28 ...]"""
import sys
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
from supreme10 import top10, rerank
src = open('DataProcessing.py').read()
a = src.index("            _fl2 = [v for v in (_RRR3_PREV.get('flat') or []) if v is not None]")
b = src.index("            _RRR3_PREV['oc_final2'] = _oc2")
block = '\n'.join(l[12:] for l in src[a:b].splitlines())
LISTS = [('NEW FINAL 4', 4), ('🎯 SHARP PICK', 1), ('🏆 SUPREME 10', 10), ('👑 SUPREME-KING-20', 20), ('🚀 NEW FINAL 10', 10)]
allr = {}
for k in map(int, sys.argv[1:]):
    R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k); rows = []
    for r in R:
        h = [v for v in S[:r['pos']] if v is not None]
        if len(h) < 50 or not r.get('rank_all'): continue
        pool = r['rank_all'][:40]; g = {'_RRR3_PREV': {'flat': h}, '_vote_all': r['rank_all']}; exec(block, g)
        o, c = g['_oc2']['open'], g['_oc2']['close']; ep = h[-1]; s = rerank(pool, o, c)
        f4 = [x for x in s if x != ep][:3] + [ep] if r['rate'] >= 0.01 else s[:4]
        op = {x: j for j, x in enumerate(o)}; cp = {x: j for j, x in enumerate(c)}
        sp = ep if r['rate'] >= 0.01 else f4[0]
        lv = 'PLAIN' if r['rate'] < 0.01 else ('STAR' if op[ep // 10] <= 1 and cp[ep % 10] == 0 else
              'STRONG' if (op[ep // 10] <= 2 and cp[ep % 10] <= 2) or r['rate'] >= 0.02 else 'SHARP')
        k20 = top10(h, pool, o, c, r['rate'], 20)
        f10 = f4 + [x for x in (t * 10 + u for t in o[:2] for u in c[:5]) if x not in f4][:6]
        res = r['result']
        rows.append({'pos': r['pos'], 'res': res, 'hit': [res in f4, res == sp, res in k20[:10], res in k20, res in f10], 'lv': lv})
    allr[k] = rows
    n = len(rows)
    print(f'\n### Set {k}: {n} rounds (walk-forward, unseen)\n\n| List | Passes | Rate | Chance |\n|---|---|---|---|')
    for j, (nm, sz) in enumerate(LISTS):
        x = sum(r['hit'][j] for r in rows); print(f'| {nm} | {x} | {100*x/n:.2f}% | {sz}% |')
    L = {}
    for r in rows: y = L.setdefault(r['lv'], [0, 0]); y[0] += r['hit'][1]; y[1] += 1
    print('\nSHARP PICK by level: ' + ', '.join(f'{lv} {y[0]}/{y[1]}' for lv, y in L.items()))
    blocks = [rows[len(rows) - 7 * (i + 1):len(rows) - 7 * i] for i in range(n // 7)]
    print(f'7-result blocks: {len(blocks)}; blocks with 1+ pass - ' + ', '.join(f'{nm} {sum(any(r["hit"][j] for r in bl) for bl in blocks)}' for j, (nm, _) in enumerate(LISTS)))
    print(f'last 7 results: ' + ' '.join(f"{r['res']:02d}" for r in rows[-7:]))
if len(allr) > 1:
    tot = [sum(r['hit'][j] for v in allr.values() for r in v) for j in range(5)]; n = sum(len(v) for v in allr.values())
    print(f'\n### All new sets: {n} rounds\n\n| List | Passes | Rate | Chance |\n|---|---|---|---|')
    for j, (nm, sz) in enumerate(LISTS): print(f'| {nm} | {tot[j]} | {100*tot[j]/n:.2f}% | {sz}% |')
    m = min(len(v) for v in allr.values())
    days = [sum(v[-b]['hit'][3] for v in allr.values()) for b in range(1, m + 1)]
    blk = [sum(any(r['hit'][3] for r in v[len(v) - 7 * b:len(v) - 7 * (b - 1)]) for v in allr.values()) for b in range(1, m // 7 + 1)]
    print(f'\nKING-20 per day (of {len(allr)} sets): avg {sum(days)/len(days):.2f}, max {max(days)}; per 7-block avg {sum(blk)/len(blk):.1f}, last block {blk[0]}')
