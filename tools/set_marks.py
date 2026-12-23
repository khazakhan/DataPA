"""⭐ STRONG / ⚠️ WEAK badges for the 24 sets and MANGALPUSHPA (user 2026-12-23).  Numbers are FROZEN from fair held-out tests
(spl/set_marks.json, made by tools/set_marks_study.py; MANGALPUSHPA from spl/chart_pick_test.md).  Display only - lists unchanged.
kind: 'deep' (DEEP SUPREME-40, chance 40%), 'oc' (KK-OC4x4RGUN, chance 16%), 'panna' (KK-PANNA per side, chance 5.45%)."""
import os, json
_F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'spl', 'set_marks.json')
_D = None
LABEL = {'deep': '40', 'oc': 'OC', 'panna': 'panna'}
# MANGALPUSHPA (40 numbers, chance 40%): 150 tested, older / newer 75 - same rule as DEEP (STRONG = both halves 47%+)
MP = {'dp_mangal-day': ('STRONG', 52.0, 56.0, 48.0), 'mg_pushpa-day': ('', 50.0, 53.3, 46.7), 'dp_mangal-night': ('', 48.7, 54.7, 42.7)}


def get(s, kind):
    global _D
    try:
        if _D is None: _D = json.load(open(_F))['sets']
        r = _D[s]; return r.get(kind + '_mark', ''), 100 * r[kind][0]
    except Exception:
        return '', None


def _pill(m, rate, what):
    if rate is None: return ''
    txt = {'STRONG': '⭐ STRONG', 'WEAK': '⚠️ WEAK'}.get(m, '')
    col = {'STRONG': '#166534;background:#dcfce7', 'WEAK': '#9a3412;background:#ffedd5'}.get(m, '#555;background:#f1f1f1')
    return (f'<span style="display:inline-block;font:bold 10px Arial,sans-serif;color:{col};padding:1px 6px;border-radius:9px;white-space:nowrap">'
            f'{txt + " · " if txt else ""}{what} {rate:.0f}%</span>')


def badge(s, kind, compact=False):
    m, r = get(s, kind)
    if not compact: return _pill(m, r, LABEL[kind] + ' tested')
    if r is None: return ''                                   # small form for the size-limited MAIN email
    c = {'STRONG': '#166534', 'WEAK': '#9a3412'}.get(m, '#777'); t = {'STRONG': '⭐ STRONG ', 'WEAK': '⚠️ WEAK '}.get(m, '')
    return f'<span style="font-size:10px;color:{c}">{t}{r:.0f}%</span>' 


def mp_badge(chart):
    m, r, a, b = MP.get(chart, ('', None, 0, 0)); return _pill(m, r, '40 tested')


def text(s, kind):
    m, r = get(s, kind); return {'STRONG': '⭐', 'WEAK': '⚠️'}.get(m, '')


def legend(kind):
    ch = {'deep': '40%', 'oc': '16%', 'panna': '5.45%'}[kind]; st = {'deep': '47%', 'oc': '21%', 'panna': '9.5%'}[kind]
    return (f'<div style="font:11px Arial,sans-serif;color:#555;margin:4px 0">Set mark (fair test, each set predicted by a model that never saw it; chance {ch}): '
            f'<b style="color:#166534">⭐ STRONG</b> = {st}+ in BOTH halves of its history · <b style="color:#9a3412">⚠️ WEAK</b> = near chance · '
            f'grey = in between. A guide only - lists unchanged, never sure.</div>')
