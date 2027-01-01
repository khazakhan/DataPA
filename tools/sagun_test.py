"""SAGUN (user 2027-01-01): OPEN 4 x CLOSE 4 for 20 dpboss charts - heavy fair test before any email.
Every chart: newest 150 results = TEST (judged once), the 150 before = VAL (chooses the method), the rest = TRAIN.
Methods: M24 (live 24-set model), MG (Mangal model), SG (same formula trained on the SAGUN TRAIN parts + other dpboss charts that are
not copies of a SAGUN chart), blends.  Also: 🎯 SHOOTER = top OPEN x top CLOSE (1 number, chance 1%), per-chart STRONG check, bulk windows.
Usage: python3 tools/sagun_test.py -> spl/sagun_test.md"""
import os, sys, glob, pickle, math, time
import numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
import oc44, oc44_study as o, spl_model
CACHE = os.path.expanduser('~/.cache/datascinceanal/edroc'); TEST, VAL = 150, 150
SG = ('sita-night star-tara-night padmavathi-night andhra-night bombay-night old-mumbai ratan-khatri star-tara-morning karnataka-day andhra-morning '
      'padmavathi kamal-morning tara-mumbai-day tara-mumbai-night sita-day bombay-day star-tara-day andhra-day kamal-day mahadevi').split()
src = open('tools/oc24_strong_test.py').read(); exec(src[src.index('def scores'):src.index('X, Y, M = o.load_feats()')])


def feats(key):
    f = f'{CACHE}/{key}.npz'
    if os.path.exists(f): z = np.load(f); return z['X'], z['Y'], z['M']
    V = spl_model.load(f'spl/charts/dp_{key}.txt'); seq = [(v, i // 7, i % 7) for i, v in enumerate(V)]
    X, Y, M = o.build_set('97', seq=seq); np.savez_compressed(f, X=X.astype(np.float32), Y=Y, M=M); return X, Y, M


D = {}
for k in SG:
    t0 = time.time(); X, Y, M = feats(k); pos = M[:, 3] - M[:, 2]
    D[k] = (X, Y, M, np.where(pos <= TEST, 2, np.where(pos <= TEST + VAL, 1, 0))); print(f'{k:20s} {M[0,3]} results {time.time()-t0:.0f}s', flush=True)
# copies: SAGUN charts that share 25 results in a row with another chart
sig = {}
for k in SG:
    V = spl_model.load(f'spl/charts/dp_{k}.txt')
    for i in range(0, len(V) - 25, 5): sig.setdefault(tuple(V[i:i + 25]), k)
copies = {}
for k in SG:
    V = spl_model.load(f'spl/charts/dp_{k}.txt'); hit = {sig[tuple(V[i:i + 25])] for i in range(len(V) - 25) if tuple(V[i:i + 25]) in sig} - {k}
    if hit: copies[k] = sorted(hit)
print('copies inside SAGUN:', copies, flush=True)
oth = []
for f in sorted(glob.glob(f'{CACHE}/*.npz')):
    k = os.path.basename(f)[:-4]
    if k in SG or k.startswith('mg_') or not os.path.exists(f'spl/charts/dp_{k}.txt'): continue
    V = spl_model.load(f'spl/charts/dp_{k}.txt')
    if not any(tuple(V[i:i + 25]) in sig for i in range(len(V) - 25)): oth.append(k)
print('other dpboss charts used for SG training:', len(oth), flush=True)
trX = [D[k][0][D[k][3] == 0] for k in SG]; trY = [D[k][1][D[k][3] == 0] for k in SG]; trS = [D[k][2][D[k][3] == 0][:, 1] for k in SG]
for k in oth:
    z = np.load(f'{CACHE}/{k}.npz'); trX.append(z['X']); trY.append(z['Y']); trS.append(z['M'][:, 1])
MD = {'M24': oc44.load_model(), 'MG': pickle.load(open('tools/oc44mg_model.pkl', 'rb'))}
t0 = time.time(); MD['SG'] = train(np.concatenate(trX), np.concatenate(trY), np.concatenate(trS)); print('SG trained', f'{time.time()-t0:.0f}s', flush=True)
R, SH = {}, {}
for k in SG:
    X, Y, M, P = D[k]; S = M[:, 1]; sc = {nm: scores(m, X, S) for nm, m in MD.items()}
    sc['M24+SG'] = sc['M24'] + sc['SG']; sc['MG+SG'] = sc['MG'] + sc['SG']; sc['ALL3'] = sc['M24'] + sc['MG'] + sc['SG']
    key = {}
    for i, (_, sd, t, n) in enumerate(M): key.setdefault(t, [None, None])[sd] = i
    for nm, s_ in sc.items():
        top = np.argsort(-s_, 1, kind='stable')[:, :4]; inn = (top == Y[:, None]).any(1); t1 = top[:, 0] == Y
        for t, (a, b) in key.items():
            if a is None or b is None or P[a] == 0: continue
            r = R.setdefault(nm, {}).setdefault(P[a], {}).setdefault(k, [0, 0, 0, 0])
            r[0] += inn[a]; r[1] += inn[b]; r[2] += inn[a] & inn[b]; r[3] += 1
            h = SH.setdefault(nm, {}).setdefault(P[a], [0, 0]); h[0] += t1[a] & t1[b]; h[1] += 1
z = lambda h, n, p: (h / n - p) * math.sqrt(n) / math.sqrt(p * (1 - p))
tot = lambda nm, p: np.sum(list(R[nm][p].values()), 0)
out = ['| Method | VAL OPEN 4 | VAL CLOSE 4 | VAL 4x4 | TEST OPEN 4 | TEST CLOSE 4 | TEST 4x4 | TEST z | 🎯 SHOOTER TEST (1 no.) |', '|---|---|---|---|---|---|---|---|---|']
for nm in R:
    a = {p: tot(nm, p) for p in (1, 2)}
    out.append(f'| {nm} | ' + ' | '.join(f'{100*a[p][i]/a[p][3]:.2f}%' for p in (1, 2) for i in (0, 1, 2)) + f' | {z(a[2][2], a[2][3], .16):+.2f} | {SH[nm][2][0]}/{SH[nm][2][1]} = {100*SH[nm][2][0]/SH[nm][2][1]:.2f}% |')
out.append(f'\nTEST n = {tot("SG", 2)[3]} rounds; chance 40% a side, 16% 4x4, 1% shooter. Copies inside SAGUN: {copies or "none"}. Other dpboss charts in SG training: {len(oth)}')
best = max(R, key=lambda nm: tot(nm, 1)[2] / tot(nm, 1)[3]); out.append(f'\n**Best on VAL: {best}** (chosen before looking at TEST).')
out += ['', f'## Per chart ({best})', '', '| Chart | VAL 4x4 | TEST 4x4 | both 300 | z |', '|---|---|---|---|---|']
rows = []
for k in SG:
    v = R[best][1].get(k, [0, 0, 0, 0]); t = R[best][2].get(k, [0, 0, 0, 0]); h, n = v[2] + t[2], v[3] + t[3]; pc = lambda a, b: a / b if b else float('nan')
    if v[3]: rows.append((k, pc(v[2], v[3]), pc(t[2], t[3]), pc(h, n)))
    out.append(f'| {k} | {v[2]}/{v[3]} {100*pc(v[2],v[3]):.1f}% | {t[2]}/{t[3]} {100*pc(t[2],t[3]):.1f}% | {100*pc(h,n):.1f}% | {z(h, n, .16) if n else 0:+.2f} |')
vr = np.array([r[1] for r in rows]); tr_ = np.array([r[2] for r in rows]); tv = np.argsort(-vr)[:6]
out.append(f'\nVAL-to-TEST link: correlation {np.corrcoef(vr, tr_)[0,1]:+.2f}; 6 best on VAL score {100*tr_[tv].mean():.1f}% on TEST v {100*tr_.mean():.1f}% all.')
open('spl/sagun_test.md', 'w').write('# SAGUN OC 4x4 heavy test (2027-01-01)\n\n' + '\n'.join(out) + '\n'); print('\n'.join(out))
pickle.dump({'R': R, 'SH': SH, 'oth': oth, 'best': best}, open(f'{CACHE}/sagun_result.pkl', 'wb'))
