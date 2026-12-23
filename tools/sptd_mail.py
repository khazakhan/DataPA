"""SPECIAL SET TARA DP TOP 3 + Tara Andhra Morning/Day/Night (user 2026-12-08 asked to add them) (user 2026-12-08: 'only add top 3 to mail'): 40 numbers for the 3 charts with the most model
hits in the fair size-40 test (spl/sptd_test40.md, last 150 results held out).  Honest: their 150-round rates were 50-53%,
but 'best chart' picks fell back to ~41% on unseen rounds (chance 40%), so they are shown as the best tested, never as sure.
section(DAY) -> (subject bit, html, text): fetches the 3 charts, scores the list made last time, makes the next 40.
Usage: python3 tools/sptd_mail.py DAY  (prints the text)"""
import os, sys, re, json, pickle, datetime, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from spl_model import feats, load
TOP3 = [('p2_main-matka-day', 'DP220 Main Matka Day', 79), ('tr_kamal-night', 'Tara567 Kamal Night', 76), ('p2_big-bazar', 'DP220 Big Bazar', 75),
        ('tr_andhra-morning', 'Tara567 Andhra Morning', 63), ('tr_andhra-day', 'Tara567 Andhra Day', 65), ('tr_andhra-night', 'Tara567 Andhra Night', 68)]  # Andhra 3: user request 2026-12-08
STATE = 'spl/sptd_top3.json'
def refresh(charts=TOP3):
    import sptd_fetch_one
    for c, *_ in charts:
        try: sptd_fetch_one.fetch(c)
        except Exception as e: print('sptd fetch failed', c, e)
INTRO = ('3 best charts from the fair size-40 test (50-53% over 150 held-out rounds). '
         'Honest level: best-chart picks fell back to about 41% on unseen rounds (chance 40%) — not sure hits. ')
def section(DAY, charts=TOP3, STATE=STATE, tag='TARA DP', intro=INTRO, title='SPECIAL SET TARA DP TOP 3 + ANDHRA 3 (size 40; tested ~41% on unseen rounds, chance 40%'):
    TOP3 = charts
    try: refresh(charts)
    except Exception as e: print('sptd fetch failed:', e)
    st = json.load(open(STATE)) if os.path.exists(STATE) else {}
    m = pickle.load(open('spl/sptd_model.pkl', 'rb')); rows = []; hit = tot = 0
    dn = datetime.date.fromisoformat(DAY).strftime('%a %d %b %Y')   # user 2026-12-10: every column shows its date
    for c, name, h150 in TOP3:
        seq = load(f'spl/charts/{c}.txt'); old = st.get(c); res = ''
        if old and len(seq) > old['n']:
            r = seq[old['n']]; ok = r in old['list']; hit += ok; tot += 1; res = f"{r:02d} {'✅ PASS' if ok else '❌ miss'}"
            st.setdefault('log', []).append([DAY, c, r, int(ok)])
        if not old or len(seq) > old['n']:
            X = None
            for _, X in feats(seq): pass
            st[c] = {'n': len(seq), 'list': sorted(int(v) for v in np.argsort(-m.predict_proba(X)[:, 1])[:40]), 'made': DAY}
        rows.append((name, h150, res or f'no new result on {dn} (site not updated / closed)', st[c]['list']))
    if not os.environ.get('SPTD_DRY'): json.dump(st, open(STATE, 'w'), indent=0)   # test builds (--dry) never use up a result
    L = st.get('log', []); lh = sum(x[3] for x in L)
    live = f'live so far {lh} of {len(L)}' if L else 'live tally starts with the next results'
    subj = f'{tag} {hit} of {tot}' if tot else ''
    nx = (datetime.date.fromisoformat(DAY) + datetime.timedelta(days=1)).strftime('%a %d %b %Y')
    html = cards(rows, dn, nx, intro + live + '.', tag)
    text = f'{title}; {live})\n' + '\n'.join(
        f'  {n:24s} test {h}/150 | result of {dn}: {r} | next 40 for {nx}: {" ".join(f"{v:02d}" for v in l)}' for n, h, r, l in rows)
    return subj, html, text
def _grid(l):                     # user 2026-12-10: 40 numbers set horizontally, 5 neat rows of 8
    return '<br>'.join(' '.join(f'{v:02d}' for v in l[i:i + 8]) for i in range(0, len(l), 8))
def _badge(r):
    if 'PASS' in r: c, bg = '#0a6b2b', '#d9f5e1'
    elif 'miss' in r: c, bg = '#9b1c1c', '#fde2e2'
    else: c, bg, r = '#6b6b6b', '#f0f0f0', '⏳ no new result (site not updated / closed)'
    return f'<span style="background:{bg};color:{c};padding:3px 9px;border-radius:12px;font-weight:bold;white-space:nowrap">{r}</span>'
def _mpb(n, tag):
    """⭐ / ⚠️ mark on the MANGALPUSHPA cards only (user 2026-12-23)."""
    if 'MANGALPUSHPA' not in str(tag): return ''
    c = {nm: ch for ch, nm, _ in MP3}.get(n)
    try: import set_marks; return set_marks.mp_badge(c) if c else ''
    except Exception: return ''


def cards(rows, dn, nx, intro, tag):
    """Beautiful card layout (user 2026-12-10): count strip, one card per chart, 40 numbers as a 5 x 8 grid."""
    F = 'font-family:Arial,sans-serif'
    np_ = sum('PASS' in r for _, _, r, _ in rows); nm = sum('miss' in r for _, _, r, _ in rows); nw = len(rows) - np_ - nm
    out = (f'<p style="{F};font-size:13px;color:#444;margin:4px 0 8px">{intro}</p>'
           f'<table cellpadding="0" cellspacing="6" style="{F};font-size:13px;margin-bottom:6px"><tr>'
           + ''.join(f'<td style="background:{bg};color:{fg};padding:6px 12px;border-radius:6px"><b style="font-size:16px">{n}</b> {t}</td>'
                     for n, t, bg, fg in ((len(rows), 'charts', '#1f3b63', '#fff'), (np_, '✅ PASS', '#d9f5e1', '#0a6b2b'),
                                          (nm, '❌ miss', '#fde2e2', '#9b1c1c'), (nw, '⏳ no new result', '#f0f0f0', '#555')))
           + f'</tr></table><p style="{F};font-size:12px;color:#555;margin:0 0 4px">Result day: <b>{dn}</b> &nbsp;·&nbsp; New 40 numbers for: <b>{nx}</b> (or the chart\'s next open day)</p>')
    for i, (n, h, r, l) in enumerate(rows, 1):
        out += (f'<div style="display:inline-block;vertical-align:top;width:360px;margin:8px 10px 2px 0">'
                f'<table cellpadding="0" cellspacing="0" style="{F};width:100%;border:1px solid #cdd6e4;border-radius:8px;border-collapse:separate">'
                f'<tr><td style="background:#eef3fa;padding:8px 12px;border-radius:8px 8px 0 0"><b style="color:#1f3b63;font-size:15px">{i}. {n}</b>'
                f' <span style="color:#777;font-size:12px">· tested {h}/150</span> {_mpb(n, tag)}</td></tr>'
                f'<tr><td style="padding:6px 12px;font-size:13px;height:34px">Result of {dn}:<br>{_badge(r)}</td></tr>'
                f'<tr><td style="padding:2px 12px 10px"><div style="font-size:11px;color:#777;margin-bottom:3px">NEXT 40 – for {nx}</div>'
                f'<div style="font:bold 15px/1.75 Consolas,Menlo,monospace;letter-spacing:2px;color:#1a1a1a;background:#f7f9fc;padding:6px 10px;border-radius:6px">{_grid(l)}</div></td></tr></table></div>')
    return out
MP3 = [('dp_mangal-day', 'Mangal Day', 78), ('mg_pushpa-day', 'Pushpa Day (mangalgames)', 75), ('dp_mangal-night', 'Mangal Night', 73)]
MP_INTRO = ('MANGALPUSHPA (user 2026-12-08: only these 3): best 3 of 15 mangalgames + Mangal + Mahadevi charts in the fair test (tools/chart_pick_test.py, '
            'last 150 held out: 52.0 / 50.0 / 48.7%). Chosen on the older 75 they held 45.8% on the unseen newer 75 (chance 40%) — expect about 45-48%, not sure hits. ')
def mangalpushpa(DAY):
    return section(DAY, MP3, 'spl/mangalpushpa.json', 'MANGALPUSHPA', MP_INTRO, 'MANGALPUSHPA (size 40; expect about 45-48%, chance 40%')
if __name__ == '__main__':
    if 'mp' in sys.argv: print(mangalpushpa(sys.argv[1] if len(sys.argv) > 2 else datetime.date.today().isoformat())[2]); sys.exit()
    print(section(sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().isoformat())[2])
