"""mangalgames.com PANEL charts (user 2026-12-22, SHUBHODAYAM-MANGALAM panna): dated week rows Mon..Sun, each day 'open jodi close'
(*** ** *** = closed / not yet).  fetch(slug, idx) -> list of (date, open, jodi, close) saved to spl/charts/mgp_<slug>.json.
A record is kept only when the pannas are real (digits ascending, 0 counts as 10) and the jodi = their digit sums."""
import os, re, sys, json, datetime
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from sptd_fetch import get, text
MON = {m: i for i, m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(), 1)}


def ok(op, j, cp):
    k = lambda p: [10 if c == '0' else int(c) for c in p] == sorted(10 if c == '0' else int(c) for c in p)
    return k(op) and k(cp) and j == f'{sum(map(int, op)) % 10}{sum(map(int, cp)) % 10}'


def parse(h):
    b = text(h).split('Go to Bottom', 1)[-1].split('Go to Top', 1)[0]
    out, bad = [], 0
    for m in re.finditer(r'(\d{4}) (\w{3}) (\d{2}) to \w{3} \d{2} ((?:\S+ \S+ \S+ ?){7})', b):
        d0 = datetime.date(int(m.group(1)), MON[m.group(2)], int(m.group(3))); c = m.group(4).split()
        for k in range(7):
            op, j, cp = c[3 * k:3 * k + 3]
            if re.fullmatch(r'\d{3}', op) and re.fullmatch(r'\d\d', j) and re.fullmatch(r'\d{3}', cp):
                if ok(op, j, cp): out.append(((d0 + datetime.timedelta(days=k)).isoformat(), op, j, cp))
                else: bad += 1
    return out, bad


def fetch(slug, idx=None):
    idx = idx or get('https://mangalgames.com/')
    m = re.search(rf'href="/charts/main/{slug}-panel-chart/([^"]+)"', idx)
    if not m: raise RuntimeError('panel link not on the home page')
    R, bad = parse(get(f'https://mangalgames.com/charts/main/{slug}-panel-chart/{m.group(1)}'))
    if len(R) < 300: raise RuntimeError(f'panel too short ({len(R)})')
    json.dump({'records': R, 'bad': bad}, open(f'spl/charts/mgp_{slug}.json', 'w'))
    return R


if __name__ == '__main__':
    idx = get('https://mangalgames.com/')
    for s in sys.argv[1:]:
        try: R = fetch(s, idx); print(s, len(R), 'last', R[-1])
        except Exception as e: print(s, 'FAILED', e)
