"""🎴 KK-PANNA live tally (user 2026-12-20 'go ahead ... best of best').  Weekly: re-download the 24 panel pages once
(one visit per page), parse + line-up check, then score every KK-PANNA day since 2026-12-20 (the first live day).
Fair: digits = that night's KK-OC4x4RGUN grid (Sets 13/24: the UPDATED mid-day grid when it was sent), pannas = the frozen
panna table (tools/panna_freq.json, frozen 2026-12-20).  A day counts only when the panel jodi equals our verified result.
Usage: python3 tools/panna_tally.py run      -> fetch + parse + score (weekly timer day24-panna.timer)
       python3 tools/panna_tally.py score    -> score from the saved panel files only (no site visit)"""
import os, sys, json, glob, datetime
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
OUT = 'day24/panna_tally.json'
START = '2026-12-20'


def score():
    import panna
    import importlib.util as u
    sp = u.spec_from_file_location('day24', 'tools/day24.py'); d = u.module_from_spec(sp); a = sys.argv; sys.argv = ['x']; sp.loader.exec_module(d); sys.argv = a
    MID = json.load(open('day24/maharani_mid.json')) if os.path.exists('day24/maharani_mid.json') else {}
    P = {}
    for s in d.SETS:
        try: R = json.load(open(f'spl/panel/set{s}.json'))['records']
        except Exception: continue
        P[s] = {(datetime.date.fromisoformat(ws) + datetime.timedelta(days=dd)).isoformat(): (op, j, cp) for ws, dd, op, j, cp in R if j}
    days, skip = {}, []
    for f in sorted(glob.glob('day24/lists/20??-??-??.json')):
        day = os.path.basename(f)[:10]
        if day < START: continue
        L = json.load(open(f))
        for s in d.SETS:
            r = L.get(s) or {}; v = r.get('result'); g = r.get('oc44')
            if v in (None, '**') or not g: continue
            rec = P.get(s, {}).get(day)
            if not rec or not rec[0] or not rec[2]: skip.append(f'{day} {s} not on panel page yet'); continue
            op, j, cp = rec
            if j != f'{int(v):02d}': skip.append(f'{day} {s} panel {j} v result {v}'); continue
            u_ = (MID.get(day) or {}).get(f'oc44_{s}')
            od, cd = (u_['open'], u_['close']) if u_ else (g['open'], g['close'])
            o12 = {p for x in od for p in panna.top(x)}; c12 = {p for x in cd for p in panna.top(x)}
            days.setdefault(day, {})[s] = {'open': op, 'close': cp, 'jodi': j, 'odig': int(j[0]) in od, 'cdig': int(j[1]) in cd,
                                           'opan': op in o12, 'cpan': cp in c12, 'updated': bool(u_)}
    n = sum(len(x) for x in days.values()); oh = sum(r['opan'] for x in days.values() for r in x.values()); ch = sum(r['cpan'] for x in days.values() for r in x.values())
    T = {'scored': datetime.datetime.now().isoformat(timespec='minutes'), 'from': START, 'n': n, 'open_hits': oh, 'close_hits': ch,
         'both': sum(r['opan'] and r['cpan'] for x in days.values() for r in x.values()), 'days': days, 'skipped': skip}
    json.dump(T, open(OUT, 'w'), indent=1)
    print(f'KK-PANNA live tally from {START}: {n} set-days | OPEN panna {oh} ({100*oh/max(1,n):.1f}%) | CLOSE panna {ch} ({100*ch/max(1,n):.1f}%) '
          f'| expected ~8.8% a side, chance 5.45% | skipped {len(skip)}')
    for k in skip[-10:]: print('  skipped', k)
    return T


if __name__ == '__main__':
    if sys.argv[1] == 'run':
        import subprocess
        today = datetime.date.today().isoformat()
        if not any(START <= os.path.basename(f)[:10] < today for f in glob.glob('day24/lists/20??-??-??.json')):
            print(datetime.datetime.now().isoformat(timespec='minutes'), 'no KK-PANNA day to score yet - no site visit'); sys.exit()
        subprocess.run([sys.executable, 'tools/panel_fetch.py', 'fetch', '--force'], check=True)
        subprocess.run([sys.executable, 'tools/panel_fetch.py', 'parse'], check=True)
        score()
    elif sys.argv[1] == 'score': score()
