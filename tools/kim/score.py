import sys, json, glob, collections, numpy as np
sys.path.insert(0, '/home/khazakhan/DataScinceAnal/tools'); import os; os.chdir('/home/khazakhan/DataScinceAnal'); sys.argv = ['x']
import importlib.util as u
sp = u.spec_from_file_location('sm', 'tools/shubho_mail.py'); m = u.module_from_spec(sp); sp.loader.exec_module(m)
import oc44, panna
W = '/tmp/claude-1000/s/261987418315/scratchpad/kimw'
S24 = oc44.load_model(); PF = json.load(open('spl/mg_panna_freq.json'))
N = ['kuber_morning', 'kuber_day', 'kuber_night', 'indra_morning', 'indra_day', 'indra_night', 'maya_morning', 'maya_day', 'maya_night']
R = {}
for f in glob.glob(f'{W}/out*.jsonl'):
    for l in open(f):
        r = json.loads(l); R[(r['chart'], r['cut'])] = r
z = lambda p, c, n: (p - c) / np.sqrt(c * (1 - c) / n)
tot = collections.defaultdict(list); per = {}
for n in N:
    t = open(f'spl/kim/{n}.txt').read().split(); pos = [i for i, x in enumerate(t) if x != '**']
    P = [p for p in json.load(open(f'spl/kim/{n}_panel.json')) if p[2].isdigit()]
    H = 45 if n.startswith('kuber') else 150
    rows = collections.defaultdict(list)
    for k, i in enumerate(pos[-H:]):
        r = int(t[i]); pr = P[len(pos) - H + k]; hist = [int(x) for x in t[:i] if x != '**']
        w = R.get((n, i))
        if w and 'teamA' in w:
            rows['teamA'].append(r in w['teamA']); rows['vote40'].append(r in w['vote40'])
            if w.get('sup40'): rows['sup40'].append(r in w['sup40'])
        else: rows['page_missing'].append(1)
        fr = collections.Counter(hist); f40 = [x for x, _ in sorted(fr.items(), key=lambda a: (-a[1], a[0]))][:40]
        rows['freq40'].append(r in f40)
        g = m.oc_grid(t[:i], i, S24); rows['oc'].append(r // 10 in g['open'] and r % 10 in g['close'])
        rows['ocO'].append(r // 10 in g['open']); rows['ocC'].append(r % 10 in g['close'])
        h150 = hist[-150:]; fo = [d for d, _ in collections.Counter(x // 10 for x in h150).most_common(4)]; fc = [d for d, _ in collections.Counter(x % 10 for x in h150).most_common(4)]
        rows['ocfreq'].append(r // 10 in fo and r % 10 in fc)
        own = {'o': collections.Counter(p[1] for p in P[:len(pos) - H + k] if p[1].isdigit()), 'c': collections.Counter(p[3] for p in P[:len(pos) - H + k] if p[3].isdigit())}
        ownt = lambda side, d: [p for p, _ in sorted(((p, c) for p, c in own[side].items() if sum(map(int, p)) % 10 == d), key=lambda a: (-a[1], a[0]))][:3]
        for tag, fo_, fc_ in (('pan_mg', lambda d: PF['open'][str(d)], lambda d: PF['close'][str(d)]), ('pan_24', panna.top, panna.top),
                              ('pan_own', lambda d: ownt('o', d), lambda d: ownt('c', d))):
            rows[tag + '_O'].append(pr[1] in [p for d in g['open'] for p in fo_(d)]); rows[tag + '_C'].append(pr[3] in [p for d in g['close'] for p in fc_(d)])
    per[n] = rows
    for k, v in rows.items(): tot[k] += v
def line(k, c):
    v = np.array(tot[k], float); return f'{k:10s} {int(v.sum()):4d}/{len(v)} = {v.mean()*100:5.2f}%  z {z(v.mean(), c, len(v)):+.1f}  halves(by chart) '
print('page rounds missing (short Kuber history):', len(tot['page_missing']))
for k, c in (('teamA', .4), ('sup40', .4), ('vote40', .4), ('freq40', .4), ('oc', .16), ('ocfreq', .16), ('ocO', .4), ('ocC', .4),
             ('pan_mg_O', .0545), ('pan_mg_C', .0545), ('pan_24_O', .0545), ('pan_24_C', .0545), ('pan_own_O', .0545), ('pan_own_C', .0545)):
    if tot[k]: print(line(k, c))
print()
print('| chart | Team A 40 | halves | SUPREME-40 | freq 40 | OC 4x4 (24-set) | halves | OC freq grid | panna 24 O/C | panna own O/C |')
for n in N:
    r = per[n]; a = lambda k: np.mean(r[k]) * 100 if r[k] else float('nan'); h = lambda k: f"{np.mean(r[k][:len(r[k])//2])*100:.0f}/{np.mean(r[k][len(r[k])//2:])*100:.0f}" if r[k] else '-'
    print(f"| {n} | {a('teamA'):.1f}% (n {len(r['teamA'])}) | {h('teamA')} | {a('sup40'):.1f}% | {a('freq40'):.1f}% | {a('oc'):.1f}% | {h('oc')} | {a('ocfreq'):.1f}% | {a('pan_24_O'):.1f}/{a('pan_24_C'):.1f} | {a('pan_own_O'):.1f}/{a('pan_own_C'):.1f} |")
json.dump({n: {k: [bool(x) for x in v] for k, v in r.items()} for n, r in per.items()}, open(f'{W}/score_res.json', 'w'))
