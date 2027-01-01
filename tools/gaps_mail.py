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

COMBO_FROM = '2026-12-21'   # 🤝 COMBO live tally starts with the 21 Dec lists (user 2026-12-20 'combine with GET16 and SUPREME-40')
STRONG_OC6 = ('01', '04', '07', '13', '16', '24')


def oc44sec(T, DATE, prev):
    """🎯 KK-OC4x4RGUN (user 2026-12-19/20, tools/oc44.py): OPEN 4 x CLOSE 4 = 16 numbers per set from the final formula
    (logistic formula + gradient boosting, 36 history features).  Frozen test on the newest 10% (never touched): 19.2%
    (chance 16%, fixed-digit bar 16.9%); unseen sets 18.4-18.6%; 23 of 24 sets above 16%.  Live counted from 20 Dec 2026.
    Design (user 2026-12-20 'design this very beautifully'): navy/gold cards that wrap 2-up on a phone."""
    import glob
    NAVY, GOLD, INK, MUTE, CREAM = '#14213d', '#f4a300', '#1d2433', '#6b7280', '#fff8e7'
    MID = json.load(open('day24/maharani_mid.json')) if os.path.exists('day24/maharani_mid.json') else {}
    def used(day, s, g):   # Sets 13/24: the UPDATED grid from the Maharani mid-day email is the one the user plays (user 2026-12-20)
        u = (MID.get(day) or {}).get(f'oc44_{s}')
        return {t * 10 + c for t in u['open'] for c in u['close']} if u else set(g['grid'])
    h = m = ch = cm = 0
    for f in sorted(glob.glob('day24/lists/20??-??-??.json')):
        dd = os.path.basename(f)[:10]
        if dd >= DATE or dd < '2026-12-20': continue
        P = json.load(open(f))
        for s in d.SETS:
            r = P.get(s) or {}; v = r.get('result'); g = r.get('oc44')
            if v in (None, '**') or not g: continue
            m += 1; h += int(v) in used(dd, s, g)
            if r.get('get16') and dd >= COMBO_FROM: cm += 1; ch += int(v) in used(dd, s, g) | set(r['get16'])   # 🤝 COMBO tally
    yhits, yn, ycombo = [], 0, []
    pf = f'day24/lists/{prev}.json'
    if os.path.exists(pf) and prev >= '2026-12-20':
        P = json.load(open(pf)); ok = [s for s in d.SETS if (P.get(s) or {}).get('oc44') and P[s].get('result') not in (None, '**')]
        yn = len(ok); yhits = [(s, int(P[s]['result'])) for s in ok if int(P[s]['result']) in used(prev, s, P[s]['oc44'])]
        ycombo = [(s, int(P[s]['result'])) for s in ok if P[s].get('get16') and int(P[s]['result']) not in used(prev, s, P[s]['oc44']) and int(P[s]['result']) in P[s]['get16']]
    wd = datetime.date.fromisoformat(DATE).weekday()
    off = set()
    for s in d.SETS:
        try:
            if wd in d.closed_weekdays(s): off.add(s)
        except Exception: pass
    chip = lambda big, small: (f'<div style="display:inline-block;vertical-align:top;margin:0 5px 6px 0;background:#22335a;border:1px solid #8a6a1e;border-radius:9px;padding:4px 7px;text-align:center;min-width:52px">'
                               f'<div style="font:bold 16px Georgia,serif;color:{GOLD}">{big}</div><div style="font:10px Arial,sans-serif;color:#d6dbe6">{small}</div></div>')
    live = f'{h} of {m}' if m else 'Day 1'; lives = f'live ({100*h/m:.1f}%)' if m else 'live tally'
    yb = f'{len(yhits)} of {yn}' if yn else 'first day'
    nrun = len([s for s in d.SETS if (T.get(s) or {}).get('oc44') and s not in off])
    head = (f'<div style="background:{NAVY};background-image:linear-gradient(135deg,#14213d 0%,#24365f 100%);border-radius:14px;padding:16px 16px 10px">'
            f'<div style="font:bold 10px Arial,sans-serif;color:{GOLD};letter-spacing:2px">OPEN 4 × CLOSE 4 · 16 NUMBERS A SET</div>'
            f'<div style="font:bold 25px Georgia,serif;color:#ffffff;margin-top:4px">🎯 KK-OC4x4RGUN</div>'
            f'<div style="font:14px Arial,sans-serif;color:#d6dbe6;margin:2px 0 10px">{nice(DATE)} · {nrun} sets running today</div>'
            f'{chip("19.2%", "tested")} {chip(live, lives)} {chip(yb, "yesterday")} {chip("16%", "chance")} '
            f'{chip(f"{ch} of {cm}" if cm else "32.9%", "🤝 COMBO")}</div>')
    ystrip = ''
    if yn:
        items = ' '.join(f'<span style="display:inline-block;background:#e7f6ec;border:1px solid #9bd3ae;color:#16653a;border-radius:20px;padding:3px 10px;margin:3px 4px 0 0;font:bold 12px Arial,sans-serif">Set {s} · {v:02d}</span>' for s, v in yhits)
        ystrip = (f'<div style="margin:12px 0 0;padding:10px 14px;background:#f5fbf7;border-left:4px solid #2e9e4f;border-radius:8px;font:13px Arial,sans-serif;color:{INK}">'
                  f'<b>✅ Yesterday {len(yhits)} of {yn} passed</b>' + (f'<div>{items}</div>' if items else ' – no set passed yesterday.')
                  + (f'<div style="margin-top:4px">🤝 COMBO also caught: ' + ' '.join(f'<b>Set {s} · {v:02d}</b>' for s, v in ycombo) + '</div>' if ycombo else '') + '</div>')
    run = [s for s in d.SETS if (T.get(s) or {}).get('oc44') and s not in off and 'conf' in T[s]['oc44']]
    _SMJ = json.load(open('spl/set_marks.json'))['sets']
    star = set(STRONG_OC6)   # ⭐ STRONG OC (user 2027-01-01, heavy test tools/oc24_strong_test.py): gold card + heavy-test line
    _old_star = set()   # ⭐ surest 5 switched OFF 2026-12-20: fair 3-19 Dec check, gold 15/85 (17.6%) v others 73/289 (25.3%) - not shown until live data proves it (conf still saved)
    def card(s, g):
        dim = s in off
        oo, cc = sorted(g['open']), sorted(g['close'])
        top = ''.join(f'<td class="h"><span class="k">{u}</span></td>' for u in cc)
        g16 = set(T[s].get('get16') or []) if not dim else set()
        rows = ''.join(f'<tr><td class="h"><span class="o">{t}</span></td>' + ''.join(f'<td class="c{" b" if t * 10 + u in g16 else ""}">{t}{u}</td>' for u in cc) + '</tr>' for t in oo)
        extra = [x for x in (T[s].get('get16') or []) if x not in {t * 10 + u for t in oo for u in cc}] if not dim else []
        combo = (f'<div style="margin-top:6px;padding:4px 5px;background:#eef8f1;border-radius:6px;font:10px Arial,sans-serif;color:#16653a">🤝 <b>+ GET16</b><br>'
                 + ' '.join(f'<span style="font:bold 12px Consolas,Menlo,monospace;color:#16653a">{x:02d}</span>' for x in sorted(extra)) + '</div>') if extra else ''
        crown = (f'<div style="margin-top:6px;padding:4px 6px;background:#fbeaf3;border-radius:6px;font:bold 10px Arial,sans-serif;color:#7a1f5c">👑 wait for the mid-day UPDATED grid</div>'
                 if s in ('13', '24') and not dim else '')
        if g.get('adj') and not dim:
            src, wv = g['adj'].split(':')
            crown += (f'<div style="margin-top:6px;padding:4px 6px;background:#e8f1fb;border-radius:6px;font:bold 10px Arial,sans-serif;color:#1f3b63">'
                      f'🌙 yesterday\'s {d.NAMES.get(src, src)} {wv} – digits {wv[0]} {wv[1]} left out</div>')
        tag = ''
        if s in star and not dim:
            hv = _SMJ.get(s, {}).get('oc_heavy') or [0, 0]
            crown = (f'<div style="margin-top:6px;padding:4px 6px;background:#fff4d6;border:1px solid {GOLD};border-radius:6px;font:bold 10px Arial,sans-serif;color:#7a4b00">'
                     f'⭐ STRONG OC · heavy test {hv[0]:.1f}% (newest 900) · {hv[1]:.1f}% (hidden 300)</div>') + crown
        dm = ' style="opacity:.45"' if dim else (f' style="border-color:{GOLD};box-shadow:0 0 0 1px {GOLD};background:#fffdf5"' if s in star else '')
        import set_marks as _sm
        return (f'<div class="cd"{dm}><div style="margin-bottom:6px">{tag}<span class="n">{s}</span> <span class="nm">{"⭐ " if s in star else ""}{d.NAMES.get(s, "")}</span><br>{_sm.badge(s, "oc")}</div>'
                f'<table cellpadding="0" cellspacing="0" class="g"><tr><td></td>{top}</tr>{rows}</table>{combo}{crown}</div>')
    have = [s for s in d.SETS if (T.get(s) or {}).get('oc44')]
    cards = ''.join(card(s, T[s]['oc44']) for s in have if s not in off)
    if any(s in off for s in have):
        cards += (f'<div style="margin:10px 0 8px;font:bold 12px Arial,sans-serif;color:{MUTE};letter-spacing:2px">OFF TODAY</div>'
                  + ''.join(card(s, T[s]['oc44']) for s in have if s in off))
    legend = (__import__('set_marks').legend('oc') + f'<div style="margin:14px 0 6px;font:12px Arial,sans-serif;color:{MUTE}">'
              f'<span style="display:inline-block;width:12px;height:12px;border-radius:6px;background:{NAVY};vertical-align:middle"></span> OPEN digit &nbsp; '
              f'<span style="display:inline-block;width:12px;height:12px;border-radius:6px;background:{GOLD};vertical-align:middle"></span> CLOSE digit &nbsp; '
              f'each grid = the 16 numbers for that set<br>'
              f'🤝 <b>COMBO = grid + the green “+ GET16” numbers</b> (about 28 numbers)<br>'
              f'<span style="display:inline-block;border:2px solid #2e9e4f;border-radius:4px;padding:0 3px;background:#e7f6ec">green edge</span> = that grid number is in GET16 too'
              + (f'<br>⭐ <b>gold card = STRONG OC set</b> (Sets 01 04 07 13 16 24): heavy test 1 Jan 2027 – the same 4+4 digits passed 20–24% on these sets v about 19% for all 24 '
                 f'(chance 16%); bulk test over 5 older windows: strongest sets 20.7% v 19.0%. Stronger, but still about 4 misses in 5 – never a sure pass.' if star else '') + '</div>')
    foot = (f'<div style="margin-top:8px;padding:10px 14px;background:#f7f8fb;border-radius:8px;font:11px/1.5 Arial,sans-serif;color:{MUTE}">'
            f'How it was tested: every past result of the 24 charts predicted from its own past only; the newest 10% was kept aside and judged once – 19.2% passed '
            f'(always-same-digits 16.9%, chance 16%) ≈ 4 sets a day; 23 of 24 sets above chance. Sets 13 and 24 get an updated grid in the 👑 MAHARANI MID-DAY email '
            f'(today\'s earlier Maharani digits dropped: 24.0% → 27.2% and 22.2% → 29.1%, clean unseen days); the live tally scores that updated grid for them. Set 02 Sridevi leaves out yesterday\'s Sridevi Night digits (fair test 18.0% → 19.9%). '
            f'🤝 COMBO (OC 4x4 grid + GET16, about 28 numbers, they share only ~4): tested on 3 separate frozen stretches 31.2% / 32.4% / 32.9% '
            f'(chance about 27.5%; SUPREME-40\'s own top numbers of the same size 29.7% / 31.4% / 31.9%) ≈ 7 sets a day. Honest: a small edge, never a sure hit.</div>')
    css = (f'<style>.cd{{display:inline-block;vertical-align:top;width:150px;margin:0 6px 8px 0;padding:8px 7px 7px;background:#fff;border:1px solid #e3e7ef;border-radius:12px;box-shadow:0 1px 3px rgba(20,33,61,.08)}}'
           f'.n{{display:inline-block;background:{NAVY};color:{GOLD};font:bold 11px Arial,sans-serif;border-radius:6px;padding:2px 6px}}.nm{{font:bold 12px Arial,sans-serif;color:{INK}}}'
           f'.g{{border-collapse:separate;margin:auto}}.h{{width:27px;height:25px;text-align:center}}'
           f'.o,.k{{display:inline-block;width:22px;line-height:22px;border-radius:11px;font:bold 13px Arial,sans-serif}}.o{{background:{NAVY};color:#fff}}.k{{background:{GOLD};color:#2b1d00}}'
           f'.c{{width:27px;height:25px;text-align:center;background:{CREAM};border:2px solid #fff;border-radius:6px;font:bold 13px Consolas,Menlo,monospace;color:{INK}}}'
           f'.b{{border-color:#2e9e4f;background:#e7f6ec}}</style>')
    return css + f'<div style="max-width:760px;margin:auto">{head}{ystrip}{legend}<div>{cards}</div>{foot}</div>'

def oc44_send(DATE, dry=False):
    """🎯 OC 4x4 in its own small email (user 2026-12-19) - the GAPS email is already near Gmail's 102 KB clip."""
    import time
    T = json.load(open(f'day24/lists/{DATE}.json'))
    if not any((T.get(s) or {}).get('oc44') for s in d.SETS):
        print('OC 4x4: not in the lists file - no email')
        if not dry: d.alert([f'KK-OC4x4RGUN for {DATE} was NOT made (no OC 4x4 in the lists file) - check: python3 tools/oc44.py fill {DATE}'], DATE)   # never fail silently (2026-12-20)
        return
    prev = (datetime.date.fromisoformat(DATE) - datetime.timedelta(days=1)).isoformat()
    sec = oc44sec(T, DATE, prev); css, body = sec.split('</style>', 1)
    html = f'<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">{css}</style></head><body style="margin:0;background:#eef1f6"><div style="{F};background:#eef1f6;padding:8px">{body}</div></body></html>'
    text = '\n'.join(f'{"⭐ " if s in STRONG_OC6 else ""}Set {s} {d.NAMES.get(s, "")}: OPEN 4 {" ".join(map(str, T[s]["oc44"]["open"]))} x CLOSE 4 {" ".join(map(str, T[s]["oc44"]["close"]))}'
                     for s in d.SETS if (T.get(s) or {}).get('oc44'))
    subj = f'🎯 KK-OC4x4RGUN – OPEN 4 x CLOSE 4 – 24 sets – for {nice(DATE)}'
    print(subj, len(html.encode()), 'bytes')
    if dry: open(os.path.expanduser('~/.cache/oc44_preview.html'), 'w').write(html); return
    import oma_mail
    for t in range(3):
        try: oma_mail.send(subj, html, text); print('KK-OC4x4RGUN email sent'); return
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
