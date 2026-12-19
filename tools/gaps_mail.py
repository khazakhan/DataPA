"""GAPS-SUPREME-40 – its own separate email (user 2026-12-11): for each of the 24 sets, the numbers that FIRE-FLAME-FROM-30
(OPEN 6 x CLOSE 5) and FIRE-FLAME-FROM-40 (OPEN 8 x CLOSE 5) hold but SUPREME-40 does NOT.  (FFF-30 sits inside FFF-40, so
GAPS = FFF-40 minus SUPREME-40; the FFF-30 ones are marked.)
Fair test on 54,709 held-out rounds (sup40_oof + f4deep): GAPS ~19.8 numbers a set, hit 19.13% (chance 19.8%); when
SUPREME-40 misses, GAPS holds the result 34.4% (chance 33.0%) -> about chance, shown because the user asked, never as sure.
Usage: python3 tools/gaps_mail.py DATE [--dry]   (DATE = the day the lists are for; needs 'oc' saved in day24/lists/DATE.json)"""
import os, sys, json, datetime
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
import importlib.util as _u
_sp = _u.spec_from_file_location('day24', 'tools/day24.py'); d = _u.module_from_spec(_sp); _a = sys.argv; sys.argv = ['x']; _sp.loader.exec_module(d); sys.argv = _a
SUPL = lambda x: 'SUPREME-40 (DEEP)' if str(x) >= '2026-12-14' else 'SUPREME-40'   # user 2026-12-14: label the DEEP lists in every email
F = 'font-family:Arial,sans-serif'
nice = lambda x: datetime.date.fromisoformat(x).strftime('%a %d %b %Y')

def gaps(r):
    oc = r.get('oc')
    if not oc: return None, None
    sup = set(r['list'])
    f30 = {t * 10 + u for t in oc['open'][:6] for u in oc['close'][:5]}
    f40 = {t * 10 + u for t in oc['open'][:8] for u in oc['close'][:5]}
    return sorted(f40 - sup), f30

def card(s, name, r):
    G, f30 = gaps(r)
    if G is None: body, sub = '<span style="color:#777">orders not saved for this list</span>', ''
    else:
        cell = lambda v: (f'<span style="background:#ffe1c4;border-radius:4px;padding:0 2px">{v:02d}</span>' if v in f30 else f'{v:02d}')
        body = '<br>'.join(' '.join(cell(v) for v in G[i:i + 8]) for i in range(0, len(G), 8)) or f'<span style="color:#777">none – {SUPL(DATE)} already holds every FFF number</span>'
        sub = f'{len(G)} gap numbers · {sum(v in f30 for v in G)} from FFF-30'
    res = r.get('result'); badge = ''
    if res not in (None, '**') and G is not None:
        v = int(res); ins = v in r['list']; ing = v in G
        txt, c, bg = ((f'{v:02d} in {SUPL(DATE)}', '#0a6b2b', '#d9f5e1') if ins else (f'{v:02d} ✅ in GAPS', '#0a6b2b', '#d9f5e1') if ing else (f'{v:02d} ❌ in neither', '#9b1c1c', '#fde2e2'))
        badge = f'<div style="margin:0 0 4px"><span style="background:{bg};color:{c};padding:2px 8px;border-radius:12px;font-weight:bold;font-size:12px">{txt}</span></div>'
    return (f'<div style="display:inline-block;vertical-align:top;width:360px;margin:8px 10px 2px 0">'
            f'<table cellpadding="0" cellspacing="0" style="{F};width:100%;border:1px solid #cdd6e4;border-radius:8px;border-collapse:separate">'
            f'<tr><td style="background:#fff1e6;padding:8px 12px;border-radius:8px 8px 0 0"><b style="color:#1f3b63;font-size:15px">{s}. {name}</b>'
            f' <span style="color:#777;font-size:12px">· after {r.get("after", "?")}</span><br><span style="color:#777;font-size:11px">{sub}</span></td></tr>'
            f'<tr><td style="padding:8px 12px 10px">{badge}<div style="font:bold 15px/1.75 Consolas,Menlo,monospace;letter-spacing:2px;color:#1a1a1a;'
            f'background:#f7f9fc;padding:6px 10px;border-radius:6px">{body}</div></td></tr></table></div>')

def live():
    """Running GAPS record over every day whose orders were saved (from 10 Dec): misses, GAPS held, chance."""
    import glob
    m = h = 0; ch = 0.0; days = 0; first = None
    for f in sorted(glob.glob('day24/lists/20??-??-??.json')):
        P = json.load(open(f)); dm = 0
        for s in d.SETS:
            r = P.get(s) or {}; v = r.get('result'); G, _ = gaps(r)
            if G is None or v in (None, '**') or int(v) in r['list']: continue
            m += 1; dm += 1; h += int(v) in G; ch += len(G) / 60
        days += dm > 0
        if dm and not first: first = os.path.basename(f)[:10]
    return m, h, ch, days, first

def table(P, prev):
    """Yesterday's 24 sets (user 2026-12-11 'send me daily this too'): where each result was - SUPREME-40, GAPS, or neither."""
    rows = ''; sp = gp = nb = 0; pmm = pmn = 0; t10 = n10 = 0; g16 = n16 = b1 = 0
    for s in d.SETS:
        r = P.get(s) or {}; v = r.get('result'); G, f30 = gaps(r)
        if v in (None, '**'): rows += f'<tr><td>{s}</td><td>{d.NAMES.get(s, "")}</td><td>{v or "-"}</td><td style="color:#777">{d.off_label(s, prev) if v == "**" else "not scored"}</td><td>-</td><td>-</td><td>-</td></tr>'; continue
        v = int(v)
        if v in r['list']: sp += 1; w, bg = SUPL(prev), '#e3f6e3'
        elif G is not None and v in G: gp += 1; w, bg = '✅ <b>GAPS</b> (' + ('FFF-30' if v in f30 else 'FFF-40') + ')', '#fff1d6'
        else: nb += 1; w, bg = '❌ neither', '#fbe4e4'
        L = set(r['list']); nbs = [x for x in (v - 1, v + 1) if 0 <= x <= 99]; k = sum(x in L for x in nbs)
        pm = '[' + ' '.join(f'<b style="color:#0a6b2b">{x:02d}</b>' if x in L else f'{x:02d}' for x in nbs) + f'] <b>{k}</b>'
        if v not in L: pmn += 1; pmm += k > 0
        s10 = r.get('rank100', [])[:10]; t10 += v in s10; n10 += 1
        if r.get('get16'): g16 += v in r['get16']; n16 += 1; b1 += v == r['get16'][0]
        rows += f'<tr style="background:{bg}"><td>{s}</td><td>{d.NAMES.get(s, "")}</td><td><b>{v:02d}</b></td><td>{w}</td><td>{pm}</td><td>{"💎 <b>PASS</b>" if v in s10 else "-"}</td><td>{("🛡️ <b>PASS</b>" if v in r["get16"] else "-") if r.get("get16") else ""}{" 🎯 <b>BULLET</b>" if r.get("get16") and v == r["get16"][0] else ""}</td></tr>'
    m, h, ch, days, first = live()
    return (f'<h2 style="margin:24px 0 6px;padding:8px 12px;background:#1f3b63;color:#fff;border-radius:6px;{F}">📊 Yesterday {nice(prev)} – {SUPL(prev)} {sp} · GAPS {gp} of {gp + nb} misses · neither {nb}</h2>'
            f'<table border="1" cellpadding="5" style="{F};font-size:13px;border-collapse:collapse;border-color:#bbb"><tr style="background:#dfe8f5"><th>Set</th><th>Name</th><th>Result</th><th>Passed in</th><th>±1 Result Set</th><th>💎 STRONG 10</th><th>🛡️ GET16 / 🎯 BULLET</th></tr>{rows}</table>'
            f'<p style="{F};font-size:12px;color:#555"><b>💎 STRONG 10 yesterday: {t10} of {n10} sets</b> (chance 10% = about {n10 / 10:.1f}).' + (f' <b>🛡️ ROBUST GET16 yesterday: {g16} of {n16} sets</b> (chance 16% = about {n16 * .16:.1f}); <b>🎯 BULLET: {b1}</b> (chance about {n16 / 100:.2f}).' if n16 else '') + '</p>'
            f'<p style="{F};font-size:12px;color:#555">±1 Result Set = [result−1 result+1]; <b style="color:#0a6b2b">green</b> = in {SUPL(prev)}; number = how many. <b>±1 near misses: {pmm} of {pmn} misses</b> (a random 40 list shows about 64%).</p>'
            f'<p style="{F};font-size:12px;color:#555">Running GAPS record since {datetime.date.fromisoformat(first).strftime("%d %b") if first else "-"} ({days} day{"s" if days != 1 else ""}): SUPREME-40 missed {m} sets; GAPS held <b>{h}</b> of them – chance would give about {ch:.1f}. '
            f'Judge only over many days; one good or bad day means little.</p>')

def strong10(T, DATE):
    """💎 STRONG 10 (user 2026-12-11 'strong 10 from SUPREME-40 and GAPS'): fair test of 24 ways to pick 10 from SUPREME-40 + GAPS
    (54,709 rounds, chosen on Sets 01-12 / judged on 13-24 and back): SUPREME-40's own top 10 was best, 12.08% (chance 10%);
    GAPS/FFF boosts never beat it.  Live 03-10 Dec 28 of 179 (15.6%)."""
    import glob
    h = m = 0
    for f in sorted(glob.glob('day24/lists/20??-??-??.json')):
        if os.path.basename(f)[:10] >= DATE: continue
        P = json.load(open(f))
        for s in d.SETS:
            r = P.get(s) or {}; v = r.get('result')
            if v in (None, '**') or 'rank100' not in r: continue
            m += 1; h += int(v) in r['rank100'][:10]
    cell = ''.join(f'<div style="display:inline-block;vertical-align:top;width:200px;margin:6px 8px 2px 0;border:1px solid #cdd6e4;border-radius:8px;{F}">'
                   f'<div style="background:#e8f0fb;padding:6px 10px;border-radius:8px 8px 0 0"><b style="color:#1f3b63;font-size:13px">{s}. {d.NAMES.get(s, "")}</b></div>'
                   f'<div style="font:bold 16px/1.7 Consolas,Menlo,monospace;letter-spacing:2px;padding:6px 10px">'
                   + '<br>'.join(' '.join(f'{v:02d}' for v in sorted((T.get(s) or {}).get('rank100', [])[:10])[i:i + 5]) for i in (0, 5)) + '</div></div>'
                   for s in d.SETS if (T.get(s) or {}).get('rank100'))
    return (f'<h2 style="margin:24px 0 6px;padding:8px 12px;background:#0f5e8c;color:#fff;border-radius:6px;{F}">💎 STRONG 10 – 24 sets – for {nice(DATE)}</h2>'
            f'<p style="{F};font-size:12px;color:#555;margin:2px 0">The 10 strongest numbers of SUPREME-40 + GAPS. Fair test of 24 ways (54,709 past rounds): SUPREME-40\'s own top 10 was best, '
            f'12.08% vs 10% chance – adding GAPS/FFF never beat it. Live so far: <b>{h} of {m}</b> sets (chance about {m / 10:.1f}). About 1 set in 8 – not sure hits.</p>' + cell)

def get16sec(T, DATE):
    """🛡️ ROBUST GET16 + 🎯 BULLET (tools/get16.py, spl/get16_study.md)."""
    import glob
    h = m = bh = 0
    for f in sorted(glob.glob('day24/lists/20??-??-??.json')):
        if os.path.basename(f)[:10] >= DATE: continue
        P = json.load(open(f))
        for s in d.SETS:
            r = P.get(s) or {}; v = r.get('result')
            if v in (None, '**') or not r.get('get16'): continue
            m += 1; h += int(v) in r['get16']; bh += int(v) == r['get16'][0]
    def num(v, vt): return f'<b style="color:#0a6b2b">{v:02d}</b>' if vt >= 8 else f'{v:02d}'
    cell = ''
    for s in d.SETS:
        r = T.get(s) or {}
        if not r.get('get16'): continue
        g = r['get16']; vt = dict(zip(g, r.get('get16_votes', [0] * 16))); so = sorted(g)
        cell += (f'<div style="display:inline-block;vertical-align:top;width:300px;margin:6px 8px 2px 0;border:1px solid #cdd6e4;border-radius:8px;{F}">'
                 f'<div style="background:#e6f4ea;padding:6px 10px;border-radius:8px 8px 0 0"><b style="color:#1f3b63;font-size:13px">{s}. {d.NAMES.get(s, "")}</b>'
                 f' <span style="float:right;background:#1f3b63;color:#fff;border-radius:10px;padding:1px 8px;font-size:12px">🎯 BULLET <b style="font-size:14px">{g[0]:02d}</b></span></div>'
                 f'<div style="font:bold 15px/1.7 Consolas,Menlo,monospace;letter-spacing:2px;padding:6px 10px">'
                 + '<br>'.join(' '.join(num(v, vt[v]) for v in so[i:i + 8]) for i in (0, 8)) + '</div></div>')
    return (f'<h2 style="margin:24px 0 6px;padding:8px 12px;background:#1e6b3a;color:#fff;border-radius:6px;{F}">🛡️ ROBUST GET16 + 🎯 BULLET – 24 sets – for {nice(DATE)}</h2>'
            f'<p style="{F};font-size:12px;color:#555;margin:2px 0">16 numbers from ALL our lists (SUPREME-40, its 4 team models, VOTE 40, FFF-30, FFF-40, MOST-FREQUENT-40, RECENT-40); '
            f'<b style="color:#0a6b2b">green</b> = held by 8+ of the 10 lists. BULLET = the single strongest. Fair test, LAST YEAR (7,200 rounds never used to choose): '
            f'GET16 19.74% vs 16% chance (about 4.7 sets a day), BULLET about 1.35% vs 1%. Live so far: <b>{h} of {m}</b> sets, BULLET {bh}. Not sure hits.</p>' + cell)

def gun4sec(T, DATE, prev):
    """🔫 4 GUN BULLETS (user 2026-12-11): the 4 numbers SUPREME + its 4 team models agree on most.
    Fair test: older years 5.08%, LAST YEAR 5.79% (chance 4%) = about 1.4 sets a day.  98% is impossible with 4 numbers."""
    import glob
    h = m = 0
    for f in sorted(glob.glob('day24/lists/20??-??-??.json')):
        if os.path.basename(f)[:10] >= DATE: continue
        P = json.load(open(f))
        for s in d.SETS:
            r = P.get(s) or {}; v = r.get('result')
            if v in (None, '**') or not r.get('gun4'): continue
            m += 1; h += int(v) in r['gun4']
    yl = ''
    pf = f'day24/lists/{prev}.json'
    if os.path.exists(pf):
        P = json.load(open(pf)); w = [f'Set {s} ({int(P[s]["result"]):02d})' for s in d.SETS if P[s].get('gun4') and P[s].get('result') not in (None, '**') and int(P[s]['result']) in P[s]['gun4']]
        yn = sum(1 for s in d.SETS if P[s].get('gun4') and P[s].get('result') not in (None, '**'))
        if yn: yl = f' Yesterday: <b>{len(w)} of {yn}</b>' + (f' – {", ".join(w)}' if w else '') + '.'
    cells = ''.join(f'<td style="padding:5px 8px;border:1px solid #cdd6e4;border-radius:6px;text-align:center;{F}"><div style="font-size:11px;color:#555">{s} {d.NAMES.get(s, "")}</div>'
                    f'<div style="font:bold 17px Consolas,monospace;letter-spacing:2px;color:#8a1c1c">{" ".join(f"{v:02d}" for v in sorted(T[s]["gun4"]))}</div></td>'
                    + ('</tr><tr>' if i % 6 == 5 else '') for i, s in enumerate([s for s in d.SETS if (T.get(s) or {}).get('gun4')]))
    return (f'<h2 style="margin:24px 0 6px;padding:8px 12px;background:#8a1c1c;color:#fff;border-radius:6px;{F}">🔫 4 GUN BULLETS – 24 sets – for {nice(DATE)}</h2>'
            f'<p style="{F};font-size:12px;color:#555;margin:2px 0">The 4 numbers SUPREME-40 and its 4 team models agree on most. Fair test, LAST YEAR: 5.79% per set (chance 4%) '
            f'= about 1.4 sets a day. Honest: 4 numbers can never carry 98% – that needs about 98 numbers. Live so far: <b>{h} of {m}</b>.{yl}</p>'
            f'<table cellspacing="6" style="border-collapse:separate"><tr>{cells}</tr></table>')

def opensec(T, DATE, prev):
    """💪 STRONG OPEN (user 2026-12-11 'on each set define the strong Open today' -> 'on mail'): per set the top OPEN digit of the
    saved oc ranking, next 2, strong CLOSE 4 and weakest OPEN. Tested: top OPEN ~13% (chance 10%), CLOSE 4 ~41-42% (chance 40%)."""
    import glob
    h = m = 0
    for f in sorted(glob.glob('day24/lists/20??-??-??.json')):
        if os.path.basename(f)[:10] >= DATE: continue
        P = json.load(open(f))
        for s in d.SETS:
            r = P.get(s) or {}; v = r.get('result'); oc = r.get('oc')
            if v in (None, '**') or not oc: continue
            m += 1; h += int(v) // 10 == oc['open'][0]
    yl = ''
    pf = f'day24/lists/{prev}.json'
    if os.path.exists(pf):
        P = json.load(open(pf)); ok = [s for s in d.SETS if (P.get(s) or {}).get('oc') and P[s].get('result') not in (None, '**')]
        w = [f'{s} ({int(P[s]["result"]):02d})' for s in ok if int(P[s]['result']) // 10 == P[s]['oc']['open'][0]]
        if ok: yl = f' Yesterday: <b>{len(w)} of {len(ok)}</b>' + (f' – Set {", ".join(w)}' if w else '') + '.'
    rows = ''.join(f'<tr><td>{s} {d.NAMES.get(s, "")}</td><td align="center" style="font:bold 18px Consolas,monospace;color:#0b6e2e">{oc["open"][0]}</td>'
                   f'<td align="center">{oc["open"][1]}, {oc["open"][2]}</td><td align="center" style="font-family:Consolas,monospace">{" ".join(map(str, oc["close"][:4]))}</td>'
                   f'<td align="center" style="color:#999">{oc["open"][-1]}</td></tr>'
                   for s in d.SETS for oc in [(T.get(s) or {}).get('oc')] if oc)
    return (f'<h2 style="margin:24px 0 6px;padding:8px 12px;background:#0b6e2e;color:#fff;border-radius:6px;{F}">💪 STRONG OPEN – 24 sets – for {nice(DATE)}</h2>'
            f'<p style="{F};font-size:12px;color:#555;margin:2px 0">Per set: the strongest OPEN digit, the next 2, the strong CLOSE 4 and the weakest OPEN. '
            f'Fair test, last year: strong OPEN right ~13% (chance 10%) = about 3 sets a day; top 3 OPEN ~33%; CLOSE 4 ~41-42% (chance 40%). '
            f'Knowing the OPEN does not help pick the CLOSE (tested). Live so far: <b>{h} of {m}</b>.{yl}</p>'
            f'<table border="1" cellpadding="4" style="border-collapse:collapse;border-color:#bbb;{F};font-size:13px">'
            f'<tr style="background:#e6f4ea"><th>Set</th><th>💪 OPEN</th><th>Next 2</th><th>CLOSE 4</th><th>Weakest</th></tr>{rows}</table>')

def oc44sec(T, DATE, prev):
    """🎯 OC 4x4 (user 2026-12-19, tools/oc44.py): OPEN 4 x CLOSE 4 = 16 numbers per set from the final formula
    (logistic formula + gradient boosting, 36 history features).  Frozen test on the newest 10% (never touched): 19.22%
    (chance 16%, fixed-digit bar 16.9%); unseen sets 18.4-18.6%; 23 of 24 sets above 16%.  Live counted from 20 Dec 2026."""
    import glob
    h = m = 0
    for f in sorted(glob.glob('day24/lists/20??-??-??.json')):
        dd = os.path.basename(f)[:10]
        if dd >= DATE or dd < '2026-12-20': continue
        P = json.load(open(f))
        for s in d.SETS:
            r = P.get(s) or {}; v = r.get('result'); g = r.get('oc44')
            if v in (None, '**') or not g: continue
            m += 1; h += int(v) in g['grid']
    yl = ''
    pf = f'day24/lists/{prev}.json'
    if os.path.exists(pf) and prev >= '2026-12-20':
        P = json.load(open(pf)); ok = [s for s in d.SETS if (P.get(s) or {}).get('oc44') and P[s].get('result') not in (None, '**')]
        w = [f'{s} ({int(P[s]["result"]):02d})' for s in ok if int(P[s]['result']) in P[s]['oc44']['grid']]
        if ok: yl = f' Yesterday: <b>{len(w)} of {len(ok)}</b>' + (f' – Set {", ".join(w)}' if w else '') + '.'
    live = f'Live so far: <b>{h} of {m}</b> ({100*h/m:.1f}%).' if m else 'Live tally starts with the 20 Dec results.'
    def grid(g):
        hd = ''.join(f'<td style="padding:1px 4px;color:#7a4a00;font-weight:bold">{u}</td>' for u in g['close'])
        body = ''.join(f'<tr><td style="padding:1px 4px;color:#1f3b63;font-weight:bold">{t}</td>' + ''.join(f'<td style="padding:1px 4px">{t}{u}</td>' for u in g['close']) + '</tr>' for t in g['open'])
        return f'<table style="font:13px Consolas,monospace;border-collapse:collapse;margin:auto"><tr><td></td>{hd}</tr>{body}</table>'
    cells = ''.join(f'<td style="padding:5px 6px;border:1px solid #d9c9a8;border-radius:6px;text-align:center;vertical-align:top;{F}">'
                    f'<div style="font-size:11px;color:#555;margin-bottom:2px">{s} {d.NAMES.get(s, "")}</div>{grid(T[s]["oc44"])}</td>'
                    + ('</tr><tr>' if i % 6 == 5 else '') for i, s in enumerate([s for s in d.SETS if (T.get(s) or {}).get('oc44')]))
    return (f'<h2 style="margin:24px 0 6px;padding:8px 12px;background:#7a4a00;color:#fff;border-radius:6px;{F}">🎯 OC 4x4 – OPEN 4 x CLOSE 4 – 24 sets – for {nice(DATE)}</h2>'
            f'<p style="{F};font-size:12px;color:#555;margin:2px 0">Per set: <b style="color:#1f3b63">OPEN 4</b> down the side x <b style="color:#7a4a00">CLOSE 4</b> across the top = 16 numbers. '
            f'New formula (36 history features, two models agreeing). Frozen test on the newest 10% of every chart, never seen while building: <b>19.2%</b> '
            f'(chance 16%, always-same-digits 16.9%) = about 4 sets a day; 23 of 24 sets above chance. Honest: a small edge, never a sure hit. {live}{yl}<br><b>Sets 13 Maharani Day and 24 Maharani Night: wait for the 👑 MAHARANI MID-DAY email</b> – it sends an UPDATED grid without today\'s earlier Maharani digits (fair test 25.9% → 29.1% and 21.5% → 27.1%).</p>'
            f'<table cellspacing="6" style="border-collapse:separate"><tr>{cells}</tr></table>')

def oc44_send(DATE, dry=False):
    """🎯 OC 4x4 in its own small email (user 2026-12-19) - the GAPS email is already near Gmail's 102 KB clip."""
    import time
    T = json.load(open(f'day24/lists/{DATE}.json'))
    if not any((T.get(s) or {}).get('oc44') for s in d.SETS): print('OC 4x4: not in the lists file - no email'); return
    prev = (datetime.date.fromisoformat(DATE) - datetime.timedelta(days=1)).isoformat()
    html = f'<div style="{F};max-width:900px">' + oc44sec(T, DATE, prev) + '</div>'
    text = '\n'.join(f'Set {s} {d.NAMES.get(s, "")}: OPEN 4 {" ".join(map(str, T[s]["oc44"]["open"]))} x CLOSE 4 {" ".join(map(str, T[s]["oc44"]["close"]))}'
                     for s in d.SETS if (T.get(s) or {}).get('oc44'))
    subj = f'🎯 OC 4x4 – OPEN 4 x CLOSE 4 – 24 sets – for {nice(DATE)}'
    print(subj, len(html.encode()), 'bytes')
    if dry: open(os.path.expanduser('~/.cache/oc44_preview.html'), 'w').write(html); return
    import oma_mail
    for t in range(3):
        try: oma_mail.send(subj, html, text); print('OC 4x4 email sent'); return
        except Exception as e: print('OC 4x4 email failed', t + 1, e); time.sleep(20)

def build(DATE):
    T = json.load(open(f'day24/lists/{DATE}.json'))
    prev = (datetime.date.fromisoformat(DATE) - datetime.timedelta(days=1)).isoformat(); pf = f'day24/lists/{prev}.json'; yl = yt = ''
    if os.path.exists(pf):                                           # how yesterday's GAPS did (only sets whose orders were saved)
        P = json.load(open(pf)); m = h = 0
        for s in d.SETS:
            r = P.get(s) or {}; v = r.get('result'); G, _ = gaps(r)
            if G is None or v in (None, '**') or int(v) in r['list']: continue
            m += 1; h += int(v) in G
        if m: yl = f' <b>Yesterday ({nice(prev)}): {SUPL(prev)} missed {m} sets; GAPS held {h} of them.</b>'
        if m: yt = table(P, prev)
    cards = ''.join(card(s, d.NAMES.get(s, ''), T.get(s) or {}) for s in d.SETS)
    html = (f'<div style="{F};background:#fff8e1;border-left:5px solid #f0b400;padding:8px 12px;font-size:13px">'
            f'<b>GAPS-SUPREME-40 for {nice(DATE)}</b> ({SUPL(DATE)} lists) – for every set, the numbers that FIRE-FLAME-FROM-30 and FIRE-FLAME-FROM-40 hold but '
            f'{SUPL(DATE)} does not. <span style="background:#ffe1c4;border-radius:4px;padding:0 3px">Orange</span> = also in FFF-30; plain = FFF-40 only. '
            f'Honest test (54,709 past rounds): when SUPREME-40 missed, GAPS held the result 34.4% of the time vs 33.0% by chance – about chance, not sure hits.{yl}</div>'
            + yt + gun4sec(T, DATE, prev) + opensec(T, DATE, prev) + get16sec(T, DATE) + strong10(T, DATE) + f'<h2 style="margin:24px 0 6px;padding:8px 12px;background:#1f3b63;color:#fff;border-radius:6px;{F}">🕳️ GAPS-SUPREME-40 – 24 sets in your sequence – for {nice(DATE)}</h2>'
            + cards)
    text = f'GAPS-SUPREME-40 for {DATE}\n' + '\n'.join(f'{s} {d.NAMES.get(s, "")}: ' + ' '.join(f'{v:02d}' for v in (gaps(T.get(s) or {})[0] or [])) for s in d.SETS)
    return f'🔫 4 GUN BULLETS + 💪 STRONG OPEN + 🛡️ ROBUST GET16 + 💎 STRONG 10 + 🕳️ GAPS – for {nice(DATE)}', html, text

if __name__ == '__main__':
    DATE = sys.argv[1]
    if '--open' in sys.argv:                                         # one-off: only the STRONG OPEN section
        T = json.load(open(f'day24/lists/{DATE}.json')); prev = (datetime.date.fromisoformat(DATE) - datetime.timedelta(days=1)).isoformat()
        html = opensec(T, DATE, prev); subj = f'💪 STRONG OPEN – 24 sets – for {nice(DATE)}'
        text = subj + '\n' + '\n'.join(f'{s} {d.NAMES.get(s, "")}: OPEN {T[s]["oc"]["open"][0]}  next {T[s]["oc"]["open"][1]},{T[s]["oc"]["open"][2]}  CLOSE {" ".join(map(str, T[s]["oc"]["close"][:4]))}' for s in d.SETS if (T.get(s) or {}).get('oc'))
        print(subj, len(html.encode()), 'bytes')
        if '--dry' not in sys.argv: import oma_mail; oma_mail.send(subj, html, text); print('STRONG OPEN email sent')
        sys.exit()
    subj, html, text = build(DATE)
    print(subj, len(html.encode()), 'bytes')
    if '--dry' in sys.argv:
        open(os.path.expanduser('~/.cache/gaps_preview.html'), 'w').write(html); sys.exit()
    import oma_mail; oma_mail.send(subj, html, text)
    print('GAPS-SUPREME-40 email sent')
    oc44_send(DATE)
