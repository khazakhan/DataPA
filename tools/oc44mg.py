"""🎯 SHUBHODAYAM OC 4x4 – a Mangal-trained model (user 2026-12-23: "strong OPEN and CLOSE 4x4").
Same 36 history features and the same rank-average of logistic + boosting as KK-OC4x4RGUN (tools/oc44.py), but TRAINED ON
THE 15 MANGAL CHARTS (spl/charts/mg_<slug>.txt) instead of our 24 sets.
Fair test (spl/shubho_test.md, newest 150 results of every chart held out, 2,250): 25.20% (z +11.9) v current 24-set model 19.38%,
plain digit grids 16.6-17.1%, chance 16%; picked on a separate validation window (300-151 back: 25.6% v 21.4%);
leave-one-chart-out (each chart judged by a model that never saw it) 24.13%; both halves 26.0 / 24.4%.  Never a sure hit.
Usage: python3 tools/oc44mg.py train    -> tools/oc44mg_model.pkl (all history of the 15 charts)
       python3 tools/oc44mg.py check    -> loads the model and prints the next OPEN 4 / CLOSE 4 per chart"""
import os, sys, pickle, warnings
import numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
import oc44, oc44_study as o
MODEL = 'tools/oc44mg_model.pkl'
CHARTS = ['mangal-morning', 'mangal-day', 'mangal-night', 'milan-morning', 'madhyana', 'subhodaya', 'pushpa', 'pushpa-day', 'pushpa-night',
          'mangal-bazar', 'bahubali', 'triveni-morning', 'triveni-day', 'mahalaxmi', 'sitara-bazar']


def chart_seq(slug):
    t = open(f'spl/charts/mg_{slug}.txt').read().split()
    return [(int(v), i // 7, i % 7) for i, v in enumerate(t) if v != '**'], t


def train():
    from sklearn.linear_model import LogisticRegression
    import sklearn
    XS, YS, SD = [], [], []
    for k, c in enumerate(CHARTS):
        X, Y, M = o.build_set(str(k + 1), seq=chart_seq(c)[0]); XS.append(X); YS.append(Y); SD.append(M[:, 1])
    X, Y, side = np.concatenate(XS), np.concatenate(YS), np.concatenate(SD); o.SIDE = side
    mu, sd = X.reshape(-1, X.shape[2]).mean(0), X.reshape(-1, X.shape[2]).std(0) + 1e-9
    lr = LogisticRegression(C=0.05, max_iter=500).fit(oc44.long_X((X - mu) / sd, side), (np.tile(np.arange(10), len(Y)) == np.repeat(Y, 10)).astype(int))
    gb = o.fit_hgb(X, Y, np.arange(len(Y)), **oc44.CFG)
    pickle.dump({'mu': mu, 'sd': sd, 'lr': lr, 'gb': gb, 'feats': o.FEATS, 'n_rounds': len(Y) // 2, 'sklearn': sklearn.__version__, 'charts': CHARTS}, open(MODEL, 'wb'))
    print('saved', MODEL, 'trained on', len(Y) // 2, 'Mangal results')


def load_model():
    """Mangal model; if missing / unreadable / wrong features -> None (the mail then falls back to the 24-set model and says so)."""
    try:
        import sklearn
        with warnings.catch_warnings():
            warnings.simplefilter('ignore'); mdl = pickle.load(open(MODEL, 'rb'))
        if mdl.get('feats') != o.FEATS: return None
        if mdl.get('sklearn') != sklearn.__version__: print(f'⚠️ Mangal OC model saved with sklearn {mdl.get("sklearn")} - retrain: python3 tools/oc44mg.py train')
        return mdl
    except Exception as e:
        print('⚠️ Mangal OC model not loaded:', e); return None


if __name__ == '__main__':
    if sys.argv[1] == 'train': train()
    elif sys.argv[1] == 'check':
        import shubho_mail as sm
        mdl = load_model(); assert mdl, 'no model'; n = 0
        for c in CHARTS:
            seq, t = chart_seq(c); v = [x for x in t]; g = sm.oc_grid(v, len(v), mdl); n += len(g['open']) == 4 == len(g['close'])
            print(f'{c:16s} OPEN {g["open"]}  CLOSE {g["close"]}')
        print('charts OK', n)
