"""Page inputs for every round of a new set (2026-11-30, 'more data' booster for SUPREME-40): for each result from
--start on, the chart up to the day before goes through DataProcessing (dump only); saves vote 40, OPEN / CLOSE order,
repeat rate, EP and the result, one JSON line per round (resumable).  These are exactly the inputs SUPREME uses
(audit 2026-11-30: dump inputs = study cache).  Usage: python3 tools/newset_dump.py <set.txt> <out.jsonl> [--start 50] [--jobs 3]"""
import sys, os, json, subprocess, argparse, tempfile
from concurrent.futures import ThreadPoolExecutor
ap = argparse.ArgumentParser(); ap.add_argument('chart'); ap.add_argument('out'); ap.add_argument('--start', type=int, default=50)
ap.add_argument('--jobs', type=int, default=3); a = ap.parse_args()
toks = open(a.chart).read().split(); idx = [i for i, t in enumerate(toks) if t.isdigit()]
done = {json.loads(l)['j'] for l in open(a.out)} if os.path.exists(a.out) else set()
def one(j):
    pos = idx[j]; pre = toks[:pos]
    while pre and not pre[-1].isdigit(): pre.pop()
    fd, f = tempfile.mkstemp(suffix='.txt'); os.close(fd); jf = f + '.json'
    open(f, 'w').write('\n'.join('    '.join(pre[i:i + 7]) for i in range(0, len(pre), 7)) + '\nEND\n'); open(jf, 'w').write('{}')
    env = dict(os.environ, CHAT_PAGE_OFF='1', COLUMNS='230', RRR3_DUMP2=jf)
    try:
        subprocess.run([sys.executable, 'DataProcessing.py'], stdin=open(f), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env, timeout=1800)
        d = json.load(open(jf)); oc = d.get('oc_final2') or {}
        return {'j': j, 'pos': pos, 'result': int(toks[pos]), 'pool': d.get('vote40'), 'o': oc.get('open'), 'c': oc.get('close'), 'rate': d.get('rep_rate')}
    finally:
        for x in (f, jf):
            if os.path.exists(x): os.remove(x)
todo = [j for j in range(a.start, len(idx)) if j not in done]
with ThreadPoolExecutor(a.jobs) as ex, open(a.out, 'a') as fh:
    for r in ex.map(one, todo):
        fh.write(json.dumps(r) + '\n'); fh.flush()
print('done', a.chart, len(todo), 'rounds')
