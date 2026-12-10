"""MANGALPUSHPA + 1-24 LISTS – its own separate email (user 2026-12-10: "in the same sequence ... mangal and push separate mail,
also add to main email too").  For list day DATE: MANGALPUSHPA 3 charts (current 40s from spl/mangalpushpa.json) first, then the
24 sets in the user's sequence 01 Raja Rani Morning ... 24 Maharani Night, each as a card with its 40 numbers in 5 rows of 8.
Reads saved files only (no site fetch, no state change).  MANGALPUSHPA stays in the main email as well.
Usage: python3 tools/mp_seq_mail.py DATE [--dry]   (DATE = the day the lists are for)"""
import os, sys, json, datetime
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
import importlib.util as _u
_sp = _u.spec_from_file_location('day24', 'tools/day24.py'); d = _u.module_from_spec(_sp); _a = sys.argv; sys.argv = ['x']; _sp.loader.exec_module(d); sys.argv = _a
from sptd_mail import _grid, _badge, MP3
F = 'font-family:Arial,sans-serif'
nice = lambda x: datetime.date.fromisoformat(x).strftime('%a %d %b %Y')

def card(i, name, sub, res, l, head='#eef3fa'):
    return (f'<div style="display:inline-block;vertical-align:top;width:360px;margin:8px 10px 2px 0">'
            f'<table cellpadding="0" cellspacing="0" style="{F};width:100%;border:1px solid #cdd6e4;border-radius:8px;border-collapse:separate">'
            f'<tr><td style="background:{head};padding:8px 12px;border-radius:8px 8px 0 0"><b style="color:#1f3b63;font-size:15px">{i}. {name}</b>'
            f' <span style="color:#777;font-size:12px">· {sub}</span></td></tr>'
            f'<tr><td style="padding:6px 12px;font-size:13px;height:22px">{res}</td></tr>'
            f'<tr><td style="padding:2px 12px 10px"><div style="font:bold 15px/1.75 Consolas,Menlo,monospace;letter-spacing:2px;color:#1a1a1a;'
            f'background:#f7f9fc;padding:6px 10px;border-radius:6px">{_grid(l)}</div></td></tr></table></div>')

def sec(t): return f'<h2 style="margin:24px 0 6px;padding:8px 12px;background:#1f3b63;color:#fff;border-radius:6px;{F}">{t}</h2>'

def build(DATE):
    T = json.load(open(f'day24/lists/{DATE}.json'))
    st = json.load(open('spl/mangalpushpa.json')); L = st.get('log', [])
    mp = ''.join(card(i, n, f'tested {h}/150', f'list made after the {nice(st[c]["made"])} result', st[c]['list'], '#fdf3e1')
                 for i, (c, n, h) in enumerate(MP3, 1) if c in st)
    sets, np_, nr = '', 0, 0
    for s in d.SETS:
        r = T.get(s) or {}; v = r.get('result'); l = sorted(r.get('list', []))
        if v == '**': res = '<span style="background:#f0f0f0;color:#555;padding:3px 9px;border-radius:12px;font-weight:bold">closed today (**)</span>'
        elif v is None: res = f'<span style="color:#777">result not in yet</span>'
        else:
            ok = int(v) in l; np_ += ok; nr += 1; res = 'Result: ' + _badge(f"{int(v):02d} {'✅ PASS' if ok else '❌ miss'}")
        sets += card(s, d.NAMES.get(s, ''), f'after {r.get("after", "?")}', res, l)
    tally = f' – {np_} of {nr} passed so far' if nr else ''
    html = (f'<div style="{F};background:#fff8e1;border-left:5px solid #f0b400;padding:8px 12px;font-size:13px">'
            f'<b>Lists for {nice(DATE)}</b> – MANGALPUSHPA first, then Sets 01-24 in your sequence. Each card: 40 numbers in 5 rows of 8. '
            f'Never sure hits: SUPREME-40 tested about 44% per set, MANGALPUSHPA about 45-48% (chance 40%). '
            f'MANGALPUSHPA live so far {sum(x[3] for x in L)} of {len(L)}.</div>'
            + sec(f'🌼 MANGALPUSHPA – 3 charts – 40 numbers for {nice(DATE)}') + mp
            + sec(f'📋 SETS 01-24 (your sequence) – 24 charts – 40 numbers for {nice(DATE)}{tally}') + sets)
    text = f'MANGALPUSHPA + 1-24 lists for {DATE}\n' + '\n'.join(
        f'{n}: ' + ' '.join(f'{v:02d}' for v in st[c]['list']) for c, n, _ in MP3 if c in st) + '\n' + '\n'.join(
        f'{s} {d.NAMES.get(s, "")}: ' + ' '.join(f'{v:02d}' for v in sorted((T.get(s) or {}).get('list', []))) for s in d.SETS)
    return f'🌼 MANGALPUSHPA + 📋 SETS 01-24 – lists for {nice(DATE)}', html, text

if __name__ == '__main__':
    DATE = sys.argv[1]; subj, html, text = build(DATE)
    print(subj, len(html.encode()), 'bytes')
    if '--dry' in sys.argv:
        open(os.path.expanduser('~/.cache/mp_seq_preview.html'), 'w').write(html); sys.exit()
    import oma_mail; oma_mail.send(subj, html, text)
    print('MANGALPUSHPA + 1-24 email sent')
