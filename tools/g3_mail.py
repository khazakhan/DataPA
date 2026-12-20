"""🛡️ KK-G1G2G3 email (user 2026-12-20): three GET tables from ALL our lists, no number twice, 16 each = 48 numbers
(user: 'G1 G2 G3 each has 16' - above the usual 40 cap by the user's own choice, only for these tables):
G1-16 = GET ranks 1-16 (= GET16), G2-16 = ranks 17-32, G3-16 = ranks 33-48 (score = -SUPREME rank + 2 x list votes, tools/get16.py).
Pannas: open digits in the order they first appear in the G order -> G1 gets the first 4, G2 the next 4, G3 the last 2 (all 10 digits
once, no repeats); each digit with its 3 most common pannas (frozen tools/panna_freq.json); same for close.
Tested (3 frozen stretches 70-80 / 80-90 / newest 10%, models never saw them): G1 18.8/18.7/19.6%, G2 15.5/17.8/17.2%,
G3 17.1/16.3/16.8%, all 48 51.4/52.7/53.6%; panna in its digit's top 3 = 20.8% (chance 13.6%).
NOT 24 of 24: about 12 sets a day; all sets on one day essentially never.  Usage: python3 tools/g3_mail.py DATE [--dry]"""
import os, sys, json, glob, datetime
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
DATE = sys.argv[1]; DRY = '--dry' in sys.argv
import importlib.util as _u
_sp = _u.spec_from_file_location('day24', 'tools/day24.py'); d = _u.module_from_spec(_sp); _a = sys.argv; sys.argv = ['x']; _sp.loader.exec_module(d); sys.argv = _a
import panna
NAVY, GOLD, INK, MUTE = '#14213d', '#f4a300', '#1d2433', '#6b7280'
TAB = [('G1', 0, 16, '#1e8e3e'), ('G2', 16, 32, '#1d4ed8'), ('G3', 32, 48, '#7c3aed')]
DIG = {'G1': (0, 4), 'G2': (4, 8), 'G3': (8, 10)}
LIVE_FROM = '2026-12-21'
nice = lambda x: datetime.date.fromisoformat(x).strftime('%a %d %b %Y')


def digits(r, side):
    """all 10 digits in the order they first appear in the G order; any digit not in the 40 follows in the OC list order."""
    seen = []
    for x in r['g48']:
        g = x // 10 if side == 0 else x % 10
        if g not in seen: seen.append(g)
    for g in (r.get('oc') or {}).get('open' if side == 0 else 'close', list(range(10))):
        if g not in seen: seen.append(g)
    return seen


def tables(r):
    od, cd = digits(r, 0), digits(r, 1)
    out = {}
    for nm, a, b, _ in TAB:
        x, y = DIG[nm]
        out[nm] = {'jodi': r['g48'][a:b], 'open': od[x:y], 'close': cd[x:y]}
    return out


def tally():
    """live: passes per table from the LIVE_FROM lists on (jodi only; pannas in the weekly panna tally later)."""
    n = 0; h = {'G1': 0, 'G2': 0, 'G3': 0}; yday = None
    prev = (datetime.date.fromisoformat(DATE) - datetime.timedelta(days=1)).isoformat()
    for f in sorted(glob.glob('day24/lists/20??-??-??.json')):
        dd = os.path.basename(f)[:10]
        if dd >= DATE or dd < LIVE_FROM: continue
        P = json.load(open(f)); yh = []; yn = 0
        for s in d.SETS:
            r = P.get(s) or {}; v = r.get('result')
            if v in (None, '**') or not r.get('g48'): continue
            n += 1; yn += 1; v = int(v)
            for nm, a, b, _ in TAB:
                if v in r['g48'][a:b]: h[nm] += 1; yh.append((s, v, nm))
        if dd == prev: yday = (yh, yn)
    return n, h, yday


def build():
    T = json.load(open(f'day24/lists/{DATE}.json'))
    have = [s for s in d.SETS if (T.get(s) or {}).get('g48')]
    if not have: return None
    wd = datetime.date.fromisoformat(DATE).weekday(); off = set()
    for s in d.SETS:
        try:
            if wd in d.closed_weekdays(s): off.add(s)
        except Exception: pass
    pc = lambda q: q if panna.kind(q) == 'single' else f'<b class="{panna.kind(q)[0]}">{q}</b>'   # single = red (cell colour), double green, triple blue
    def pan(digs):
        return '<br>'.join(f'<span class="dg">{x}</span> {" ".join(pc(q) for q in panna.top(x))}' for x in digs)
    def card(s):
        G = tables(T[s]); dm = ' style="opacity:.45"' if s in off else ''
        head = ''.join(f'<th style="color:{c}">{nm}-{b - a}</th>' for nm, a, b, c in TAB)
        jod = ''.join(f'<td class="j">{" ".join(f"{x:02d}" for x in sorted(G[nm]["jodi"]))}</td>' for nm, *_ in TAB)
        opn = ''.join(f'<td class="p"><div class="lb">{nm}-OPEN PANNA</div>{pan(G[nm]["open"])}</td>' for nm, *_ in TAB)
        cls = ''.join(f'<td class="p"><div class="lb">{nm}-CLOSE PANNA</div>{pan(G[nm]["close"])}</td>' for nm, *_ in TAB)
        return (f'<div class="cd"{dm}><div style="margin-bottom:5px"><span class="n">{s}</span> <span class="nm">{d.NAMES.get(s, "")}</span></div>'
                f'<table class="t" cellpadding="0" cellspacing="0"><tr>{head}</tr><tr>{jod}</tr><tr>{opn}</tr><tr>{cls}</tr></table></div>')
    cards = ''.join(card(s) for s in have if s not in off)
    if any(s in off for s in have):
        cards += f'<div style="margin:10px 0 8px;font:bold 12px Arial,sans-serif;color:{MUTE};letter-spacing:2px">OFF TODAY</div>' + ''.join(card(s) for s in have if s in off)
    n, h, yday = tally()
    chip = lambda big, small, col=GOLD: (f'<div style="display:inline-block;vertical-align:top;margin:0 5px 6px 0;background:#22335a;border:1px solid #8a6a1e;border-radius:9px;padding:4px 7px;text-align:center;min-width:52px">'
                                         f'<div style="font:bold 15px Georgia,serif;color:{col}">{big}</div><div style="font:10px Arial,sans-serif;color:#d6dbe6">{small}</div></div>')
    if n: chips = ' '.join(chip(f'{h[nm]} of {n}', f'{nm} live') for nm, *_ in TAB) + ' ' + chip(f'{sum(h.values())} of {n}', 'all 48 live')
    else: chips = f'{chip("19.6%", "G1 tested")} {chip("17.2%", "G2 tested")} {chip("16.8%", "G3 tested")} {chip("53.6%", "all 48 tested")}'
    nrun = len([s for s in have if s not in off])
    head = (f'<div style="background:{NAVY};background-image:linear-gradient(135deg,#14213d 0%,#2d1f5e 100%);border-radius:14px;padding:16px 16px 10px">'
            f'<div style="font:bold 10px Arial,sans-serif;color:{GOLD};letter-spacing:2px">G1-16 · G2-16 · G3-16 · 48 NUMBERS · NO REPEATS</div>'
            f'<div style="font:bold 25px Georgia,serif;color:#fff;margin-top:4px">🛡️ KK-G1G2G3</div>'
            f'<div style="font:14px Arial,sans-serif;color:#d6dbe6;margin:2px 0 10px">{nice(DATE)} · {nrun} sets running today</div>{chips}</div>')
    ystrip = ''
    if yday:
        yh, yn = yday
        items = ' '.join(f'<span style="display:inline-block;background:#e7f6ec;border:1px solid #9bd3ae;color:#16653a;border-radius:20px;padding:3px 10px;margin:3px 4px 0 0;font:bold 12px Arial,sans-serif">Set {s} · {v:02d} · {nm}</span>' for s, v, nm in yh)
        ystrip = (f'<div style="margin:12px 0 0;padding:10px 14px;background:#f5fbf7;border-left:4px solid #2e9e4f;border-radius:8px;font:13px Arial,sans-serif;color:{INK}">'
                  f'<b>✅ Yesterday {len(yh)} of {yn} passed in G1-G3</b>' + (f'<div>{items}</div>' if items else '') + '</div>')
    legend = (f'<div style="margin:12px 0 6px;font:12px/1.5 Arial,sans-serif;color:{MUTE}">G1 = strongest 16, G2 = next 16, G3 = next 16 (no number twice, 48 in all). '
              f'Each panna line = a digit and its 3 most common pannas; G1 has 4 digits, G2 the next 4, G3 the last 2 (all 10 digits, none twice).<br>'
              f'{panna.legend()}</div>')
    foot = (f'<div style="margin-top:8px;padding:10px 14px;background:#f7f8fb;border-radius:8px;font:11px/1.5 Arial,sans-serif;color:{MUTE}">'
            f'How it was tested: 3 separate stretches of past days the models never saw (70-80%, 80-90%, newest 10%). G1-16 18.8 / 18.7 / 19.6%, '
            f'G2-16 15.5 / 17.8 / 17.2%, G3-16 17.1 / 16.3 / 16.8%, all 48 51.4 / 52.7 / 53.6% (chance 48%) ≈ 12 sets a day. '
            f'A panna is in its digit\'s 3 most common pannas 20.8% of the time (chance 13.6%). '
            f'Honest: NOT 24 of 24 – every set on the same day essentially never happens; a small edge, never a sure hit.</div>')
    css = (f'<style>.cd{{display:block;max-width:420px;margin:0 0 8px;padding:8px 7px 7px;background:#fff;border:1px solid #e3e7ef;border-radius:12px;box-shadow:0 1px 3px rgba(20,33,61,.08)}}'
           f'.n{{display:inline-block;background:{NAVY};color:{GOLD};font:bold 11px Arial,sans-serif;border-radius:6px;padding:2px 6px}}.nm{{font:bold 12px Arial,sans-serif;color:{INK}}}'
           f'.t{{width:100%;table-layout:fixed}}.t th{{font:bold 12px Arial,sans-serif;text-align:left;padding:2px 3px;border-bottom:2px solid #e3e7ef}}'
           f'.t td{{vertical-align:top;padding:3px 3px 4px;border-right:1px solid #eef0f4}}'
           f'.j{{font:bold 12px/1.55 Consolas,Menlo,monospace;color:{INK}}}.p{{font:11px/1.5 Consolas,Menlo,monospace;color:{panna.COLOUR["single"]}}}'
           f'.lb{{font:bold 9px Arial,sans-serif;color:{MUTE};margin:2px 0 1px}}.dg{{display:inline-block;width:14px;background:{NAVY};color:#fff;border-radius:7px;text-align:center;font:bold 10px Arial}}'
           f'b.d{{color:{panna.COLOUR["double"]}}}b.t{{color:{panna.COLOUR["triple"]}}}</style>')
    html = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">{css}</head>'
            f'<body style="margin:0;background:#eef1f6"><div style="font-family:Arial,sans-serif;background:#eef1f6;padding:8px"><div style="max-width:760px;margin:auto">'
            f'{head}{ystrip}{legend}<div>{cards}</div>{foot}</div></div></body></html>')
    text = '\n'.join(f'Set {s} {d.NAMES.get(s, "")}: ' + ' | '.join(f'{nm}: {" ".join(f"{x:02d}" for x in sorted(tables(T[s])[nm]["jodi"]))}' for nm, *_ in TAB) for s in have)
    return html, text


def main():
    b = build()
    if b is None:
        print('KK-G1G2G3: no G tables in the lists file - no email')
        if not DRY: d.alert([f'KK-G1G2G3 for {DATE} was NOT made (no g48 in the lists file) - check: python3 tools/day24.py get16 {DATE}'], DATE)
        return
    html, text = b; subj = f'🛡️ KK-G1G2G3 – G1-16 · G2-16 · G3-16 + pannas – 24 sets – for {nice(DATE)}'
    print(subj, len(html.encode()), 'bytes')
    if DRY: open(os.path.expanduser('~/.cache/g3_preview.html'), 'w').write(html); return
    import oma_mail, time
    for t in range(3):
        try: oma_mail.send(subj, html, text); print('KK-G1G2G3 email sent'); return
        except Exception as e: print('KK-G1G2G3 email failed', t + 1, e); time.sleep(20)


if __name__ == '__main__': main()
