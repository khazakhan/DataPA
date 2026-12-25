"""MAHARANI MID-DAY UPDATE (user 2026-12-11 'yes pal set up the Maharani mid-day update email').
Same-day family rule (tools/sameday_sup40_test.py, spl/sameday_sup40_test.md): later Maharani sets avoid the digits of the
earlier same-day Maharani results.  SUPREME-40 order with numbers sharing a digit pushed down (w chosen on older years):
LAST YEAR Set 13 Maharani Day 49.14% -> 54.86%, Set 24 Maharani Night 51.57% -> 54.42%.  Never sure hits.
Runs at 14:40 15:10 15:40 16:10 16:40 and 19:20 19:30 19:40 19:50 20:20 20:50 21:15 21:45 (day24-maharani.timer; Maharani Day jodi is out ~7:15 PM - the open half e.g. "140-5" is NOT the result);
one site visit per run, and none once that set's list is mailed:
  * Maharani (04) result out  -> new Set 13 list (avoid 04's digits) emailed before Maharani Day opens (5:10 PM)
  * Maharani Day (13) result out -> new Set 24 list (avoid 13's + 04's digits) emailed before Maharani Night opens (10:10 PM)
Reads the sites only (never writes results into the day's lists; the 1 AM run scores as usual).  State: day24/maharani_mid.json
Usage: python3 tools/maharani_mid.py [DAY] [--dry]"""
import os, sys, json, datetime, contextlib, io
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
import importlib.util as _u
_sp = _u.spec_from_file_location('day24', 'tools/day24.py'); d = _u.module_from_spec(_sp); _a = sys.argv; sys.argv = ['x']; _sp.loader.exec_module(d); sys.argv = _a
DAY = next((a for a in sys.argv[1:] if a[:2] == '20'), datetime.date.today().isoformat()); DRY = '--dry' in sys.argv
SF = 'day24/maharani_mid.json'; F = 'font-family:Arial,sans-serif'
nice = lambda x: datetime.date.fromisoformat(x).strftime('%a %d %b %Y')
SUPL = lambda x: 'SUPREME-40 (DEEP)' if str(x) >= '2026-12-14' else 'SUPREME-40'   # user 2026-12-14: label the DEEP lists in every email
EARLIER = {'13': ['04'], '24': ['13', '04']}

def mid_list(rank100, earlier_vals):
    """SUPREME order; numbers sharing a digit with any earlier same-day Maharani result go after all the others (w = 100)."""
    dig = {x for v in earlier_vals for x in (v // 10, v % 10)}
    keep = [n for n in rank100 if n // 10 not in dig and n % 10 not in dig]
    rest = [n for n in rank100 if n // 10 in dig or n % 10 in dig]
    return (keep + rest)[:40]

def panel_today(s, T):
    """user 2026-12-24: the jodi chart page can lag hours behind (23 + 24 Dec Maharani Day); then read TODAY's row on the dpboss
    panel chart. Used ONLY if (1) the row's date is DAY, (2) open panna, jodi and close panna are all posted and valid (never a
    half '367-6'), (3) the 12 results before it on that page = our latest 12 (line-up, like every other read)."""
    import urllib.request, panel_fetch as pf
    if s not in pf.SLUG: return None
    try:
        h = urllib.request.urlopen(urllib.request.Request(pf.DP.format(pf.SLUG[s]), headers=pf.UA), timeout=60).read().decode('utf-8', 'ignore')
        rec = pf.parse_html(h)
    except Exception as e: print(f'Set {s}: panel chart not read ({e})'); return None
    day = lambda r: (datetime.date.fromisoformat(r[0]) + datetime.timedelta(days=r[1])).isoformat()
    today = [r for r in rec if day(r) == DAY]
    if len(today) != 1: return None
    _, _, op, j, cp = today[0]
    if not (op and j and cp and d._ank_ok(op, j, cp)): return None
    before = [r[3] for r in rec if day(r) < DAY and r[3]]
    mine = d.results(s)[:T[s]['n_results']]
    if before[-12:] != mine[-12:]: print(f'Set {s}: panel chart does not line up with our history - not taken'); return None
    print(f'Set {s}: jodi chart not updated yet - panel chart row {DAY} shows {op}-{j}-{cp} (lined up, taken)')
    return j

def result_of(s, T, st):
    """today's result of set s: saved state, the day's lists file, or the site (only after its close time)."""
    if st.get(s) is not None: return st[s]
    if T[s].get('result') is not None: return T[s]['result']
    old = d.SITE_SETS; d.SITE_SETS = {s: old[s]}; d.ONE_READ = True   # one visit per page (user 2026-12-12)
    d.NO_CLOSE_WAIT = {s}                                            # user 2026-12-15: read as soon as the site posts it
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf): got = d.site_update(DAY)
    except Exception as e: print('site read failed', s, e); got = {}
    finally: d.SITE_SETS = old
    w = [l for l in buf.getvalue().splitlines() if '⚠️' in l]          # 2026-12-12: site warnings were hidden -> 11 Dec Set 24 mail missed
    if w: print('\n'.join(w)); open('day24/maharani_mid_problem.txt', 'a').write(f'{datetime.datetime.now():%Y-%m-%d %H:%M} ' + ' | '.join(w) + '\n')
    v = got.get(s)
    if v is None: v = panel_today(s, T)                              # user 2026-12-24: jodi page late -> panel row
    close = next((o['close'] for o in json.load(open('day24/app_order.json')) if o['set'] == s), None)
    if v == '**' and close and datetime.datetime.now() < datetime.datetime.strptime(f'{DAY} {close}', '%Y-%m-%d %I:%M %p'):
        print(f'Set {s}: site shows ** / half result before its close time - treated as not out yet'); return None
    return v

def tally():
    """live record of every earlier mid-day list once its day is scored: mid list v the 1 AM SUPREME-40 list."""
    A = json.load(open(SF)) if os.path.exists(SF) else {}; m = o = n = 0
    for day, st in A.items():
        lf = f'{d.LI}/{day}.json'
        if day >= DAY or not os.path.exists(lf): continue
        T = json.load(open(lf))
        for s in ('13', '24'):
            v = T[s].get('result')
            if f'list{s}' not in st or v in (None, '**'): continue
            n += 1; m += int(v) in st[f'list{s}']; o += int(v) in T[s]['list']
    return m, o, n

OC_MID = {}

def ocrec(s):
    """live record of the UPDATED grid v the 1 AM grid for set s (user 2026-12-20 gap check)."""
    A = json.load(open(SF)) if os.path.exists(SF) else {}; u = o = n = 0
    for day, st in A.items():
        g = st.get(f'oc44_{s}'); f = f'{d.LI}/{day}.json'
        if not g or day >= DAY or not os.path.exists(f): continue
        r = (json.load(open(f)).get(s) or {}); v = r.get('result')
        if v in (None, '**') or not r.get('oc44'): continue
        v = int(v); n += 1; u += v // 10 in g['open'] and v % 10 in g['close']; o += v in r['oc44']['grid']
    return f'Live so far: UPDATED <b>{u} of {n}</b>, 1 AM grid {o} of {n}.' if n else 'Live record starts with today.'

def mail(s, new, old, earlier, T):
    name = d.NAMES[s]; added = sorted(set(new) - set(old)); dropped = sorted(set(old) - set(new))
    cell = lambda v: f'<span style="background:#c8f0d2;color:#0b5d1e;border-radius:4px;padding:0 2px">{v:02d}</span>' if v in added else f'{v:02d}'
    oldc = lambda v: f'<span style="background:#ffe28a;color:#5a4500;border-radius:4px;padding:0 2px">{v:02d}</span>' if v in dropped else f'{v:02d}'
    so = sorted(new); grid = '<br>'.join(' '.join(cell(v) for v in so[i:i + 8]) for i in range(0, 40, 8))
    oo = sorted(old); ogrid = '<br>'.join(' '.join(oldc(v) for v in oo[i:i + 8]) for i in range(0, 40, 8))
    box = lambda head, sub, body, bg, bd: (f'<div style="display:inline-block;vertical-align:top;width:380px;margin:0 12px 10px 0;border:2px solid {bd};border-radius:8px;{F}">'
            f'<div style="background:{bg};padding:8px 12px;border-radius:6px 6px 0 0"><b style="color:#1f3b63;font-size:15px">{head}</b>'
            f' <span style="color:#555;font-size:12px">{sub}</span></div>'
            f'<div style="font:bold 15px/1.75 Consolas,Menlo,monospace;letter-spacing:2px;padding:8px 12px">{body}</div></div>')
    m, o, n = tally(); ev = ', '.join(f'{d.NAMES[e]} <b>{v:02d}</b>' for e, v in earlier)
    html = (f'<div style="{F};background:#fff8e1;border-left:5px solid #f0b400;padding:8px 12px;font-size:13px">'
            f'<b>Use the OLD box (the 1 AM {SUPL(DAY)} list) for Set {s} {name} today ({nice(DAY)})</b> – live it leads the mid-day list ({o} v {m} of {n}). The NEW box is shown for comparison only. Today\'s earlier result(s): {ev}. '
            f'Same-day rule: the later Maharani set tends to avoid those digits, so numbers sharing them are moved out. '
            f'Last year\'s fair test liked the NEW list (Maharani Day 49.1% → 54.9%, Night 51.6% → 54.4%), but live it has not held, so the OLD list is used (user 2026-12-18). Not sure hits.</div>'
            f'<h2 style="margin:20px 0 6px;padding:8px 12px;background:#7a1f5c;color:#fff;border-radius:6px;{F}">👑 MAHARANI MID-DAY – Set {s} {name} – USE OLD 40 (1 AM list) for {nice(DAY)}</h2>'
            + box(f'✅ OLD 40 – 1 AM list – USE THIS · {s}. {name}', f'· after {T[s]["after"]} · yellow = {len(dropped)} only in this list', ogrid, '#d9f5e0', '#2e9e4f')
            + box(f'NEW 40 – mid-day (comparison only) · {s}. {name}', f'· after {T[s]["after"]} · green = {len(added)} added', grid, '#eeeeee', '#999999') +
            f'<p style="{F};font-size:13px">Both boxes in ascending order. Use the OLD box. <span style="background:#c8f0d2;color:#0b5d1e;padding:0 4px;border-radius:4px">Green</span> = added in the NEW list · '
            f'<span style="background:#ffe28a;color:#5a4500;padding:0 4px;border-radius:4px">Yellow</span> = only in the OLD list (the NEW list took them out). The other {40 - len(added)} numbers are in both.</p>'
            f'<p style="{F};font-size:12px;color:#555">Live record of the mid-day lists so far: <b>{m} of {n}</b> passed (the 1 AM lists on the same rounds: {o} of {n}).</p>')
    g = T[s].get('oc44'); OC_MID.clear()
    if g:   # 🎯 OC 4x4 same-day update (user 2026-12-20): drop the digits of today's earlier Maharani results.
        ed = {x for _, v in earlier for x in divmod(v, 10)}
        uo = [x for x in g['open_all'] if x not in ed][:4]; uc = [x for x in g['close_all'] if x not in ed][:4]; OC_MID.update(open=uo, close=uc)
        def ocg(op, cl, hl):   # same navy/gold look as the KK-OC4x4RGUN email (user 2026-12-20)
            op, cl = sorted(op), sorted(cl)
            pill = lambda x, bg, fg: f'<td style="width:30px;height:28px;text-align:center"><span style="display:inline-block;width:24px;line-height:24px;border-radius:12px;background:{bg};color:{fg};font:bold 14px Arial,sans-serif">{x}</span></td>'
            hd = ''.join(pill(u, '#f4a300', '#2b1d00') for u in cl)
            bd = ''.join(f'<tr>{pill(t, "#14213d", "#ffffff")}' + ''.join(f'<td style="width:30px;height:28px;text-align:center;background:{hl};border:2px solid #fff;border-radius:6px;font:bold 14px Consolas,Menlo,monospace;color:#1d2433">{t}{u}</td>' for u in cl) + '</tr>' for t in op)
            return f'<table cellpadding="0" cellspacing="0" style="border-collapse:separate;margin-top:4px"><tr><td></td>{hd}</tr>{bd}</table>'
        import panna as P_
        pan = (f'<p style="{F};font-size:13px;margin:6px 0"><b>🎴 KK-PANNA for the UPDATED digits</b> (3 most common pannas each):<br>OPEN: '
               + ' · '.join(f'<b>{x}</b> {" ".join(P_.chip(q) for q in P_.top(x))}' for x in sorted(uo)) + '<br>CLOSE: ' + ' · '.join(f'<b>{x}</b> {" ".join(P_.chip(q) for q in P_.top(x))}' for x in sorted(uc)) + '<br>' + P_.legend() + '</p>')
        html += (f'<h2 style="margin:20px 0 6px;padding:10px 14px;background:#14213d;color:#f4a300;border-radius:10px;font-size:17px;{F}">🎯 KK-OC4x4RGUN – Set {s} {name} – USE THE UPDATED GRID for {nice(DAY)}</h2>'
                 f'<p style="{F};font-size:13px;margin:2px 0">Today\'s earlier Maharani digits <b>{" ".join(map(str, sorted(ed)))}</b> are dropped and the next best digits move in. '
                 f'Fair test (unseen part of the chart): Maharani Day 24.0% → <b>27.2%</b>, Maharani Night 22.2% → <b>29.1%</b> (chance 16%). Not sure hits. {ocrec(s)}</p>'
                 f'<div style="display:inline-block;vertical-align:top;margin:6px 10px 6px 0;padding:10px 12px;background:#fff;border:2px solid #2e9e4f;border-radius:12px;{F}"><b style="color:#2e9e4f">✅ UPDATED – USE THIS</b>{ocg(uo, uc, "#e8f7ec")}</div>'
                 f'<div style="display:inline-block;vertical-align:top;margin:6px 10px 6px 0;padding:10px 12px;background:#fff;border:1px solid #d5d9e2;border-radius:12px;opacity:.6;{F}"><b style="color:#6b7280">1 AM grid (comparison)</b>{ocg(g["open"], g["close"], "#f2f2f2")}</div>')
    if g: html += pan
    text = f'Set {s} {name} NEW 40 for {DAY}: ' + ' '.join(f'{v:02d}' for v in so) + f'\nchanged in: {added}\nout: {dropped}'
    subj = f'👑 MAHARANI MID-DAY – Set {s} {name} – use the OLD 1 AM list (NEW shown for comparison)' + (' + 🎯 KK-OC4x4RGUN update' if OC_MID else '') + f' – {nice(DAY)}'
    if DRY: open(os.path.expanduser(f'~/.cache/maharani_mid_{s}.html'), 'w').write(html); print(subj); print(text); return True
    import oma_mail; oma_mail.send(subj, html, text); print('MAHARANI MID-DAY email sent', s); return True

def ready(s, T, st):
    """user 2026-12-15: before a Set 13/24 mail - its list must sit on the chart's latest result (the 'after' confirmed) and last
    night's data check must have passed (no day24/held_* file).  Otherwise no mail, one warning."""
    have = d.results(s); prev = (datetime.date.fromisoformat(DAY) - datetime.timedelta(days=1)).isoformat()
    bad = []
    if T[s]['n_results'] != len(have) or f"{int(T[s]['after']):02d}" != have[-1]:
        bad.append(f"Set {s} {d.NAMES[s]}: list made after {T[s]['after']} but the chart's latest result is {have[-1]} - list not confirmed")
    if os.path.exists(f'{d.D}/held_{prev}'): bad.append(f'last night\'s data check for {prev} did not pass (day24/held_{prev})')
    if bad:
        print('NOT mailed:', ' | '.join(bad))
        if not st.get(f'warn{s}') and not DRY:
            d.alert([f'MAHARANI MID-DAY Set {s} list NOT sent - data not confirmed:'] + bad, DAY); st[f'warn{s}'] = datetime.datetime.now().isoformat()
        return False
    return True

def net_ready(tries=12):
    """2026-12-12: run right after wake-up had no internet yet (name resolution failed) -> Set 24 mail missed.  Wait up to 3 minutes
    for DNS before the ONE site visit (a DNS check is not a visit)."""
    import socket, time
    for t in range(tries):
        try: socket.getaddrinfo('dpbossss.com', 443); return True
        except OSError: time.sleep(15)
    print('no internet after 3 minutes - no site visit'); return False

def main():
    if not net_ready(): return
    lf = f'{d.LI}/{DAY}.json'
    if not os.path.exists(lf): print('no lists for', DAY); return
    T = json.load(open(lf)); A = json.load(open(SF)) if os.path.exists(SF) else {}; st = A.setdefault(DAY, {})
    for s in ('13', '24'):
        if st.get(f'sent{s}') or 'rank100' not in T[s]: continue
        vals = []
        for e in EARLIER[s]:
            v = result_of(e, T, st)
            if v is None: break                                   # earlier result not out yet
            st[e] = v
            if v != '**': vals.append((e, int(v)))
        else:
            if not vals: st[f'sent{s}'] = 'no earlier result today (closed) - 1 AM list stays'; continue
            if not ready(s, T, st): continue
            new = mid_list(T[s]['rank100'], [v for _, v in vals])
            print(f"Set {s}: checked - list after {T[s]['after']} = chart latest; earlier result(s) {vals} read where our history lines up")
            if mail(s, new, T[s]['list'], vals, T) and not DRY:
                st[f'list{s}'] = new; st[f'sent{s}'] = datetime.datetime.now().isoformat()
                if OC_MID: st[f'oc44_{s}'] = dict(OC_MID)
            continue
        print(f'Set {s}: waiting for', [e for e in EARLIER[s] if st.get(e) is None])
    if not DRY: json.dump(A, open(SF, 'w'), indent=1)

if __name__ == '__main__':
    print(f'===== {datetime.datetime.now():%Y-%m-%d %H:%M} maharani_mid {DAY}'); main()
