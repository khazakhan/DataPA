"""ROBUST GET16 study (user 2026-12-11): 16 numbers per set from ALL our generated lists, marked by how many lists hold
each number; many ways tested; chosen on older rounds, judged on the LAST YEAR (last 300 results of every set, never
used for choosing) and on both halves of the sets.  Also BULLET (1 number).  Writes spl/get16_study.md.
Lists per round: SUPREME-40 (team blend, out-of-fold), its 4 team models (out-of-fold), VOTE 40, FFF-30, FFF-40, GAPS,
MOST-FREQUENT-40 (all history), RECENT-40 (last 100 results)."""
import pickle, numpy as np, time
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
C = '/home/khazakhan/.cache/datascinceanal'
D = pickle.load(open(f'{C}/f4deep.pkl', 'rb')); S = pickle.load(open(f'{C}/sup40_oof.pkl', 'rb'))
FM = np.load(f'{C}/fullscan.npz')['full_main']                           # (4, n, 100) team models, out-of-fold
n = len(D); res = S['res'].astype(int); K = S['k'].astype(int); t0 = time.time()
rank = lambda P: np.argsort(np.argsort(-P, axis=1, kind='stable'), axis=1)  # 0 = best
SR = rank(S['P']); MR = [rank(FM[i]) for i in range(4)]
num = np.arange(100); o = np.array([d['o'] for d in D]); c = np.array([d['c'] for d in D])
OR = np.argsort(o, axis=1)[:, num // 10]; CR = np.argsort(c, axis=1)[:, num % 10]
VR = np.full((n, 100), 99)
for i, d in enumerate(D): VR[i, d['pool'][:40]] = np.arange(min(40, len(d['pool'])))
FR = np.zeros((n, 100), int); RR = np.zeros((n, 100), int)
for i, h in enumerate(S['H']):
    h = np.asarray(h, int); h = h[h < 100]
    FR[i] = np.argsort(np.argsort(-np.bincount(h, minlength=100), kind='stable'))
    RR[i] = np.argsort(np.argsort(-np.bincount(h[-100:], minlength=100), kind='stable'))
L = {'SUPREME-40': SR < 40, 'TEAM-1': MR[0] < 40, 'TEAM-2': MR[1] < 40, 'TEAM-3': MR[2] < 40, 'TEAM-4': MR[3] < 40,
     'VOTE 40': VR < 40, 'FFF-30': (OR < 6) & (CR < 5), 'FFF-40': (OR < 8) & (CR < 5), 'FREQ-40': FR < 40, 'RECENT-40': RR < 40}
L['GAPS'] = L['FFF-40'] & ~L['SUPREME-40']
V = sum(v.astype(int) for k, v in L.items() if k != 'GAPS')               # list votes 0..10
print('features ready', round(time.time() - t0), 's', flush=True)
# windows: last 300 results of each set = LAST YEAR (judge); older = learn
pos = np.zeros(n, int)
for k in range(1, 25):
    ix = np.where(K == k)[0]; pos[ix] = np.arange(len(ix))[::-1]          # 0 = newest
LY = pos < 300; LE = ~LY; A = K <= 12; B = ~A
def hit(score, top):
    t = np.argsort(-score, axis=1, kind='stable')[:, :top]; return (t == res[:, None]).any(1)
R = {}
def add(nm, sc):
    R[nm] = (hit(sc, 16), hit(sc, 1))
add('SUPREME top 16 (plain)', -SR.astype(float))
add('list votes, then SUPREME rank', V * 1000. - SR)
for w in (1, 2, 4, 8, 16):
    add(f'SUPREME rank + {w} per list vote', -SR + w * V.astype(float))
add('team average rank', -(SR + sum(MR)).astype(float))
add('VOTE 40 order', -VR.astype(float)); add('FREQ order', -FR.astype(float)); add('RECENT order', -RR.astype(float))
add('OPEN/CLOSE grid', -(OR + CR).astype(float))
# learned combiner: trained per 4 chart folds, ONLY on learn-window rounds of the other sets
F = np.stack([SR, *MR, VR, OR, CR, FR, RR, V], axis=2).reshape(-1, 11).astype(np.float32)
Y = (num[None, :] == res[:, None]).reshape(-1); KK = np.repeat(K, 100); LEw = np.repeat(LE, 100)
P = np.zeros(n * 100, np.float32); rng = np.random.default_rng(0)
for q in range(4):
    te = np.isin(KK, range(6 * q + 1, 6 * q + 7)); tr = ~te & LEw
    ti = np.where(tr)[0]; keep = ti[Y[ti] | (rng.random(len(ti)) < 0.25)]   # all positives + 25% negatives
    m = HGB(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=500, l2_regularization=1.0, random_state=0).fit(F[keep], Y[keep])
    P[te] = m.predict_proba(F[te])[:, 1]; print('combiner fold', q, round(time.time() - t0), 's', flush=True)
add('learned combiner of all lists', P.reshape(n, 100))
pickle.dump({'combiner_P': P.reshape(n, 100)}, open(f'{C}/get16_combiner.pkl', 'wb'))
out = ['# ROBUST GET16 study (2026-12-11)', '', f'{n} rounds, 24 sets. LAST YEAR = last 300 results of every set ({LY.sum()} rounds), never used to choose. Chance: 16 numbers = 16%, 1 number = 1%.', '',
       '| Way | learn (older) 16 | **LAST YEAR 16** | last year Sets 01-12 | last year Sets 13-24 | BULLET learn | **BULLET last year** |', '|---|---|---|---|---|---|---|']
for nm, (h16, h1) in R.items():
    out.append(f'| {nm} | {100*h16[LE].mean():.2f}% | **{100*h16[LY].mean():.2f}%** | {100*h16[LY & A].mean():.2f}% | {100*h16[LY & B].mean():.2f}% | {100*h1[LE].mean():.2f}% | **{100*h1[LY].mean():.2f}%** |')
b16 = max(R, key=lambda x: R[x][0][LE].mean()); b1 = max(R, key=lambda x: R[x][1][LE].mean())
out += ['', f'Chosen on OLDER rounds only -> GET16: **{b16}** -> last year {100*R[b16][0][LY].mean():.2f}% (plain SUPREME 16: {100*R["SUPREME top 16 (plain)"][0][LY].mean():.2f}%)',
        f'BULLET chosen on older rounds: **{b1}** -> last year {100*R[b1][1][LY].mean():.2f}% (plain SUPREME #1: {100*R["SUPREME top 16 (plain)"][1][LY].mean():.2f}%)',
        f'GET16 sets per day last year: {24*R[b16][0][LY].mean():.2f} (chance 3.84)']
# list-vote table: how often a number with v votes is the result (last year)
out += ['', '| list votes (of 10) | numbers per round | result rate per number (last year) |', '|---|---|---|']
for v in range(11):
    msk = (V == v) & LY[:, None]
    if msk.sum(): out.append(f'| {v} | {msk.sum() / LY.sum():.1f} | {100 * ((num[None, :] == res[:, None]) & msk).sum() / msk.sum():.2f}% |')
open('/home/khazakhan/DataScinceAnal/spl/get16_study.md', 'w').write('\n'.join(out)); print('\n'.join(out))
