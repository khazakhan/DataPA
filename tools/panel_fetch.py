"""PANNA study data (user 2026-12-20 'work seriously on open panna and close panna'): one download per panel page, saved,
then parsed into day records (week start date, weekday, open panna, jodi, close panna).  A page is used only when its jodi
sequence lines up with our DAY-24 chart (last 30 results in order, like the email line-up rule).
Usage: python3 tools/panel_fetch.py fetch [SET ...]   -> spl/panel/raw/setNN.html (skips sets already saved; --force refetches)
       python3 tools/panel_fetch.py parse              -> spl/panel/setNN.json + line-up report"""
import os, re, sys, json, time, datetime, html as H, urllib.request
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
RAW = 'spl/panel/raw'; OUTD = 'spl/panel'
DP = 'https://dpbossss.com/panel-chart-record/{}.php'
SK = 'https://sattamatkaji.bet/panna/{}-chart-record.php'
SLUG = {'02': 'sridevi', '04': 'maharani', '05': 'time-bazar', '06': 'madhur-day', '08': 'milan-day', '09': 'rajdhani-day', '11': 'supreme-day',
        '12': 'kalyan', '13': 'maharani-day', '14': 'sridevi-night', '15': 'madhur-night', '18': 'night-time-bazar', '19': 'milan-night',
        '20': 'rajdhani-night', '21': 'kalyan-night', '23': 'main-bazar', '24': 'maharani-night'}
CAND = {s: [DP.format(v)] for s, v in SLUG.items()}
MR = 'https://madhurresult.live/panna/{}-chart-record.php'   # 2026-12-26: sattamatkaji.bet dropped 07/10/16 (404)
CAND.update({'07': [MR.format('raja-rani-day'), SK.format('raja-rani-day')], '10': [MR.format('star-day'), SK.format('star-day')], '16': [MR.format('star-night'), SK.format('star-night')],
             '01': [SK.format('raja-rani-morning'), DP.format('raja-rani-morning')], '03': [SK.format('star-morning'), DP.format('star-morning')],
             '17': [SK.format('supreme-night'), DP.format('supreme-night')], '22': [SK.format('raja-rani-night'), DP.format('raja-rani-night')]})
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36',
      'Accept': 'text/html,application/xhtml+xml', 'Accept-Language': 'en-US,en;q=0.9'}


def fetch(sets, force=False):
    os.makedirs(RAW, exist_ok=True)
    for s in sets:
        f = f'{RAW}/set{s}.html'
        if os.path.exists(f) and not force: print(s, 'saved already'); continue
        for url in CAND[s]:
            try:
                time.sleep(2)
                r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60); t = r.read().decode('utf-8', 'ignore')
                recs = parse_html(t)
                if len(recs) < 200: print(s, url, 'too few panel days', len(recs)); continue
                open(f, 'w').write(t); json.dump({'url': url, 'final': r.geturl(), 'got': datetime.datetime.now().isoformat()}, open(f'{RAW}/set{s}.json', 'w'))
                print(s, 'saved', url, len(recs), 'days'); break
            except Exception as e: print(s, url, 'failed', e)


def parse_html(t):
    """-> list of (week_start 'YYYY-MM-DD', weekday 0-6, open panna str|None, jodi str|None, close panna str|None)."""
    t = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S | re.I); out = []
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', t, flags=re.S | re.I):
        c = [H.unescape(re.sub(r'<[^>]+>', ' ', v)) for v in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, flags=re.S | re.I)]
        if not c: continue
        m = re.search(r'(\d\d)[/-](\d\d)[/-](\d{4})', c[0])
        if not m: continue
        ws = f'{m.group(3)}-{m.group(2)}-{m.group(1)}'
        cells = [x.split() for x in c[1:]]
        k = 0; day = 0
        while k + 2 < len(cells) and day < 7:
            op, jd, cp = cells[k], cells[k + 1], cells[k + 2]
            pj = lambda x: ''.join(x) if len(x) == 3 and all(re.fullmatch(r'\d', y) for y in x) else (x[0] if len(x) == 1 and re.fullmatch(r'\d{3}', x[0]) else None)
            j = jd[0] if jd and re.fullmatch(r'\d\d', jd[0]) else None
            out.append((ws, day, pj(op), j, pj(cp))); k += 3; day += 1
    return out


def ank(p): return sum(int(x) for x in p) % 10


def parse():
    import importlib.util as u
    sp = u.spec_from_file_location('day24', 'tools/day24.py'); d = u.module_from_spec(sp); a = sys.argv; sys.argv = ['x']; sp.loader.exec_module(d); sys.argv = a
    rep = []
    for s in d.SETS:
        f = f'{RAW}/set{s}.html'
        if not os.path.exists(f): rep.append((s, 'no page')); continue
        recs = parse_html(open(f).read())
        good = [r for r in recs if r[2] and r[3] and r[4]]
        bad = sum(1 for r in good if f'{ank(r[2])}{ank(r[4])}' != r[3])
        ours = d.results(s)[-30:]; js = [r[3] for r in recs if r[3]]
        lined = any(js[i:i + 30] == ours for i in range(len(js) - 29)) if len(ours) == 30 else False
        tail = next((i for i in range(len(js) - 29, -1, -1) if js[i:i + 30] == ours), None)
        json.dump({'set': s, 'records': recs, 'lined_up': lined, 'lineup_end': None if tail is None else tail + 30, 'n_jodi': len(js)},
                  open(f'{OUTD}/set{s}.json', 'w'))
        rep.append((s, f'{len(good)} full panel days, ank mismatches {bad}, lines up with our chart: {"YES" if lined else "NO"}'
                       + (f' (ends {len(js) - tail - 30} results after our last)' if tail is not None else '')))
    for s, m in rep: print(s, d.NAMES.get(s, ''), '-', m)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'fetch': fetch([x for x in a[1:] if x.isdigit()] or sorted(CAND), force='--force' in a)
    elif a[0] == 'parse': parse()
