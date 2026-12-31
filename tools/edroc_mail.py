"""🏅 EDRPASS OC4x4 ALL 20 SETS (user 2026-12-31): OPEN 4 x CLOSE 4 for every EDRPASS 20 chart, own nightly email.
Model = the Mangal OC model (tools/oc44mg_model.pkl, trained on 15 mangalgames charts - none of these charts), chosen by the
fair test tools/edr_oc_test.py (spl/edr_oc_test.md): newest 150 results of each of the 20 charts held out (3,000 results):
OPEN 47.9% / CLOSE 44.8% / both 21.6% (chance 40 / 40 / 16, z +8.3); 24-set model 19.7%; most-frequent digits 17.9-19.3%;
blends of models and models trained on the dpboss charts were not better.  Never a sure hit.
State spl/edroc_state.json (last lists + live log).  Usage: python3 tools/edroc_mail.py DAY [--dry]"""
import os, sys, json, datetime
import numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); _a = sys.argv; sys.argv = ['x']
import oc44, oc44mg, oc44_study as o, spl_daily, spl_model
sys.argv = _a
STATE = 'spl/edroc_state.json'; LABEL = 'EDRPASS OC4x4 ALL 20 SETS'
F = 'font-family:Arial,Helvetica,sans-serif;color:#222'


def grid(V, mdl):
    n = len(V); seq = [(v, i // 7, i % 7) for i, v in enumerate(V)] + [(0, n // 7, n % 7)]
    X, _, _ = o.build_set('99', seq=seq, last_only=True); side = np.array([0, 1])
    p_lr = mdl['lr'].decision_function(oc44.long_X((X - mdl['mu']) / mdl['sd'], side)).reshape(2, 10)
    Xl = X.reshape(-1, X.shape[2]); p_gb = mdl['gb'].predict_proba(np.hstack([Xl, np.repeat(side, 10)[:, None], np.tile(np.arange(10), 2)[:, None]]))[:, 1].reshape(2, 10)
    rk = lambda S: np.argsort(np.argsort(S, 1), 1); sc = rk(p_lr) + rk(p_gb) + 1e-3 * p_gb
    return [sorted(int(x) for x in np.argsort(-sc[k], kind='stable')[:4]) for k in (0, 1)]


def nm(c): return spl_daily.nice_name('dp_' + c).replace(' (dpboss)', '') if hasattr(spl_daily, 'nice_name') else c.replace('-', ' ').title()


def build(DAY, dry=False):
    mdl = oc44mg.load_model()
    if mdl is None: raise SystemExit('Mangal OC model missing - python3 tools/oc44mg.py train')
    st = json.load(open(STATE)) if os.path.exists(STATE) else {'lists': {}, 'log': []}
    T = json.load(open('spl/edr_oc_test.json'))['charts']; ER = spl_daily.EDR(DAY); now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    scored, cards, new = [], [], {}
    for i, c in enumerate(ER, 1):
        V = spl_model.load(f'spl/charts/dp_{c}.txt'); old = st['lists'].get(c)
        if old and len(V) > old['n']:                       # the chart moved on: score the list made before
            r = V[old['n']]; od, cd = r // 10 in old['open'], r % 10 in old['close']
            scored.append(dict(c=c, r=r, after=old['after'], od=od, cd=cd, both=od and cd))
            if not dry: st['log'].append([DAY, c, r, int(od), int(cd)])
        op, cl = grid(V, mdl); new[c] = dict(open=op, close=cl, after=f'{V[-1]:02d}', n=len(V), made=now)
        cards.append((i, c, op, cl, f'{V[-1]:02d}'))
    st['lists'] = {**st['lists'], **new}
    if not dry: json.dump(st, open(STATE, 'w'), indent=0)
    nice = lambda d: datetime.date.fromisoformat(d).strftime('%a %d %b %Y')
    nb = sum(s['both'] for s in scored)
    rows = ''.join(f'<tr style="border-top:1px solid #e3e8ef"><td style="padding:4px 6px">{nm(s["c"])}</td><td style="text-align:center">{s["after"]}</td>'
                   f'<td style="text-align:center;font:bold 14px Consolas,monospace">{s["r"]:02d}</td>'
                   f'<td style="text-align:center">{"✅" if s["od"] else "❌"}</td><td style="text-align:center">{"✅" if s["cd"] else "❌"}</td>'
                   f'<td style="text-align:center">{"✅ PASS" if s["both"] else "❌"}</td></tr>' for s in scored)
    table = ('' if not scored else
             f'<div style="margin:12px 0 4px;font:bold 13px Arial;color:#14532d">📋 RESULTS since the last mail – PASS ✅ / FAIL ❌</div>'
             f'<table cellpadding="0" cellspacing="0" style="{F};font-size:12px;border-collapse:collapse;width:100%;border:1px solid #cfe3d6">'
             f'<tr style="background:#e9f6ee"><th style="padding:5px;text-align:left">Chart</th><th>After</th><th>Result</th><th>OPEN</th><th>CLOSE</th><th>OC 4x4</th></tr>{rows}'
             f'<tr style="background:#fff4d6;font-weight:bold"><td style="padding:5px 6px">PASSED</td><td></td><td></td><td style="text-align:center">{sum(s["od"] for s in scored)}/{len(scored)}</td>'
             f'<td style="text-align:center">{sum(s["cd"] for s in scored)}/{len(scored)}</td><td style="text-align:center">{nb}/{len(scored)}</td></tr></table>')
    L = st['log']; pc = lambda h, n: f'{h}/{n} = {100 * h / n:.1f}%' if n else 'starts with the next results'
    live = (f'<div style="margin:8px 0;padding:8px 10px;border-left:4px solid #ffd166;border-radius:6px;font-size:12px">' +
            (f'<b>LIVE TALLY</b> (from 31 Dec 2026): OPEN {pc(sum(x[3] for x in L), len(L))} · CLOSE {pc(sum(x[4] for x in L), len(L))} · '
            f'OC 4x4 {pc(sum(x[3] and x[4] for x in L), len(L))}' if L else '<b>LIVE TALLY</b> starts with the next results') + f'<br><span style="color:#666">Fair test on 3,000 held-out results (newest 150 of each chart, never used to build the model): '
            f'OPEN 47.9% · CLOSE 44.8% · both 21.6% (chance 40% / 40% / 16%). Better than chance, never a sure hit.</span></div>')

    def card(i, c, op, cl, after):
        h = T.get(c, [0, 0, 0, 1]); jod = '<br>'.join(' '.join(f'{a}{b}' for b in cl) for a in op)
        chip = lambda d, bg, fg: f'<td style="background:{bg};color:{fg};font:bold 22px Consolas,monospace;padding:4px 9px;border-radius:6px;text-align:center">{d}</td>'
        return (f'<div style="display:inline-block;vertical-align:top;width:370px;margin:8px 8px 2px 0">'
                f'<table cellpadding="0" cellspacing="0" style="{F};width:100%;border:1px solid #cfe3d6;border-radius:8px;border-collapse:separate">'
                f'<tr><td style="background:#e9f6ee;padding:7px 12px;border-radius:8px 8px 0 0"><b style="color:#14532d;font-size:15px">{i}. {nm(c)}</b> '
                f'<span style="color:#777;font-size:11px">· after <b>{after}</b> · tested O {100 * h[0] / h[3]:.0f}% · C {100 * h[1] / h[3]:.0f}% · both {100 * h[2] / h[3]:.0f}%</span></td></tr>'
                f'<tr><td style="padding:8px 12px 2px"><div style="font-size:11px;color:#777">OPEN 4</div><table cellspacing="5"><tr>{"".join(chip(d, "#e8f0fb", "#1e3a8a") for d in op)}</tr></table>'
                f'<div style="font-size:11px;color:#777">CLOSE 4</div><table cellspacing="5"><tr>{"".join(chip(d, "#fff1d6", "#92400e") for d in cl)}</tr></table></td></tr>'
                f'<tr><td style="padding:4px 12px 10px"><div style="font-size:11px;color:#777">OC 4x4 = 16 numbers</div>'
                f'<div style="font:bold 14px/1.7 Consolas,monospace;letter-spacing:2px;background:#f6faf7;padding:5px 9px;border-radius:6px">{jod}</div></td></tr></table></div>')
    nx = (datetime.date.fromisoformat(DAY)).isoformat()
    head = (f'<div style="background:#0f3d24;background-image:linear-gradient(135deg,#0f3d24 0%,#8a5a00 100%);border-radius:14px;padding:16px">'
            f'<div style="font:bold 10px Arial;color:#ffd166;letter-spacing:2px">EDRPASS 20 CHARTS · OPEN 4 × CLOSE 4</div>'
            f'<div style="font:bold 24px Georgia,serif;color:#fff;margin-top:4px">🏅 {LABEL}</div>'
            f'<div style="font:14px Arial;color:#dcefe3;margin-top:2px">new OPEN / CLOSE for {nice(nx)} (or the chart\'s next open day)</div></div>')
    html = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"></head><body style="margin:0;background:#fff">'
            f'<div style="max-width:790px;margin:auto;padding:8px;{F}">{head}{table}{live}' + ''.join(card(*x) for x in cards) + '</div></body></html>')
    txt = f'{LABEL} – for {nice(nx)}\n' + '\n'.join(f'{i:2d}. {nm(c):20s} after {a}  OPEN {" ".join(map(str, op))}  CLOSE {" ".join(map(str, cl))}' for i, c, op, cl, a in cards)
    subj = f'🏅 {LABEL} – OPEN 4 × CLOSE 4 – for {nice(nx)}' + (f' | last: OC {nb}/{len(scored)}' if scored else '')
    return subj, html, txt


if __name__ == '__main__':
    DAY = sys.argv[1]; dry = '--dry' in sys.argv
    subj, html, txt = build(DAY, dry)
    print(subj, len(html.encode()), 'bytes'); print(txt)
    if dry: open(os.path.expanduser('~/.cache/edroc_preview.html'), 'w').write(html); sys.exit()
    import oma_mail; oma_mail.send(subj, html, txt)
    print('EDRPASS OC4x4 email sent')
