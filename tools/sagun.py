"""🌟 SAGUN model (user 2027-01-01): the OC 4x4 formula (36 features, logistic + boosting) trained on the 20 SAGUN dpboss charts (full history)
+ the 61 other dpboss charts that are not copies of them (list in ~/.cache/datascinceanal/edroc/sagun_result.pkl).  Tests: spl/sagun_test.md.
Usage: python3 tools/sagun.py train   -> tools/sagun_model.pkl + spl/sagun_test.json (per-chart tested rates)"""
import os, sys, pickle, json
import numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
CACHE = os.path.expanduser('~/.cache/datascinceanal/edroc'); MODEL = 'tools/sagun_model.pkl'
SG = ('sita-night star-tara-night padmavathi-night andhra-night bombay-night old-mumbai ratan-khatri star-tara-morning karnataka-day andhra-morning '
      'padmavathi kamal-morning tara-mumbai-day tara-mumbai-night sita-day bombay-day star-tara-day andhra-day kamal-day mahadevi').split()
STRONG = ('kamal-day', 'mahadevi', 'kamal-morning', 'bombay-day')


def load_model():
    return pickle.load(open(MODEL, 'rb')) if os.path.exists(MODEL) else None


if __name__ == '__main__' and sys.argv[1:] == ['train']:
    import oc44, oc44_study as o, spl_model, sklearn
    _s = open('tools/oc24_strong_test.py').read(); exec(_s[_s.index('def scores'):_s.index('X, Y, M = o.load_feats()')])
    oth = pickle.load(open(f'{CACHE}/sagun_result.pkl', 'rb'))['oth']; XS, YS, SS = [], [], []
    for k in SG:
        V = spl_model.load(f'spl/charts/dp_{k}.txt'); f = f'{CACHE}/{k}.npz'; z = np.load(f) if os.path.exists(f) else None
        if z is not None and int(z['M'][0, 3]) == len(V): X, Y, M = z['X'], z['Y'], z['M']          # features of this exact chart length
        else: X, Y, M = o.build_set('97', seq=[(v, i // 7, i % 7) for i, v in enumerate(V)])
        XS.append(X.astype(np.float32)); YS.append(Y); SS.append(M[:, 1]); print(k, len(Y) // 2, flush=True)
    for k in oth:
        z = np.load(f'{CACHE}/{k}.npz'); XS.append(z['X']); YS.append(z['Y']); SS.append(z['M'][:, 1])
    m = train(np.concatenate(XS), np.concatenate(YS), np.concatenate(SS)); m.update(feats=o.FEATS, sklearn=sklearn.__version__, charts=SG + oth)
    pickle.dump(m, open(MODEL, 'wb')); print('saved', MODEL)
    B = pickle.load(open(f'{CACHE}/sagun_bulk.pkl', 'rb')); R = pickle.load(open(f'{CACHE}/sagun_result.pkl', 'rb'))['R']['SG']
    out = {}
    for k in SG:
        t = R[2].get(k, [0, 0, 0, 0]); d = {'test': [int(x) for x in t]}
        if k in B['SG']:
            i = B['SG'].index(k); d['bulk900'] = round(100 * B['H']['SG'][i, 1:].sum() / B['N'][i, 1:].sum(), 1)
        out[k] = d
    json.dump({'made': '2027-01-01', 'charts': out, 'strong': STRONG}, open('spl/sagun_test.json', 'w'), indent=1); print('saved spl/sagun_test.json')
