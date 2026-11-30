"""Walk-forward score of a NEW chart on the page's lists (2026-11-30, Set 29 = Jan-Nov 2026 daily chart).
For each day from --start on: the chart up to the day before goes through DataProcessing (dump only), and the day's
result is checked against NEW FINAL 4, SUPREME 10, KING-20, SUPREME-40, FFF 30 (OPEN 6 x CLOSE 5), FFF-40
(OPEN 8 x CLOSE 5), VOTE 40.  Usage: python3 tools/newset_walk.py <set.txt> <workdir> [--start N] [--jobs 3]"""
import sys, os, json, subprocess, argparse
from concurrent.futures import ThreadPoolExecutor
ap = argparse.ArgumentParser(); ap.add_argument('chart'); ap.add_argument('work'); ap.add_argument('--start', type=int, default=60)
ap.add_argument('--jobs', type=int, default=3); a = ap.parse_args(); os.makedirs(a.work, exist_ok=True)
toks = open(a.chart).read().split(); idx = [i for i, t in enumerate(toks) if t.isdigit()]
def one(j):
    pos = idx[j]; pre = toks[:pos]
    while pre and not pre[-1].isdigit(): pre.pop()
    f = os.path.join(a.work, f'r{j}.txt'); jf = f + '.json'
    open(f, 'w').write('\n'.join('    '.join(pre[i:i + 7]) for i in range(0, len(pre), 7)) + '\nEND\n'); open(jf, 'w').write('{}')
    env = dict(os.environ, CHAT_PAGE_OFF='1', COLUMNS='230', RRR3_DUMP2=jf)
    subprocess.run([sys.executable, 'DataProcessing.py'], stdin=open(f), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env, timeout=1800)
    d = json.load(open(jf)); oc = d.get('oc_final2') or {}
    o, c = oc.get('open') or [], oc.get('close') or []
    L = {'NEW FINAL 4': d.get('final4_new') or [], '🏆 SUPREME 10': d.get('supreme10') or [], '👑 KING-20': d.get('supreme20') or [],
         '🏆 SUPREME-40': d.get('supreme40') or [], '🔥 FFF 30': [t * 10 + u for t in o[:6] for u in c[:5]],
         '🔥 FFF-40': [t * 10 + u for t in o[:8] for u in c[:5]], 'VOTE 40': d.get('vote40') or []}
    os.remove(f); os.remove(jf)
    return {'j': j, 'result': int(toks[pos]), 'lists': L}
with ThreadPoolExecutor(a.jobs) as ex:
    R = list(ex.map(one, range(a.start, len(idx))))
json.dump(R, open(os.path.join(a.work, 'walk.json'), 'w'))
names = list(R[0]['lists']); N = len(R)
print(f'Walk-forward, {N} days (day {a.start + 1} to {len(idx)} of the chart), each predicted from earlier days only\n')
print('| List | Size | Passes | Rate | Chance |\n|---|---|---|---|---|')
for nm in names:
    sz = round(sum(len(r['lists'][nm]) for r in R) / N); h = sum(r['result'] in r['lists'][nm] for r in R)
    print(f'| {nm} | {sz} | {h}/{N} | {100*h/N:.1f}% | {sz}% |')
print('\nLast 10 days (newest first):\n\n| Day | Result | ' + ' | '.join(names) + ' |\n|---|---|' + '---|' * len(names))
for r in R[::-1][:10]:
    print(f"| {r['j'] + 1} | {r['result']:02d} | " + ' | '.join('✅' if r['result'] in r['lists'][nm] else '❌' for nm in names) + ' |')
