"""SPL daily runner (user 2026-12-04: 'Single Prediction Logic, all sets of dpbossss + lottoluck, pass count per day').
run       : read every chart once (gently), score open SPL picks whose next result appeared, make a new pick for every chart.
show DAY  : print DAY's SPL table.   Data: spl/picks.json (open picks), spl/days/DAY.json (scored), spl/tracker.md.
A dpbossss result counts for the calendar day of (time found - 7 h) (runs are at day end and 06:05); lottoluck uses its own dates.
SPL = HGB scorer (spl/spl_final.pkl), unseen-test top-1 1.279% v 1% chance on 72,663 dpbossss rounds (lottoluck at chance)."""
import sys, os, json, re, datetime, pickle, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import importlib.util as _u
def _mod(n, p):
    sp = _u.spec_from_file_location(n, p); m = _u.module_from_spec(sp); a = sys.argv; sys.argv = ['x']; sp.loader.exec_module(m); sys.argv = a; return m
F = _mod('spl_fetch_mod', 'tools/spl_fetch.py') if False else None
def fetch_mod():
    src = open('tools/spl_fetch.py').read().split('which = ')[0]; g = {'__file__': os.path.abspath('tools/spl_fetch.py')}; exec(src, g); g['PAUSE'] = 1.2; return g
MOD = _mod('spl_model_mod', 'tools/spl_model.py')
PK, DD = 'spl/picks.json', 'spl/days'; os.makedirs(DD, exist_ok=True)
nice_name = lambda key: key.split('_', 1)[1].replace('-', ' ').title() + (' (dpboss)' if key.startswith('dp_') else ' (lottoluck)')
def pick_for(digits):
    M = pickle.load(open('spl/spl_final.pkl', 'rb')) if not hasattr(pick_for, 'M') else pick_for.M; pick_for.M = M
    *_, (t, X) = MOD.feats(digits, start=len(digits)); return int(np.argmax(M.predict_proba(X)[:, 1]))
def dayfile(day):
    f = f'{DD}/{day}.json'; return json.load(open(f)) if os.path.exists(f) else {}
def run():
    g = fetch_mod(); P = json.load(open(PK)) if os.path.exists(PK) else {}; now = datetime.datetime.now(); dpday = (now - datetime.timedelta(hours=7)).date().isoformat()
    changed = {}; bad = []
    for kind in ('dp', 'll'):
        for slug in open(f'spl/{kind}_slugs.txt').read().split():
            key = f'{kind}_{slug}'
            try: tok = g[kind](slug)
            except Exception as e: bad.append(f'{key}: not read ({str(e)[:60]})'); continue
            if kind == 'dp':
                if len(tok) < 100: continue
                open(f'spl/charts/{key}.txt', 'w').write('\n'.join(tok) + '\n')
                o = P.get(key)
                if o:                                                          # score the open pick: the token right after its history
                    tail = o['tail']; k = len(tail); pos = [i + k for i in range(len(tok) - k + 1) if tok[i:i + k] == tail]
                    if len(pos) != 1: bad.append(f'{key}: history not lined up - pick dropped'); P.pop(key)
                    elif pos[0] < len(tok):
                        r = tok[pos[0]]
                        if r == '**': o['tail'] = (tail + ['**'])[-12:]      # closed day: same pick waits for the next result
                        else:
                            D = changed.setdefault(dpday, dayfile(dpday)); D[key] = dict(name=nice_name(key), pick=o['pick'], result=r, ok=int(r) == o['pick'], made=o['made']); P.pop(key)
                if key not in P:
                    dig = [int(x) for x in tok if x.isdigit()]
                    if len(dig) >= 100: P[key] = dict(pick=pick_for(dig), tail=tok[-12:], made=now.strftime('%Y-%m-%d %H:%M'), after=f'{dig[-1]:02d}')
            else:
                if len(tok) < 3: continue
                open(f'spl/charts/{key}.txt', 'w').write('\n'.join(tok) + '\n')
                o = P.get(key); last = tok[-1].split()[0]
                if o:
                    later = [x.split() for x in tok if x.split()[0] > o['last_date']]
                    if later:
                        dday, r = later[0]
                        if r != '**':
                            D = changed.setdefault(dday, dayfile(dday)); D[key] = dict(name=nice_name(key), pick=o['pick'], result=r, ok=int(r) == o['pick'], made=o['made'])
                        P.pop(key)
                if key not in P:
                    dig = [int(x.split()[1]) for x in tok if x.split()[1].isdigit()]
                    P[key] = dict(pick=pick_for(dig), last_date=last, made=now.strftime('%Y-%m-%d %H:%M'), after=f'{dig[-1]:02d}')
    for day, D in changed.items(): json.dump(D, open(f'{DD}/{day}.json', 'w'), indent=0)
    json.dump(P, open(PK, 'w'), indent=0); tracker()
    print(f'SPL run {now:%Y-%m-%d %H:%M}: scored days {sorted(changed)}; open picks {len(P)}; problems {len(bad)}')
    for b in bad[:20]: print('  ', b)
def summary(day):
    D = dayfile(day); n = len(D); p = sum(v['ok'] for v in D.values())
    dpn = sum(k.startswith('dp_') for k in D); dpp = sum(v['ok'] for k, v in D.items() if k.startswith('dp_'))
    return D, n, p, dpn, dpp
def tracker():
    L = ['# SPL tracker (one number per chart; chance 1% = about 1 pass per 100 charts)', '', '| Day | Charts with a result | SPL passes | dpboss passes | lottoluck passes | chance expects |', '|---|---|---|---|---|---|']
    for f in sorted(os.listdir(DD)):
        day = f[:-5]; D, n, p, dpn, dpp = summary(day); L.append(f'| {day} | {n} | **{p}** | {dpp} of {dpn} | {p - dpp} of {n - dpn} | {n / 100:.1f} |')
    open('spl/tracker.md', 'w').write('\n'.join(L) + '\n')
def html_section(day):
    """SPL block for the DAY-24 final email: DAY's scored charts (passes first) + the open picks."""
    D, n, p, dpn, dpp = summary(day); P = json.load(open(PK)) if os.path.exists(PK) else {}
    td = 'style="border:1px solid #bbb;padding:3px 6px"'
    rows = ''.join(f'<tr style="background:{"#e3f6e3" if v["ok"] else "#fff"}"><td {td}>{v["name"]}</td><td {td}><b>{v["pick"]:02d}</b></td><td {td}>{v["result"]}</td><td {td}><b>{"PASS" if v["ok"] else "miss"}</b></td></tr>'
                   for k, v in sorted(D.items(), key=lambda x: (not x[1]['ok'], x[1]['name'])))
    nxt = ''.join(f'<tr><td {td}>{nice_name(k)}</td><td {td}>{v["after"]}</td><td {td}><b>{v["pick"]:02d}</b></td></tr>' for k, v in sorted(P.items(), key=lambda x: nice_name(x[0])))
    head = (f'<h2 style="margin-top:28px">SPL – Single Prediction Logic – {day}</h2><table style="margin:8px 0"><tr><td style="padding:10px 16px;background:#fff3d6;border-radius:6px">'
            f'<b style="font-size:22px">{p} of {n}</b><br>charts passed (ONE number each)</td><td style="width:10px"></td><td style="padding:10px 16px;background:#f4f4f4;border-radius:6px">'
            f'dpboss {dpp} of {dpn} · lottoluck {p - dpp} of {n - dpn}<br>chance expects about {n / 100:.1f} · SPL tested 1.28% (dpboss)</td></tr></table>')
    tbl = f'<table style="border-collapse:collapse;font-size:12px"><tr style="background:#dfe8f5"><td {td}><b>Chart</b></td><td {td}><b>SPL</b></td><td {td}><b>Result</b></td><td {td}><b></b></td></tr>{rows}</table>' if D else '<p><i>No SPL results scored yet for this day.</i></p>'
    nt = f'<h3>SPL – next pick for every chart ({len(P)})</h3><table style="border-collapse:collapse;font-size:12px"><tr style="background:#dfe8f5"><td {td}><b>Chart</b></td><td {td}><b>After</b></td><td {td}><b>SPL</b></td></tr>{nxt}</table>'
    text = f'\n\nSPL {day}: {p} of {n} charts passed (dpboss {dpp}/{dpn}, lottoluck {p - dpp}/{n - dpn}; chance about {n / 100:.1f})\n' + '\n'.join(
        f'{v["name"]}: SPL {v["pick"]:02d} result {v["result"]} {"PASS" if v["ok"] else "miss"}' for v in D.values())
    return head + tbl + nt, text
if __name__ == '__main__':
    if sys.argv[1] == 'run': run()
    elif sys.argv[1] == 'show':
        D, n, p, dpn, dpp = summary(sys.argv[2]); print(f'SPL {sys.argv[2]}: {p} of {n} passed (dpboss {dpp}/{dpn})')
        for k, v in sorted(D.items(), key=lambda x: not x[1]['ok']): print(f"  {v['name']:40} SPL {v['pick']:02d}  result {v['result']}  {'PASS' if v['ok'] else 'miss'}")
