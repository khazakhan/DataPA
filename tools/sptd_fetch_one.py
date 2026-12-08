"""Fetch one SPECIAL SET TARA DP chart by its file name (tr_<slug> or p2_<slug>) - used by sptd_mail.py."""
import re, os
from sptd_fetch import get, text, toks
def fetch(c):
    if c.startswith('tr_'):
        idx = get('https://www.tara567.com/charts/app')
        s = next(x for x in set(re.findall(r'href="/mrecords/([^"]+)-jodi-chart"', idx)) if x.replace('%20', '-') == c[3:])
        v = toks(text(get(f'https://www.tara567.com/mrecords/{s}-jodi-chart')).split('Go to Bottom', 1)[-1].split('Facebook', 1)[0])
    else:
        TBL = {'main-matka-day': 17, 'big-bazar': 36}
        for n in [TBL[c[3:]]] if c[3:] in TBL else range(1, 61):
            t = text(get(f'https://www.dpboss220patti.com/220patti-chart.php?tbl={n}')); m = re.search(r'Go To Bottom (.+?) CHART (.*?) Go To Top', t)
            if m and re.sub(r'[^a-z0-9]+', '-', m.group(1).strip().lower()).strip('-') == c[3:]: v = toks(m.group(2)); break
        else: raise RuntimeError('chart not found ' + c)
    if len(v) >= 100: open(f'spl/charts/{c}.txt', 'w').write('\n'.join(v) + '\n')
