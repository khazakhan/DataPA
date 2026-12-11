"""Fetch one SPECIAL SET TARA DP chart by its file name (tr_<slug> or p2_<slug>) - used by sptd_mail.py."""
import re, os, html as H
from sptd_fetch import get, text, toks
def dp_fallback(c):
    """Tara567 down: read the same game's dpboss chart (dpbossss.com / mirror dpbosse.mobi) and APPEND only the results after the
    point where our tr_ chart's latest 12 line up exactly once (old Tara history kept as is; no line-up = nothing taken)."""
    f = f'spl/charts/{c}.txt'; mine = [l.strip() for l in open(f) if l.strip()]
    d = fetch('dp_' + c[3:], save=False)
    while d and d[-1] == '**': d.pop()
    for L in (12, 8, 6):                        # shorter key only if the longer one fails (dpboss Andhra Day has one doubled 54)
        key = mine[-L:]; at = [i + L for i in range(len(d) - L + 1) if d[i:i + L] == key]
        if len(at) == 1: break
    else: raise RuntimeError(f'{c}: dpboss does not line up - not taken')
    if L < 12: print(c, f'lined up on the latest {L} only', flush=True)
    new = d[at[0]:]
    if new: open(f, 'w').write('\n'.join(mine + new) + '\n')
    print(c, 'from dpboss: +', ' '.join(new) or 'nothing new', flush=True); return mine + new
def fetch(c, save=True):
    if c.startswith('dp_'):                     # dpbossss jodi chart (same reader as spl_fetch.py)
        t = re.sub(r'<script.*?</script>|<style.*?</style>', '', get(f'https://dpbossss.com/jodi-chart-record/{c[3:]}.php'), flags=re.S | re.I); v = []
        for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', t, flags=re.S | re.I):
            cl = [H.unescape(re.sub(r'<[^>]+>', '', x)).strip() for x in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, flags=re.S | re.I)]
            v += [x if re.fullmatch(r'\d\d', x) else '**' for x in cl if re.fullmatch(r'\d\d|\*\*|\d\*|\*\d', x)]
    elif c.startswith('mg_'):                   # mangalgames.com
        uid = dict(re.findall(r'href="/charts/main/([^"]+)-jodi-chart/([^"]+)"', get('https://mangalgames.com/')))[c[3:]]
        v = toks(text(get(f'https://mangalgames.com/charts/main/{c[3:]}-jodi-chart/{uid}')).split('Go to Bottom', 1)[-1].split('Go to Top', 1)[0])
        while v and v[-1] == '**': v.pop()
    elif c.startswith('tr_'):
        try:
            idx = get('https://www.tara567.com/charts/app')
            s = next(x for x in set(re.findall(r'href="/mrecords/([^"]+)-jodi-chart"', idx)) if x.replace('%20', '-') == c[3:])
            v = toks(text(get(f'https://www.tara567.com/mrecords/{s}-jodi-chart')).split('Go to Bottom', 1)[-1].split('Facebook', 1)[0])
        except Exception as e:                  # user 2026-12-12: Kamal Night + 3 Andhra also on dpboss -> fall back there
            print('tara567 failed', c, e, '- using dpboss', flush=True); return dp_fallback(c)
    else:
        TBL = {'main-matka-day': 17, 'big-bazar': 36}
        for n in [TBL[c[3:]]] if c[3:] in TBL else range(1, 61):
            t = text(get(f'https://www.dpboss220patti.com/220patti-chart.php?tbl={n}')); m = re.search(r'Go To Bottom (.+?) CHART (.*?) Go To Top', t)
            if m and re.sub(r'[^a-z0-9]+', '-', m.group(1).strip().lower()).strip('-') == c[3:]: v = toks(m.group(2)); break
        else: raise RuntimeError('chart not found ' + c)
    if save and len(v) >= 100: open(f'spl/charts/{c}.txt', 'w').write('\n'.join(v) + '\n')
    return v
