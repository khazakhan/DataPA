"""🎯 OC 4x4 (user 2026-12-19): OPEN 4 x CLOSE 4 = 16 numbers per set, from the final formula of tools/oc44_routes.py:
R5 = rank average of a logistic formula (36 history features, standardised) and gradient boosting (150 trees, 7 leaves),
both scoring each digit 0-9 for OPEN (tens) and CLOSE (units) from the set's own past.
Frozen test (spl/oc44_routes.md, 24 DAY-24 charts): newest 10% never touched 19.22% (chance 16%, fixed-digit bar 16.91%,
shuffled control 16.98%); unseen sets 18.4-18.6%; 23 of 24 sets above 16%.  ~4 sets a day of ~22.  Never a sure hit.
Usage: python3 tools/oc44.py train         -> tools/oc44_model.pkl (all history)
       python3 tools/oc44.py show [SET]    -> next OPEN 4 / CLOSE 4 per set
       python3 tools/oc44.py fill DAY      -> saves 'oc44' into day24/lists/DAY.json (sets whose history matches)"""
import os, sys, re, json, pickle, collections
import numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
import oc44_study as o
MODEL = 'tools/oc44_model.pkl'
CFG = dict(it=150, lr=0.05, leaves=7, msl=800)


def long_X(Xs, side):
    Xl = Xs.reshape(-1, Xs.shape[-1]); dg = np.tile(np.arange(10), len(Xs)); sd = np.repeat(side, 10)
    oh = np.zeros((len(Xl), 20)); oh[np.arange(len(Xl)), sd * 10 + dg] = 1
    return np.hstack([Xl, oh])


def train():
    from sklearn.linear_model import LogisticRegression
    X, Y, M = o.load_feats(); o.SIDE = M[:, 1]; rows = np.arange(len(Y))
    mu, sd = X.reshape(-1, X.shape[2]).mean(0), X.reshape(-1, X.shape[2]).std(0) + 1e-9
    lr = LogisticRegression(C=0.05, max_iter=500).fit(long_X((X - mu) / sd, M[:, 1]), (np.tile(np.arange(10), len(Y)) == np.repeat(Y, 10)).astype(int))
    gb = o.fit_hgb(X, Y, rows, **CFG)
    import sklearn
    pickle.dump({'mu': mu, 'sd': sd, 'lr': lr, 'gb': gb, 'feats': o.FEATS, 'n_rounds': len(Y) // 2, 'sklearn': sklearn.__version__}, open(MODEL, 'wb'))
    print('saved', MODEL, 'trained on', len(Y), 'side-rows')


def next_cell(s):
    R = [l.split() for l in open(f'day24/charts/set{s}.txt') if l.strip()]
    w = collections.Counter(len(r) for r in R[-40:]).most_common(1)[0][0]
    return (len(R) - 1, len(R[-1])) if len(R[-1]) < w else (len(R), 0)


def load_model():
    """robust load (2026-12-20): the pickle is tied to the sklearn version - warn loudly when it differs."""
    import sklearn, warnings
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always'); mdl = pickle.load(open(MODEL, 'rb'))
    v = mdl.get('sklearn', '1.7.2')
    bad = [x for x in w if 'InconsistentVersion' in type(x.message).__name__]
    if v != sklearn.__version__ or bad: print(f'⚠️ OC 4x4 model was saved with sklearn {v}, this machine has {sklearn.__version__} - retrain: python3 tools/oc44.py train')
    if mdl.get('feats') != o.FEATS: raise RuntimeError('OC 4x4 model features differ from tools/oc44_study.py FEATS - retrain')
    return mdl


SAME_DAY_PREV = {'02': '14'}   # 2026-12-20: yesterday's Sridevi Night digits avoided by today's Sridevi (raw z -4.8; 4x4 tune 17.5->19.8, final 19.2->20.2)


def predict(s, mdl=None):
    mdl = mdl or load_model()
    seq = o.load_set(s); ri, ci = next_cell(s); seq = seq + [(0, ri, ci)]     # dummy next result: its features use only the past
    X, _, _ = o.build_set(s, seq=seq, last_only=True)                         # rows: [open, close] for the next position
    side = np.array([0, 1])
    p_lr = mdl['lr'].decision_function(long_X((X - mdl['mu']) / mdl['sd'], side)).reshape(2, 10)
    Xl = X.reshape(-1, X.shape[2]); p_gb = mdl['gb'].predict_proba(np.hstack([Xl, np.repeat(side, 10)[:, None], np.tile(np.arange(10), 2)[:, None]]))[:, 1].reshape(2, 10)
    rk = lambda S: np.argsort(np.argsort(S, 1), 1)
    sc = rk(p_lr) + rk(p_gb) + 1e-3 * p_gb
    order = [list(map(int, np.argsort(-sc[k], kind='stable'))) for k in (0, 1)]
    pn = p_gb / p_gb.sum(1, keepdims=True)          # user 2026-12-20: model's own sureness -> '⭐ surest 5' (tested: top 20% 21.9% v bottom 17.2%)
    conf = float(sum(pn[0][x] for x in order[0][:4]) * sum(pn[1][x] for x in order[1][:4]))
    return {'conf': round(conf, 5), 'open': order[0][:4], 'close': order[1][:4], 'open_all': order[0], 'close_all': order[1],
            'grid': sorted(t * 10 + u for t in order[0][:4] for u in order[1][:4])}


def fill(day):
    import importlib.util as _u
    sp = _u.spec_from_file_location('day24', 'tools/day24.py'); d = _u.module_from_spec(sp); a = sys.argv; sys.argv = ['x']; sp.loader.exec_module(d); sys.argv = a
    import datetime
    f = f'day24/lists/{day}.json'; L = json.load(open(f)); mdl = load_model(); done = 0
    pf = f'day24/lists/{(datetime.date.fromisoformat(day) - datetime.timedelta(days=1)).isoformat()}.json'
    Lp = json.load(open(pf)) if os.path.exists(pf) else {}
    for s in d.SETS:
        r = L.get(s) or {}
        if r.get('n_results') != len(d.results(s)): continue
        g = predict(s, mdl)
        src = SAME_DAY_PREV.get(s); w = (Lp.get(src) or {}).get('result') if src else None
        if w not in (None, '**'):
            ed = set(divmod(int(w), 10)); g['raw'] = {'open': g['open'], 'close': g['close']}
            g['open'] = [x for x in g['open_all'] if x not in ed][:4]; g['close'] = [x for x in g['close_all'] if x not in ed][:4]
            g['grid'] = sorted(t * 10 + u for t in g['open'] for u in g['close']); g['adj'] = f'{src}:{int(w):02d}'
        r['oc44'] = g; done += 1
    json.dump(L, open(f, 'w'), indent=0); print(f'OC 4x4 made for {done} of 24 sets ({day})')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'train': train()
    elif a[0] == 'show':
        mdl = load_model()
        for k in ([a[1]] if len(a) > 1 else [f'{i:02d}' for i in range(1, 25)]):
            p = predict(k, mdl); print(f'Set {k}: OPEN 4 {" ".join(map(str, p["open"]))} | CLOSE 4 {" ".join(map(str, p["close"]))}')
    elif a[0] == 'fill': fill(a[1])
