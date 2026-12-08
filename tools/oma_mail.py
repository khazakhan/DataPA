"""ONE MEN ARMY (user 2026-12-08): ONE OPEN digit + ONE CLOSE digit for each of the 10 best charts of all sites, own email.
Picked by tools/oma_oc_study.py (232 charts of dpbossss / tara567 / dpboss220patti / mangalgames / lottoluck, last 150 results
held out, pooled HGB digit model).  All charts: OPEN 11.97%, CLOSE 11.03% (chance 10%).  The 10 charts chosen on one part of the
held-out rounds held OPEN ~13-15%, CLOSE ~11-13%, at least one of the two ~24-25% on the other part (chance 19%) - small edge, never sure.
Usage: python3 tools/oma_mail.py train          (final model on all data -> spl/oma_model.pkl)
       python3 tools/oma_mail.py DAY [--dry]    (read charts, score last picks, make next picks, send the email)"""
import os, sys, json, pickle, datetime, smtplib, numpy as np
from email.message import EmailMessage
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from spl_model import load
from oma_oc_study import side_feats, charts
OMA = [('dp_central-mumbai', 'Central Mumbai', 33, 25), ('dp_milan-bazar-night', 'Milan Bazar Night', 33, 22),
       ('dp_night-janta', 'Night Janta', 30, 23), ('dp_old-main-mumbai', 'Old Main Mumbai', 18, 33),
       ('dp_bombay-day', 'Bombay Day', 22, 26), ('dp_worli-mumbai-day', 'Worli Mumbai Day', 29, 18),
       ('dp_kamal-morning', 'Kamal Morning', 26, 20), ('dp_mangal-day', 'Mangal Day', 24, 22),
       ('dp_kamal-day', 'Kamal Day', 24, 21), ('dp_lucky-day', 'Lucky Day', 23, 22)]   # (chart, name, OPEN /150, CLOSE /150); top 10 of 186 unique charts
STATE, MODEL = 'spl/oma.json', 'spl/oma_model.pkl'

def train():
    from sklearn.ensemble import HistGradientBoostingClassifier
    C = charts(); M = {}
    for side in ('open', 'close'):
        X, y = [], []
        for s in C.values():
            T = [v // 10 for v in s]; U = [v % 10 for v in s]; d, o = (T, U) if side == 'open' else (U, T)
            for t, f in side_feats(d, o):
                if t == len(d): break
                if t % 2: continue
                X.append(f); y.append(np.arange(10) == d[t])
        M[side] = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=400).fit(np.concatenate(X), np.concatenate(y))
        print(side, 'trained on', sum(len(v) for v in y) // 10, 'results')
    pickle.dump(M, open(MODEL, 'wb'))

def nextpick(seq, M):
    T = [v // 10 for v in seq]; U = [v % 10 for v in seq]; out = []
    for side, d, o in (('open', T, U), ('close', U, T)):
        f = None
        for t, f in side_feats(d, o, start=len(d)): pass
        out.append(int(np.argmax(M[side].predict_proba(f)[:, 1])))
    return out

def build(DAY):
    import sptd_fetch_one
    M = pickle.load(open(MODEL, 'rb')); st = json.load(open(STATE)) if os.path.exists(STATE) else {}
    rows = []; ho = hc = he = tot = 0; failed = []
    for c, name, a, b in OMA:
        try: sptd_fetch_one.fetch(c)
        except Exception as e: failed.append(name); print('fetch failed', c, e)
        seq = load(f'spl/charts/{c}.txt'); old = st.get(c); res = ''
        if old and len(seq) > old['n']:
            r = seq[old['n']]; oo = r // 10 == old['open']; cc = r % 10 == old['close']
            ho += oo; hc += cc; he += oo or cc; tot += 1
            res = f"{r:02d} OPEN {'✅' if oo else '❌'} CLOSE {'✅' if cc else '❌'}"
            st.setdefault('log', []).append([DAY, c, r, int(oo), int(cc)])
        if not old or len(seq) > old['n']:
            o, cl = nextpick(seq, M); st[c] = {'n': len(seq), 'open': o, 'close': cl, 'made': DAY, 'after': seq[-1]}
        rows.append((name, a, b, res or 'no new result yet', st[c]))
    if '--dry' not in sys.argv: json.dump(st, open(STATE, 'w'), indent=0)
    L = st.get('log', []); n = len(L)
    live = (f'Live so far: OPEN {sum(x[3] for x in L)} of {n}, CLOSE {sum(x[4] for x in L)} of {n}, '
            f'at least one {sum(x[3] or x[4] for x in L)} of {n}') if n else 'Live tally starts with the next results'
    nx = (datetime.date.fromisoformat(DAY) + datetime.timedelta(days=1)).strftime('%a %d %b %Y')
    subj = f'ONE MEN ARMY – OPEN/CLOSE for {nx}' + (f' | last: OPEN {ho}/{tot} CLOSE {hc}/{tot}' if tot else '')
    honest = ('10 best of 186 different charts (same chart on two sites counted once) from all sites (dpbossss, tara567, dpboss220patti, mangalgames, lottoluck), fair test with the last 150 '
              'results held out. Tested level: OPEN about 13-15%, CLOSE about 11-13%, at least one of the two about 24% '
              '(chance 10% / 10% / 19%). A small real edge – about 2-3 of the 10 charts get a digit on a normal day; not sure hits.')
    td = 'style="border:1px solid #bbb;padding:5px 8px;font-family:Arial,sans-serif;font-size:14px;text-align:center"'
    html = (f'<h2 style="font-family:Arial,sans-serif">🪖 ONE MEN ARMY – ONE OPEN + ONE CLOSE – for {nx}</h2>'
            f'<p style="font-family:Arial,sans-serif">{honest}<br><b>{live}.</b></p>'
            + (f'<p style="color:#b00;font-family:Arial,sans-serif">⚠️ Could not read today: {", ".join(failed)} (older data used).</p>' if failed else '')
            + f'<table style="border-collapse:collapse"><tr><th {td}>Chart</th><th {td}>Latest result</th><th {td}>Last picks → result</th>'
            f'<th {td} bgcolor="#d9ead3">OPEN for {nx}</th><th {td} bgcolor="#cfe2f3">CLOSE for {nx}</th><th {td}>Test OPEN / CLOSE hits of 150</th></tr>'
            + ''.join(f'<tr><td {td}><b>{nm}</b></td><td {td}>{s["after"]:02d}</td><td {td}>{r}</td>'
                      f'<td {td} bgcolor="#d9ead3"><b style="font-size:22px">{s["open"]}</b></td><td {td} bgcolor="#cfe2f3"><b style="font-size:22px">{s["close"]}</b></td>'
                      f'<td {td}>{a} / {b}</td></tr>' for nm, a, b, r, s in rows) + '</table>'
            '<p style="font-family:Arial,sans-serif;font-size:12px;color:#555">OPEN = first digit of the jodi, CLOSE = second digit. '
            'Each chart: its next result after the "Latest result" shown (next open day of that chart).</p>')
    text = (f'ONE MEN ARMY – ONE OPEN + ONE CLOSE – for {nx}\n{honest}\n{live}.\n'
            + (f'Could not read today: {", ".join(failed)}\n' if failed else '') + '\n'
            + '\n'.join(f'  {nm:24s} latest {s["after"]:02d} | OPEN {s["open"]}  CLOSE {s["close"]} | last: {r} | test {a}/{b} of 150'
                        for nm, a, b, r, s in rows))
    return subj, html, text

def send(subj, html, text):
    cfg = {}
    for l in open(os.path.expanduser('~/.config/day24/send.env')):
        if '=' in l and not l.strip().startswith('#'): k, v = l.split('=', 1); cfg[k.strip()] = v.strip()
    m = EmailMessage(); m['Subject'] = subj; m['From'] = cfg['MAIL_USER']; m['To'] = cfg['MAIL_TO']
    m.set_content(text); m.add_alternative(html, subtype='html')
    os.environ.pop('DAY24_BUNDLE', None)                  # always its own separate email
    with smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=30) as s: s.login(cfg['MAIL_USER'], cfg['MAIL_APP_PASSWORD']); s.send_message(__import__('mailtime').stamp(m))
    print('ONE MEN ARMY email sent')

if __name__ == '__main__':
    if sys.argv[1:2] == ['train']: train(); sys.exit()
    DAY = next((x for x in sys.argv[1:] if not x.startswith('--')), datetime.date.today().isoformat())
    subj, html, text = build(DAY); print(subj); print(text)
    if '--dry' not in sys.argv: send(subj, html, text)
