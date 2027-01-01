"""🌟 SAGUN (user 2027-01-01): OPEN 4 x CLOSE 4 for 20 dpboss charts in the user's order + ⭐ STRONG charts + 🎯 SHOOTER (top OPEN x top CLOSE).
Model tools/sagun_model.pkl (tools/sagun.py).  Fair tests spl/sagun_test.md: hidden newest 150 of each chart 19.8% (chance 16%),
bulk 6 windows 20.1%; STRONG Kamal Day / Mahadevi / Kamal Morning / Bombay Day 22-26%; SHOOTER 1.39% v 1%.  Karnataka Night: not on dpbossss
(only 10 results on dpbosspre.com) - left out until it has history.  Never a sure hit.
State spl/sagun_state.json (last lists + live log).  Usage: python3 tools/sagun_mail.py DAY [--dry] [--refresh]"""
import os, sys, json, datetime
import numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools'); _a = sys.argv; sys.argv = ['x']
import oc44, oc44_study as o, spl_model, sagun
sys.argv = _a
STATE = 'spl/sagun_state.json'; LABEL = 'SAGUN'
F = 'font-family:Arial,Helvetica,sans-serif;color:#222'
NAME = {'old-mumbai': 'Old Mumbai', 'ratan-khatri': 'Ratan Khatri', 'mahadevi': 'Mahadevi', 'padmavathi': 'Padmavathi'}


def nm(c): return NAME.get(c, c.replace('-', ' ').title())


def scores(V, mdl):
    n = len(V); seq = [(v, i // 7, i % 7) for i, v in enumerate(V)] + [(0, n // 7, n % 7)]
    X, _, _ = o.build_set('97', seq=seq, last_only=True); side = np.array([0, 1])
    p_lr = mdl['lr'].decision_function(oc44.long_X((X - mdl['mu']) / mdl['sd'], side)).reshape(2, 10)
    Xl = X.reshape(-1, X.shape[2]); p_gb = mdl['gb'].predict_proba(np.hstack([Xl, np.repeat(side, 10)[:, None], np.tile(np.arange(10), 2)[:, None]]))[:, 1].reshape(2, 10)
    rk = lambda S: np.argsort(np.argsort(S, 1), 1); sc = rk(p_lr) + rk(p_gb) + 1e-3 * p_gb
    return [[int(x) for x in np.argsort(-sc[k], kind='stable')[:4]] for k in (0, 1)]       # best first


def refresh():
    """read the 20 dpboss pages (one visit, dpcache) and take a page only when its older results line up with the saved chart."""
    src = open('tools/spl_fetch.py').read().split('which = ')[0]; g = {'__file__': os.path.abspath('tools/spl_fetch.py')}; exec(src, g); g['PAUSE'] = 1.2
    for c in sagun.SG:
        f = f'spl/charts/dp_{c}.txt'; old = open(f).read().split()
        try: new = g['dp'](c)
        except Exception as e: print('refresh', c, 'FAILED', e); continue
        k = min(len(old), 40)
        if len(new) >= len(old) and [x for x in new[len(old) - k:len(old)]] == old[-k:]:
            if len(new) > len(old): open(f, 'w').write('\n'.join(new) + '\n'); print('refresh', c, '+', len(new) - len(old))
        else: print('refresh', c, 'does NOT line up - kept the saved chart')


def build(DAY, dry=False):
    mdl = sagun.load_model()
    if mdl is None: raise SystemExit('SAGUN model missing - python3 tools/sagun.py train')
    st = json.load(open(STATE)) if os.path.exists(STATE) else {'lists': {}, 'log': []}
    T = json.load(open('spl/sagun_test.json'))['charts']; now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    scored, cards, new = [], [], {}
    for i, c in enumerate(sagun.SG, 1):
        V = spl_model.load(f'spl/charts/dp_{c}.txt'); old = st['lists'].get(c)
        if old and len(V) > old['n']:                       # the chart moved on: score the list made before
            r = V[old['n']]; od, cd = r // 10 in old['open'], r % 10 in old['close']; sh = r == old['shooter']
            scored.append(dict(c=c, r=r, after=old['after'], od=od, cd=cd, both=od and cd, sh=sh))
            if not dry: st['log'].append([DAY, c, r, int(od), int(cd), int(sh)])
        op, cl = scores(V, mdl); shooter = op[0] * 10 + cl[0]
        new[c] = dict(open=sorted(op), close=sorted(cl), shooter=shooter, after=f'{V[-1]:02d}', n=len(V), made=now)
        cards.append((i, c, sorted(op), sorted(cl), shooter, f'{V[-1]:02d}'))
    st['lists'] = {**st['lists'], **new}
    if not dry: json.dump(st, open(STATE, 'w'), indent=0)
    nice = lambda d: datetime.date.fromisoformat(d).strftime('%a %d %b %Y')
    nb = sum(s['both'] for s in scored)
    rows = ''.join(f'<tr style="border-top:1px solid #e6def5"><td style="padding:4px 6px">{"⭐ " if s["c"] in sagun.STRONG else ""}{nm(s["c"])}</td><td style="text-align:center">{s["after"]}</td>'
                   f'<td style="text-align:center;font:bold 14px Consolas,monospace">{s["r"]:02d}</td>'
                   f'<td style="text-align:center">{"✅" if s["od"] else "❌"}</td><td style="text-align:center">{"✅" if s["cd"] else "❌"}</td>'
                   f'<td style="text-align:center">{"✅ PASS" if s["both"] else "❌"}</td><td style="text-align:center">{"🎯" if s["sh"] else "–"}</td></tr>' for s in scored)
    table = ('' if not scored else
             f'<div style="margin:12px 0 4px;font:bold 13px Arial;color:#4c1d95">📋 RESULTS since the last mail – PASS ✅ / FAIL ❌</div>'
             f'<table cellpadding="0" cellspacing="0" style="{F};font-size:12px;border-collapse:collapse;width:100%;border:1px solid #ddd0f3">'
             f'<tr style="background:#f1eafd"><th style="padding:5px;text-align:left">Chart</th><th>After</th><th>Result</th><th>OPEN</th><th>CLOSE</th><th>OC 4x4</th><th>🎯</th></tr>{rows}'
             f'<tr style="background:#fff4d6;font-weight:bold"><td style="padding:5px 6px">PASSED</td><td></td><td></td><td style="text-align:center">{sum(s["od"] for s in scored)}/{len(scored)}</td>'
             f'<td style="text-align:center">{sum(s["cd"] for s in scored)}/{len(scored)}</td><td style="text-align:center">{nb}/{len(scored)}</td><td style="text-align:center">{sum(s["sh"] for s in scored)}</td></tr></table>')
    L = st['log']; pc = lambda h, n: f'{h}/{n} = {100 * h / n:.1f}%' if n else '–'
    LS = [x for x in L if x[1] in sagun.STRONG]
    live = (f'<div style="margin:8px 0;padding:8px 10px;border-left:4px solid #f4a300;border-radius:6px;font-size:12px">' +
            (f'<b>LIVE TALLY</b> (from 1 Jan 2027): OC 4x4 {pc(sum(x[3] and x[4] for x in L), len(L))} · ⭐ STRONG {pc(sum(x[3] and x[4] for x in LS), len(LS))} · '
             f'OPEN {pc(sum(x[3] for x in L), len(L))} · CLOSE {pc(sum(x[4] for x in L), len(L))} · 🎯 SHOOTER {sum(x[5] for x in L)}/{len(L)}' if L else '<b>LIVE TALLY</b> starts with the next results')
            + f'<br><span style="color:#666">Fair tests (numbers never used to build the model): newest 150 of each chart hidden – OC 4x4 19.8% (OPEN 46.1% · CLOSE 43.2%); '
              f'6 older windows 20.1% (chance 16% / 40% / 40%). ⭐ STRONG charts 22–26%. 🎯 SHOOTER (1 number) 1.39% v 1% chance. Better than chance, never a sure hit.</span></div>')

    def card(i, c, op, cl, shooter, after):
        t = T.get(c, {}); b9 = t.get('bulk900'); tt = t.get('test', [0, 0, 0, 0]); strong = c in sagun.STRONG
        tested = (f'tested {b9:.0f}%' if b9 else (f'new chart · {tt[2]}/{tt[3]} tested' if tt[3] else 'new chart'))
        jod = '<br>'.join(' '.join(f'<span style="{"background:#f4a300;color:#2b1d00;border-radius:4px;padding:0 2px" if a * 10 + b == shooter else ""}">{a}{b}</span>' for b in cl) for a in op)
        chip = lambda d, bg, fg: f'<td style="background:{bg};color:{fg};font:bold 21px Consolas,monospace;padding:4px 9px;border-radius:6px;text-align:center">{d}</td>'
        bd = '2px solid #f4a300' if strong else '1px solid #ddd0f3'; hb = '#fff4d6' if strong else '#f1eafd'
        return (f'<div style="display:inline-block;vertical-align:top;width:370px;margin:8px 8px 2px 0">'
                f'<table cellpadding="0" cellspacing="0" style="{F};width:100%;border:{bd};border-radius:8px;border-collapse:separate">'
                f'<tr><td style="background:{hb};padding:7px 12px;border-radius:8px 8px 0 0"><b style="color:#4c1d95;font-size:15px">{i}. {"⭐ " if strong else ""}{nm(c)}</b> '
                f'<span style="color:#777;font-size:11px">· after <b>{after}</b> · {tested}</span>'
                + (f'<br><span style="font:bold 11px Arial;color:#7a4b00">⭐ STRONG SAGUN chart – held-out {b9:.1f}% (newest 900) · {100*tt[2]/tt[3]:.1f}% (hidden 150)</span>' if strong and b9 and tt[3] else '') +
                f'</td></tr>'
                f'<tr><td style="padding:8px 12px 2px"><div style="font-size:11px;color:#777">OPEN 4</div><table cellspacing="5"><tr>{"".join(chip(d, "#ede4fb", "#4c1d95") for d in op)}</tr></table>'
                f'<div style="font-size:11px;color:#777">CLOSE 4</div><table cellspacing="5"><tr>{"".join(chip(d, "#fff1d6", "#92400e") for d in cl)}</tr></table></td></tr>'
                f'<tr><td style="padding:2px 12px 4px"><span style="display:inline-block;background:#2e1065;color:#ffd166;border-radius:8px;padding:4px 10px;font:bold 13px Arial">🎯 SHOOTER {shooter:02d}</span></td></tr>'
                f'<tr><td style="padding:4px 12px 10px"><div style="font-size:11px;color:#777">OC 4x4 = 16 numbers (gold = SHOOTER)</div>'
                f'<div style="font:bold 14px/1.7 Consolas,monospace;letter-spacing:2px;background:#faf7ff;padding:5px 9px;border-radius:6px">{jod}</div></td></tr></table></div>')
    head = (f'<div style="background:#2e1065;background-image:linear-gradient(135deg,#2e1065 0%,#8a5a00 100%);border-radius:14px;padding:16px">'
            f'<div style="font:bold 10px Arial;color:#ffd166;letter-spacing:2px">{len(sagun.SG)} DPBOSS CHARTS · OPEN 4 × CLOSE 4 · ⭐ STRONG · 🎯 SHOOTER</div>'
            f'<div style="font:bold 26px Georgia,serif;color:#fff;margin-top:4px">🌟 {LABEL}</div>'
            f'<div style="font:14px Arial;color:#ede4fb;margin-top:2px">OPEN / CLOSE for the NEXT result of each chart · made {datetime.datetime.now().strftime("%a %d %b %Y %H:%M")}</div></div>')
    note = ('<div style="margin:6px 0;font:11px Arial;color:#666">⭐ STRONG = Kamal Day, Mahadevi, Kamal Morning, Bombay Day (strongest in both the hidden test and the 6-window bulk test). '
            'Karnataka Night is not in SAGUN yet: it is not on dpbossss and dpbosspre.com has only 10 results – it will be added when it has history.</div>')
    html = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"></head><body style="margin:0;background:#fff">'
            f'<div style="max-width:790px;margin:auto;padding:8px;{F}">{head}{table}{live}{note}' + ''.join(card(*x) for x in cards) + '</div></body></html>')
    txt = f'{LABEL} – for {nice(DAY)}\n' + '\n'.join(f'{i:2d}. {"*" if c in sagun.STRONG else " "}{nm(c):18s} after {a}  OPEN {" ".join(map(str, op))}  CLOSE {" ".join(map(str, cl))}  SHOOTER {sh:02d}'
                                                  for i, c, op, cl, sh, a in cards)
    subj = f'🌟 {LABEL} – OPEN 4 × CLOSE 4 + ⭐ STRONG + 🎯 SHOOTER – for {nice(DAY)}' + (f' | last: OC {nb}/{len(scored)}' if scored else '')
    return subj, html, txt


if __name__ == '__main__':
    DAY = sys.argv[1]; dry = '--dry' in sys.argv
    if '--refresh' in sys.argv: refresh()
    subj, html, txt = build(DAY, dry)
    print(subj, len(html.encode()), 'bytes'); print(txt)
    if dry: open(os.path.expanduser('~/.cache/sagun_preview.html'), 'w').write(html); sys.exit()
    import oma_mail; oma_mail.send(subj, html, txt)
    print('SAGUN email sent')
