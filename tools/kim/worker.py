"""KIM study worker: run inside an isolated project copy. For each (chart, cut) job, run the page on the history before the cut
and save Team A 40 + vote40 + DEEP-free extras.  rrr_records reset from a pristine copy before every run (no leak between rounds).
Usage: python3 worker.py COPYDIR JOBS.json OUT.jsonl"""
import sys, os, json, re, subprocess, tempfile, shutil
C, JOBS, OUT = sys.argv[1:4]
os.chdir(C); sys.path.insert(0, 'tools')
import importlib.util as u
sp = u.spec_from_file_location('d24', 'tools/day24.py'); d = u.module_from_spec(sp); a = sys.argv; sys.argv = ['x']; sp.loader.exec_module(d); sys.argv = a
done = set()
if os.path.exists(OUT):
    for l in open(OUT): r = json.loads(l); done.add((r['chart'], r['cut']))
out = open(OUT, 'a')
for job in json.load(open(JOBS)):
    ch, cut = job['chart'], job['cut']
    if (ch, cut) in done: continue
    tok = open(f'/home/khazakhan/DataScinceAnal/spl/kim/{ch}.txt').read().split()[:cut]
    shutil.rmtree('rrr_records', ignore_errors=True); shutil.copytree('rrr_records_pristine', 'rrr_records')
    fd, f = tempfile.mkstemp(suffix='.txt'); os.close(fd); jf = f + '.json'
    open(f, 'w').write('\n'.join('    '.join(tok[i:i + 7]) for i in range(0, len(tok), 7)) + '\nEND\n'); open(jf, 'w').write('{}')
    try:
        subprocess.run([sys.executable, 'DataProcessing.py'], stdin=open(f), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                       env=dict(os.environ, CHAT_PAGE_OFF='1', COLUMNS='230', RRR3_DUMP2=jf), timeout=1800)
        D = json.load(open(jf)); oc = D['oc_final2']
        raw = [int(t) if re.fullmatch(r'\d\d', t) else None for t in tok]
        A = d.topA(raw, D['vote40'], oc['open'], oc['close'], D['rep_rate'], n=40)
        out.write(json.dumps({'chart': ch, 'cut': cut, 'teamA': [int(x) for x in A], 'vote40': [int(x) for x in D['vote40'][:40]],
                              'sup40': [int(x) for x in (D.get('supreme40') or [])[:40]]}) + '\n'); out.flush()
    except Exception as e:
        out.write(json.dumps({'chart': ch, 'cut': cut, 'err': str(e)[:200]}) + '\n'); out.flush()
    finally:
        for x in (f, jf):
            if os.path.exists(x): os.remove(x)
