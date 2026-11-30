"""Audit (2026-11-30): the live page's SUPREME-40 (DataProcessing dump) must equal the studied SUPREME-40
(supreme10.top40 on the study chart with blanks + cached vote 40 / OPEN / CLOSE / repeat rate), for the last
day of every one of the 24 sets.  Usage: python3 tools/sup40_live_audit.py <f4deep.pkl> <workdir with setNN_d1.txt>"""
import sys, os, json, pickle, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'tools')
import supreme10 as s10
from openclose_study import seq_of
D = pickle.load(open(sys.argv[1], 'rb')); rk = np.array([d['k'] for d in D]); W = sys.argv[2]
def one(k):
    jf = os.path.join(W, f'audit{k:02d}.json'); open(jf, 'w').write('{}')
    env = dict(os.environ, CHAT_PAGE_OFF='1', COLUMNS='230', RRR3_DUMP2=jf)
    txt = open(os.path.join(W, f'set{k:02d}_d1.txt')).read().rstrip('\n') + '\nEND\n'
    subprocess.run([sys.executable, 'DataProcessing.py'], input=txt, text=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
    L = json.load(open(jf)); d = D[np.where(rk == k)[0][-1]]
    toks = open(f'holdout_sets/set{k:02d}.txt').read().split(); idx = [i for i, t in enumerate(toks) if t.isdigit()]
    mine = s10.top40(seq_of(k)[:idx[-1]], d['pool'], d['o'], d['c'], d['rate'])
    return k, L.get('supreme40'), mine, L.get('supreme40_err')
with ThreadPoolExecutor(3) as ex:
    R = list(ex.map(one, range(1, 25)))
ok = 0
for k, live, mine, err in R:
    same = live == mine; ok += same
    print(f'set {k:02d}: ' + ('identical (same 40, same order)' if same else f'DIFFERENT {err or ""} shared {len(set(live or []) & set(mine))}/40'))
print(f'\nidentical: {ok} of 24')
