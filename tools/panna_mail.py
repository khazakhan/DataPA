"""🎴 KK-PANNA email (user 2026-12-20): sent right after KK-OC4x4RGUN.  Per set: each OPEN 4 digit with its 3 most common
pannas (12 open pannas) and each CLOSE 4 digit with its 3 (12 close pannas).  Tested on the newest 10% of the panel charts:
open (or close) panna inside its 12 = 8.8% (chance 5.45%).  Usage: python3 tools/panna_mail.py DATE [--dry]"""
import os, sys, json, datetime
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
DATE = sys.argv[1]; DRY = '--dry' in sys.argv
import importlib.util as _u
_sp = _u.spec_from_file_location('day24', 'tools/day24.py'); d = _u.module_from_spec(_sp); _a = sys.argv; sys.argv = ['x']; _sp.loader.exec_module(d); sys.argv = _a
import panna
NAVY, GOLD, INK, MUTE, CREAM = '#14213d', '#f4a300', '#1d2433', '#6b7280', '#fff8e7'
F = 'font-family:Arial,sans-serif'
nice = lambda x: datetime.date.fromisoformat(x).strftime('%a %d %b %Y')


def build():
    T = json.load(open(f'day24/lists/{DATE}.json'))
    have = [s for s in d.SETS if (T.get(s) or {}).get('oc44')]
    if not have: return None
    wd = datetime.date.fromisoformat(DATE).weekday(); off = set()
    for s in d.SETS:
        try:
            if wd in d.closed_weekdays(s): off.add(s)
        except Exception: pass
    def side(digs, cls):
        return ''.join(f'<tr><td class="h"><span class="{cls}">{x}</span></td><td class="p">{" ".join(panna.chip(q) for q in panna.top(x))}</td></tr>' for x in sorted(digs))
    def card(s):
        g = T[s]['oc44']; dm = ' style="opacity:.45"' if s in off else ''
        note = ('<div class="nt" style="background:#fbeaf3;color:#7a1f5c">👑 Maharani mid-day email has the UPDATED digits + pannas</div>' if s in ('13', '24') and s not in off else '')
        if g.get('adj') and s not in off:
            src, wv = g['adj'].split(':'); note += f'<div class="nt" style="background:#e8f1fb;color:#1f3b63">🌙 yesterday\'s {d.NAMES.get(src, src)} {wv} digits left out</div>'
        import set_marks as _sm
        return (f'<div class="cd"{dm}><div style="margin-bottom:5px"><span class="n">{s}</span> <span class="nm">{d.NAMES.get(s, "")}</span><br>{_sm.badge(s, "panna")}</div>'
                f'<div class="lb">OPEN PANNA</div><table cellpadding="0" cellspacing="0">{side(g["open"], "o")}</table>'
                f'<div class="lb" style="margin-top:5px">CLOSE PANNA</div><table cellpadding="0" cellspacing="0">{side(g["close"], "k")}</table>{note}</div>')
    cards = ''.join(card(s) for s in have if s not in off)
    if any(s in off for s in have):
        cards += f'<div style="margin:10px 0 8px;font:bold 12px Arial,sans-serif;color:{MUTE};letter-spacing:2px">OFF TODAY</div>' + ''.join(card(s) for s in have if s in off)
    key = ''.join(f'<td style="padding:3px 6px;text-align:center;border-right:1px solid #e3e7ef"><div style="font:bold 13px Arial;color:{NAVY}">{x}</div>'
                  f'<div style="font:11px Consolas,monospace;color:{INK}">{"<br>".join(panna.chip(q) for q in panna.top(x))}</div></td>' for x in range(10))
    css = (f'<style>.cd{{display:inline-block;vertical-align:top;width:150px;margin:0 6px 8px 0;padding:8px 7px 7px;background:#fff;border:1px solid #e3e7ef;border-radius:12px;box-shadow:0 1px 3px rgba(20,33,61,.08)}}'
           f'.n{{display:inline-block;background:{NAVY};color:{GOLD};font:bold 11px Arial,sans-serif;border-radius:6px;padding:2px 6px}}.nm{{font:bold 12px Arial,sans-serif;color:{INK}}}'
           f'.lb{{font:bold 9px Arial,sans-serif;color:{MUTE};letter-spacing:1.5px;margin:2px 0}}.h{{width:24px;height:22px}}'
           f'.o,.k{{display:inline-block;width:19px;line-height:19px;border-radius:10px;text-align:center;font:bold 12px Arial,sans-serif}}.o{{background:{NAVY};color:#fff}}.k{{background:{GOLD};color:#2b1d00}}'
           f'.p{{font:bold 12px Consolas,Menlo,monospace;color:{INK};background:{CREAM};border-radius:5px;padding:2px 5px;white-space:nowrap}}'
           f'.nt{{margin-top:6px;padding:4px 6px;border-radius:6px;font:bold 10px Arial,sans-serif}}</style>')
    head = (f'<div style="background:{NAVY};background-image:linear-gradient(135deg,#14213d 0%,#3a2a5f 100%);border-radius:14px;padding:16px 16px 12px">'
            f'<div style="font:bold 10px Arial,sans-serif;color:{GOLD};letter-spacing:2px">OPEN PANNA · CLOSE PANNA · 12 + 12 A SET</div>'
            f'<div style="font:bold 25px Georgia,serif;color:#fff;margin-top:4px">🎴 KK-PANNA</div>'
            f'<div style="font:14px Arial,sans-serif;color:#d6dbe6;margin-top:2px">{nice(DATE)} · built on the KK-OC4x4RGUN digits</div></div>')
    intro = (f'<div style="margin:12px 0 4px;font:12px/1.5 Arial,sans-serif;color:{INK}">For each OPEN 4 and CLOSE 4 digit of today\'s KK-OC4x4RGUN grid, its '
             f'<b>3 most common pannas</b> (from 105,794 pannas on all 24 panel charts). Tested on the newest 10%: the open panna falls inside its 12 about '
             f'<b>8.8%</b> of the time (chance 5.45%), the same for the close panna. Honest: past pannas did not predict the next one better than this list.</div>')
    try:
        PT = json.load(open('day24/panna_tally.json'))
        live = (f'<b>LIVE TALLY</b> (since {nice(PT["from"])}, checked {PT["scored"][:10]}): OPEN panna <b>{PT["open_hits"]} of {PT["n"]}</b> ({100*PT["open_hits"]/PT["n"]:.1f}%) · '
                f'CLOSE panna <b>{PT["close_hits"]} of {PT["n"]}</b> ({100*PT["close_hits"]/PT["n"]:.1f}%) · expected ~8.8%, chance 5.45%') if PT['n'] else ''
    except Exception: live = ''
    live = live or '<b>LIVE TALLY</b>: starts with the first weekly panel check (every Sunday)'
    intro += f'<div style="margin:4px 0 6px;padding:7px 10px;background:#fff;border-left:4px solid {GOLD};border-radius:6px;font:12px Arial,sans-serif;color:{INK}">{live}</div>'
    keyt = (f'<div style="margin:10px 0 12px;background:#fff;border:1px solid #e3e7ef;border-radius:10px;padding:6px;overflow:hidden">'
            + __import__('set_marks').legend('panna') + f'<div style="font:bold 10px Arial;color:{MUTE};letter-spacing:1.5px;margin:0 0 4px 4px">PANNA KEY – digit → its 3 most common pannas</div><div style="margin:0 0 5px 4px">' + panna.legend() + '</div>'
            f'<table cellpadding="0" cellspacing="0"><tr>{key}</tr></table></div>')
    body = f'<div style="max-width:760px;margin:auto">{head}{intro}{keyt}<div>{cards}</div></div>'
    html = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">{css}</head>'
            f'<body style="margin:0;background:#eef1f6"><div style="{F};background:#eef1f6;padding:8px">{body}</div></body></html>')
    text = '\n'.join(f'Set {s} {d.NAMES.get(s, "")}: OPEN ' + ' | '.join(f'{x}: {" ".join(panna.top(x))}' for x in sorted(T[s]['oc44']['open']))
                     + ' || CLOSE ' + ' | '.join(f'{x}: {" ".join(panna.top(x))}' for x in sorted(T[s]['oc44']['close'])) for s in have)
    return f'🎴 KK-PANNA – OPEN + CLOSE PANNA – 24 sets – for {nice(DATE)}', html, text


if __name__ == '__main__':
    r = build()
    if r is None: print('KK-PANNA: no OC 4x4 in the lists file - no email'); sys.exit()
    subj, html, text = r; print(subj, len(html.encode()), 'bytes')
    if DRY: open(os.path.expanduser('~/.cache/panna_preview.html'), 'w').write(html); sys.exit()
    import oma_mail
    for t in range(3):
        try: oma_mail.send(subj, html, text); print('KK-PANNA email sent'); break
        except Exception as e: print('KK-PANNA email failed', t + 1, e); __import__('time').sleep(20)
