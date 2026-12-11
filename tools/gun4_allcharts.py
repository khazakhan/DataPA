"""🔫 4 GUN BULLETS on ALL ~300 SPL charts for ONE day (user 2026-12-11 'check for all sets we have 300+, with 4 GUN Bullet,
passed only last day').  For every chart scored in spl/days/DAY.json: cut the chart just before that day's result, build the
same inputs as the daily page (DataProcessing.py -> vote40, OPEN/CLOSE, rate), SUPREME rank, then GUN4 (tools/get16.py),
and check if the result is one of the 4.  Resumable: spl/gun4_allcharts_DAY.json.  Chance = 4%.
Usage: python3 tools/gun4_allcharts.py DAY [workers]"""
import os, sys, json, re, tempfile, subprocess, time
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from supreme10 import top40
from get16 import get16
DAY = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 4
OUT = f'spl/gun4_allcharts_{DAY}.json'
R = json.load(open(OUT)) if os.path.exists(OUT) else {}
D = json.load(open(f'spl/days/{DAY}.json'))
def hist(key, after, res):
    h = [t for t in open(f'spl/charts/{key}.txt').read().split() if re.fullmatch(r'\d\d', t)]
    for i in range(len(h) - 2, -1, -1):
        if h[i] == after and h[i + 1] == res: return h[:i + 1]
def one(key):
    x = D[key]; res = x.get('result')
    if not res or not re.fullmatch(r'\d\d', str(res)): return key, None
    toks = hist(key, x.get('after'), res)
    if not toks or len(toks) < 50: return key, {'skip': 'history not found / short'}
    fd, f = tempfile.mkstemp(suffix='.txt'); os.close(fd); jf = f + '.json'
    open(f, 'w').write('\n'.join('    '.join(toks[i:i + 7]) for i in range(0, len(toks), 7)) + '\nEND\n'); open(jf, 'w').write('{}')
    env = dict(os.environ, CHAT_PAGE_OFF='1', COLUMNS='230', RRR3_DUMP2=jf)
    try:
        subprocess.run([sys.executable, 'DataProcessing.py'], stdin=open(f), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env, timeout=1800)
        dd = json.load(open(jf)); oc = dd.get('oc_final2') or {}
        raw = [int(t) for t in toks]; a = (dd['vote40'], oc['open'], oc['close'], dd['rep_rate'])
        r100 = top40(raw, *a, n=100)
        get16(raw, {'open': list(oc['open']), 'close': list(oc['close']), 'pool': [int(v) for v in dd['vote40']], 'rate': float(dd['rep_rate'])}, r100)
        g = get16.gun4
        return key, {'name': x['name'], 'result': res, 'gun4': g, 'hit': int(res) in g, 'sup4': list(r100[:4]), 'n': len(toks)}
    except Exception as e:
        return key, {'skip': f'error {type(e).__name__}'}
    finally:
        for y in (f, jf):
            if os.path.exists(y): os.remove(y)
todo = [k for k in D if k not in R]
print(f'{DAY}: {len(D)} charts, {len(todo)} to do', flush=True); t0 = time.time()
with ThreadPoolExecutor(W) as ex:
    for i, (k, v) in enumerate(ex.map(one, todo), 1):
        R[k] = v; json.dump(R, open(OUT, 'w'), indent=0)
        ok = [y for y in R.values() if y and 'hit' in y]
        print(f'{i}/{len(todo)} {k} {v and (v.get("skip") or ("HIT " if v["hit"] else "miss ") + v["result"] + " " + str(v["gun4"]))}  | so far {sum(y["hit"] for y in ok)}/{len(ok)}  {time.time()-t0:.0f}s', flush=True)
subprocess.run(['git', 'checkout', '--', 'rrr_records'], stderr=subprocess.DEVNULL)
ok = [y for y in R.values() if y and 'hit' in y]
print(f'DONE {DAY}: 4 GUN BULLETS passed {sum(y["hit"] for y in ok)} of {len(ok)} charts ({sum(y["hit"] for y in ok)/max(1,len(ok))*100:.1f}%, chance 4% = {len(ok)*0.04:.1f})')
