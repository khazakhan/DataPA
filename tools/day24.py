"""DAY-24 TRACKER (user 2026-12-02): the university's measure - how many of the 24 sets pass each day with SUPREME-40.
Charts: day24/charts/setNN.txt (own copies, started from holdout_sets/setNN_live.txt or setNN.txt; the originals are never changed).
  python3 tools/day24.py status                      last 3 results of every set + whether today's lists exist
  python3 tools/day24.py add NN r1 r2 ...            catch-up: append missed results to set NN (no scoring)
  python3 tools/day24.py make [DAY]                  SUPREME-40 list (40 numbers, live model) for the NEXT result of every set
  python3 tools/day24.py score DAY "01=23 02=45 ..." score that day's results v that day's lists, append them, update the
                                                      tracker (day24/tracker.md), then make the lists for the next day
A set passes when its result is one of its 40 numbers.  Target: 18+ of 24 a day.  Chance with 40 numbers: 9.6 a day."""
import sys, os, json, re, glob, shutil, subprocess, tempfile, datetime, collections, contextlib, io
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'tools')
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from supreme10 import top40, feats, efeats
import pickle, numpy as np
_TA = None
def topA(raw, pool, o, c, rate, n=40):
    global _TA
    raw = list(raw)
    while raw and raw[-1] is None: raw.pop()
    if _TA is None: _TA = pickle.load(open('tools/teamA_model.pkl', 'rb'))
    h = [v for v in raw if v is not None]; F = np.hstack([feats(h, pool, o, c, rate), efeats(raw, len(raw))])
    p = _TA['A'].predict_proba(F)[:, 1] / _TA['ma'] + np.mean([m.predict_proba(F)[:, 1] for m in _TA['C']], 0) / _TA['mc']
    return [int(v) for v in np.argsort(-p, kind='stable')[:n]]
D = 'day24'; CH = f'{D}/charts'; LI = f'{D}/lists'; os.makedirs(CH, exist_ok=True); os.makedirs(LI, exist_ok=True)
SETS = [f'{k:02d}' for k in range(1, 25)]
# EXTRA charts (user 2026-12-03): Team A is their main list; the site's jodi chart is the record, read each time
EXTRA = {'X1': ('Mahadevi Night', 'mahadevi-night'), 'X2': ('Super King Night', 'super-king-night'), 'X3': ('Super King', 'super-king'),
         'X4': ('Milan Bazar Morning', 'milan-bazar-morning'), 'X5': ('Meena Bazar', 'meena-bazar'), 'X6': ('Milan Bazar Day', 'milan-bazar-day'),
         'X7': ('Gama Morning', 'gama-morning')}
SITE = 'https://dpbossss.com/jodi-chart-record/{}.php'; XD = f'{D}/extra'; os.makedirs(XD, exist_ok=True)
# Sets 1-24 that are on dpbossss.com (matched 2026-12-03): their results are read from the site; the user sends the other 7
SITE_SETS = {'02': 'sridevi', '04': 'maharani', '05': 'time-bazar', '06': 'madhur-day', '08': 'milan-day', '09': 'rajdhani-day',
             '11': 'supreme-day', '12': 'kalyan', '13': 'maharani-day', '14': 'sridevi-night', '15': 'madhur-night',
             '18': 'night-time-bazar', '19': 'milan-night', '20': 'rajdhani-night', '21': 'kalyan-night', '23': 'main-bazar',
             '24': 'maharani-night',
             # from sattamatkajodi.com (user 2026-12-03, matched by numbers)
             '01': 'https://sattamatkajodi.com/record/raja-rani-morning-chart.php', '03': 'https://sattamatkajodi.com/record/star-morning-chart.php',
             '17': 'https://sattamatkajodi.com/supreme-night-chart.php',
             # from madhurresult.live panel charts (sattamatkaji.bet dropped these 3 pages 2026-12-25 -> 404; back on madhurresult, lined up) (result = the middle cell; user 2026-12-03)
             '07': 'https://madhurresult.live/panna/raja-rani-day-chart-record.php', '10': 'https://madhurresult.live/panna/star-day-chart-record.php',
             '16': 'https://madhurresult.live/panna/star-night-chart-record.php',
             # from sattamatka.email (user 2026-12-03); one old cell differs (week 4 back: ours 42, site 40), latest 23 identical
             '22': 'https://sattamatka.email/record/rajarani-night-jodi-chart'}
# Names checked against the sites by numbers (2026-12-03): 19 sets match every result; 01 07 22 match 354-370 of the latest 400
# (old copy typos); 03 matched the latest 73 only. 2026-12-03 all 7 differing sets rebuilt from their sites: all 24 identical.
NAMES = {'01': 'Raja Rani Morning', '02': 'Sridevi', '03': 'Star Morning', '04': 'Maharani', '05': 'Time Bazar', '06': 'Madhur Day',
         '07': 'Raja Rani Day', '08': 'Milan Day', '09': 'Rajdhani Day', '10': 'Star Day', '11': 'Supreme Day', '12': 'Kalyan',
         '13': 'Maharani Day', '14': 'Sridevi Night', '15': 'Madhur Night', '16': 'Star Night', '17': 'Supreme Night',
         '18': 'Night Time Bazar', '19': 'Milan Night', '20': 'Rajdhani Night', '21': 'Kalyan Night', '22': 'Raja Rani Night',
         '23': 'Main Bazar', '24': 'Maharani Night'}
# BACKUP pages (2026-12-03, latest results checked identical): tried when the main site refuses / sends a wrong page / does not line up
BACKUP = {'02': 'https://sattamatkajodi.com/record/sridevi-satta-jodi-chart.php', '04': 'https://madhurresult.live/panna/maharani-chart-record.php',   # 2026-12-30: sattamatkaji 404 + dpboss Maharani pages stale -> madhurresult (lined up)
          '13': 'https://madhurresult.live/panna/maharani-day-chart-record.php', '24': 'https://madhurresult.live/panna/maharani-night-chart-record.php',
          '05': 'https://sattamatkajodi.com/record/time-bazar-chart.php', '06': 'https://sattamatkajodi.com/madhur-day-chart.php',
          '08': 'https://sattamatkajodi.com/record/milan-day-chart.php', '09': 'https://sattamatkajodi.com/record/rajdhani-day-chart.php',
          '11': 'https://sattamatkajodi.com/supreme-day-chart.php', '12': 'https://sattamatkajodi.com/record/kalyan-chart.php',
          '14': 'https://sattamatkajodi.com/record/sridevi-night-chart.php', '15': 'https://sattamatkajodi.com/madhur-night-chart.php',
          '19': 'https://sattamatkajodi.com/record/milan-night-chart.php', '20': 'https://sattamatkajodi.com/record/rajdhani-night-chart.php',
          '21': 'https://sattamatkajodi.com/record/kalyan-night-chart.php', '23': 'https://sattamatkajodi.com/main-bazar-chart.php'}
# 2026-12-12: dpbossss.com now redirects every chart to the same page on dpbosse.mobi (Set 13/24 mid-day mail missed 11 Dec).
# A redirect is accepted ONLY to the same path on a known mirror; the 12-latest-results line-up check still guards every read.
# mirrors: tools/dpcache.py accepts any dpboss* host for the same page (dpbosse.mobi, dpbosss.media, dpbossme.com ...)
def same_page(url, got):
    import dpcache                                                  # any dpboss* mirror, same page path (user 2026-12-12: dpbossme.com too)
    return dpcache.same_page(url, got)
import sys as _s; _s.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
REDIRECTS = {}     # url -> where it redirected this run (user 2026-12-15)
ONE_READ = False   # True (Maharani mid-day): each page once, no second try (user 2026-12-12)
def site_rows(slug):
    import urllib.request, html as H
    import time
    url = slug if slug.startswith('http') else SITE.format(slug)
    import dpcache; t = dpcache.cached(url)                         # one visit per dpboss page per email run (user 2026-12-12)
    for attempt in range(0 if t else (1 if ONE_READ else 2)):                                        # one retry after a refusal / network hiccup, then give up
        try:
            time.sleep(1.0)                                         # be gentle with the sites
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36',
                                                       'Accept': 'text/html,application/xhtml+xml', 'Accept-Language': 'en-US,en;q=0.9'})
            resp = urllib.request.urlopen(req, timeout=60)
            if not same_page(url, resp.geturl()):                   # redirect = site moved (or blocked). User 2026-12-15: follow it, but its
                REDIRECTS[url] = resp.geturl()                      # numbers are used only if our latest 12 results line up on it exactly
                print(f'note: {url} redirected to {resp.geturl()} - its data is used only if it lines up with our chart')
                t = resp.read().decode('utf-8', 'ignore'); break    # (every reader checks the line-up; not cached as the old page)
            t = resp.read().decode('utf-8', 'ignore'); dpcache.store(url, t); break
        except Exception:
            if attempt or ONE_READ: raise
            time.sleep(20)
    t = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S | re.I); R = []
    OV = json.load(open(f'{D}/site_overrides.json')).get(url, {}) if os.path.exists(f'{D}/site_overrides.json') else {}
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', t, flags=re.S | re.I):
        c = [H.unescape(re.sub(r'<[^>]+>', '', v)).strip() for v in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, flags=re.S | re.I)]
        m = re.match(r'(\d\d)/(\d\d)/(\d{4})\s*to\s*\d', c[0], re.I) if c and '/panna/' in url else None
        if m:                                                           # user 2026-12-15: panel chart = date | open panna | JODI | close panna per day;
            d0 = datetime.date(int(m[3]), int(m[2]), int(m[1])); c = []  # a day not posted shows a single '*' - read by position, never shift days
            cells = [' '.join(x.split()) for x in [H.unescape(re.sub(r'<[^>]+>', '', v)).strip() for v in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, flags=re.S | re.I)][1:]]
            for k in range(min(7, len(cells) // 3 + (1 if len(cells) % 3 >= 2 else 0))):
                j = cells[3 * k + 1] if 3 * k + 1 < len(cells) else ''
                dk = (d0 + datetime.timedelta(days=k)).isoformat()
                if re.fullmatch(r'\d\d', j): c.append(j)
                elif dk in OV: c.append(OV[dk]); print(f'note: {url} shows "{j}" for {dk}; using {OV[dk]} read there earlier (site_overrides.json)')
                elif re.fullmatch(r'\*{1,2}|\d\*|\*\d', j): c.append(None)  # '*' = not posted: closed only if a later day has a number (fixed below)
            if c: R.append(c)
            continue
        c = [v if re.fullmatch(r'\d\d', v) else '**' for v in c if re.fullmatch(r'\d\d|\*\*|\d\*|\*\d', v)]
        if c: R.append(c)
    while R and (not R[-1] or R[-1][-1] is None):                     # trailing not-posted cells = results still to come, never '**'
        R[-1] = R[-1][:-1] if R[-1] else R[-1]
        if not R[-1]: R.pop()
    R = [[v if v is not None else '**' for v in r] for r in R]
    if sum(len(r) for r in R) < 300: raise RuntimeError(f'{slug}: site page did not look like a chart')
    return R
NO_CLOSE_WAIT = set()   # user 2026-12-15: Maharani mid-day reads 04/13 as soon as the site posts (app close time is later than the result)
def site_update(day):
    """For the SITE_SETS still waiting on DAY: take the next site result after the list's history, if the site lines up."""
    T = json.load(open(f'{LI}/{day}.json')); got = {}
    closes = {}
    try:
        for o in json.load(open(f'{D}/app_order.json')):
            if o.get('close'): closes[o['set']] = datetime.datetime.strptime(f"{day} {o['close']}", '%Y-%m-%d %I:%M %p')
    except Exception: pass
    lf = f'{D}/last_fetch.json'; last = json.load(open(lf)) if os.path.exists(lf) else {}; now = datetime.datetime.now()
    for s, slug in SITE_SETS.items():
        r = T[s]
        if r.get('result') is not None: continue
        if s in closes and now < closes[s] and s not in NO_CLOSE_WAIT: continue   # its game has not closed yet today (Maharani mid-day may look earlier)
        if s in last and (now - datetime.datetime.fromisoformat(last[s])).total_seconds() < 15 * 60: continue   # at most every 15 min
        last[s] = now.isoformat(); json.dump(last, open(lf, 'w'))
        mine = results(s)[:r['n_results']]; key = mine[-12:]; why = []; nxt = None
        srcs = (([BACKUP[s]] if s in BACKUP else []) + [slug]) if ONE_READ else (([BACKUP[s]] * 2 + [slug] * 2) if s in BACKUP else [slug] * 3)
        for src in srcs:   # backup first (spares dpbossss); re-read a page that serves another chart
            try: cells = [v for row in site_rows(src) for v in row]
            except Exception as e: why.append(f'{src.split("/")[-1]}: {e}'); continue
            pos = [i for i, v in enumerate(cells) if re.fullmatch(r'\d\d', v)]; site = [cells[i] for i in pos]
            at = [i + 12 for i in range(len(site) - 11) if site[i:i + 12] == key]   # where our latest 12 sit on this page
            if len(at) != 1: why.append(f'{src.split("/")[-1]}: latest results found {len(at)} times'); continue
            c = pos[at[0] - 1] + 1; why = []; nxt = ''                              # this page lines up (one good read is enough)
            # a closed day (**) already taken for an EARLIER day after this same history must not be taken again
            # (bug 07-09 Dec 2026: sattamatkajodi's Sunday ** for Time Bazar / Milan Day was re-used as Mon, Tue, Wed)
            taken = 0
            for pf in sorted(glob.glob(f'{LI}/20??-??-??.json')):
                if os.path.basename(pf)[:10] >= day: continue
                try: pr = json.load(open(pf)).get(s, {})
                except Exception: continue
                taken += pr.get('n_results') == r['n_results'] and pr.get('result') == '**'
            while taken and c < len(cells) and cells[c] == '**': c += 1; taken -= 1
            if c >= len(cells): break                                               # nothing new yet
            v = cells[c]
            if v == '**' and not any(re.fullmatch(r'\d\d', x) for x in cells[c + 1:]): break   # trailing ** = maybe pending
            nxt = v; break
        if why: print(f'set {s}: ⚠️ site not read / not lined up - not taken ({"; ".join(why)})'); continue
        if not nxt: continue
        got[s] = nxt                                                          # a result, or ** = closed that day
    return got
def fetch_extra(x):
    """Download the site's jodi chart for extra chart x and save it as day24/extra/<x>.txt (site = record)."""
    R = site_rows(EXTRA[x][1])
    f = f'{XD}/{x}.txt'; old = results(x) if os.path.exists(f) else []
    new = [v for r in R for v in r if re.fullmatch(r'\d\d', v)]
    if len(old) >= 12:                                                   # user 2026-12-15: never replace a chart with another site's numbers
        k = old[-12:]; at = [i for i in range(len(new) - 11) if new[i:i + 12] == k]
        if len(at) != 1: raise RuntimeError(f'site page does not line up with our chart (latest 12 found {len(at)} times) - not used')
    open(f'{XD}/{x}.txt', 'w').write('\n'.join('    '.join(r) for r in R) + '\n')
def chart(s):
    if s in EXTRA: return f'{XD}/{s}.txt'
    f = f'{CH}/set{s}.txt'
    if not os.path.exists(f):
        src = f'holdout_sets/set{s}_live.txt' if os.path.exists(f'holdout_sets/set{s}_live.txt') else f'holdout_sets/set{s}.txt'
        shutil.copy(src, f)
    return f
def rows(s): return [l.split() for l in open(chart(s)) if l.strip()]
def results(s): return [t for r in rows(s) for t in r if re.fullmatch(r'\d\d', t)]
def append(s, vals):
    R = rows(s); w = collections.Counter(len(r) for r in R).most_common(1)[0][0]
    for v in vals:
        v = f'{int(v):02d}' if str(v).isdigit() else '**'
        if R and len(R[-1]) < w: R[-1].append(v)
        else: R.append([v])
    open(chart(s), 'w').write('\n'.join('    '.join(r) for r in R) + '\n')
def sync(s, text):
    """Pasted last rows of set s: keep only the results after what is saved; report overlap / a gap."""
    new = [t if re.fullmatch(r'\d\d', t) else '**' for t in text.split() if re.fullmatch(r'\d{1,2}|\*\*|xx|\d\*|\*\d', t)]
    new = [f'{int(t):02d}' if t.isdigit() else '**' for t in new]
    old = [t for r in rows(s) for t in r]
    while old and old[-1] == '**': old.pop()
    best = 0
    for k in range(min(len(new), len(old)), 0, -1):          # longest end of the saved chart = start of the paste
        if old[-k:] == new[:k]: best = k; break
    if 0 < best < 3 and len(new) >= 3:
        return f'set {s}: ⚠️ only {best} cell(s) match the saved end ({" ".join(old[-7:])}) - too weak to be sure; nothing added'
    add = new[best:]
    if best == 0:
        inside = any(old[i:i + len(new)] == new for i in range(len(old) - len(new) + 1))
        if inside: return f'set {s}: these rows are already saved - nothing added'
        return f'set {s}: ⚠️ NO OVERLAP with the saved end ({" ".join(old[-7:])}) - results may be MISSING in between; nothing added'
    if not add: return f'set {s}: already up to date (ends {" ".join(old[-3:])}) - nothing added'
    append(s, add)
    return f'set {s}: matched {best} saved cells, added {len([a for a in add if a != "**"])} new results: {" ".join(add)}  -> now ends {" ".join(results(s)[-3:])}'
def page_inputs(s):
    toks = [t for r in rows(s) for t in r]
    while toks and not re.fullmatch(r'\d\d', toks[-1]): toks.pop()
    fd, f = tempfile.mkstemp(suffix='.txt'); os.close(fd); jf = f + '.json'
    open(f, 'w').write('\n'.join('    '.join(toks[i:i + 7]) for i in range(0, len(toks), 7)) + '\nEND\n'); open(jf, 'w').write('{}')
    env = dict(os.environ, CHAT_PAGE_OFF='1', COLUMNS='230', RRR3_DUMP2=jf)
    try:
        subprocess.run([sys.executable, 'DataProcessing.py'], stdin=open(f), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env, timeout=1800)
        d = json.load(open(jf)); oc = d.get('oc_final2') or {}
        raw = [int(t) if re.fullmatch(r'\d\d', t) else None for t in toks]
        a = (d['vote40'], oc['open'], oc['close'], d['rep_rate'])
        return s, (top40(raw, *a, n=100), topA(raw, *a, n=100), {'open': list(oc['open']), 'close': list(oc['close']), 'pool': [int(x) for x in d['vote40']], 'rate': float(d['rep_rate'])})   # pool/rate: GET16 (user 2026-12-11)   # full 1-100 order; the list = first 40; OPEN/CLOSE orders for FFF/GAPS (user 2026-12-11)
    finally:
        for x in (f, jf):
            if os.path.exists(x): os.remove(x)
def oc_fill(day):
    """GAPS-SUPREME-40 (user 2026-12-11): add the OPEN/CLOSE orders to an existing lists file made before they were saved.
    Re-runs the page for every set; only sets whose history and SUPREME-40 list match the saved ones get the orders."""
    L = json.load(open(f'{LI}/{day}.json'))
    with ThreadPoolExecutor(4) as ex: R = dict(ex.map(page_inputs, SETS))
    for s_ in SETS:
        ok = L[s_].get('n_results') == len(results(s_)) and R[s_][0][:40] == L[s_]['list']
        if ok: L[s_]['oc'] = R[s_][2]
        print(s_, 'orders added' if ok else 'NOT matched - skipped')
    json.dump(L, open(f'{LI}/{day}.json', 'w'), indent=0)
    subprocess.run(['git', 'checkout', '--', 'rrr_records'], stderr=subprocess.DEVNULL)
MAILS_OFF = {'g3'}   # user 2026-12-20: 'KK-G1G2G3 and KK-OC4x4 stop mail', later same evening 'switch on oc4x4' -> only KK-G1G2G3 off. Remove a key to switch a mail back on.
def get16_fill(day):
    """ROBUST GET16 + BULLET (user 2026-12-11, tools/get16.py): 16 numbers per set from all lists, saved as 'get16' (best first)
    with each number's list votes; only for sets whose saved history matches the chart now."""
    from get16 import get16
    L = json.load(open(f'{LI}/{day}.json')); done = 0
    for s_ in SETS:
        r = L[s_]
        if not (r.get('oc') or {}).get('pool') or 'rank100' not in r or r.get('n_results') != len(results(s_)): continue
        toks = [t for rr in rows(s_) for t in rr]
        while toks and not re.fullmatch(r'\d\d', toks[-1]): toks.pop()
        raw = [int(t) if re.fullmatch(r'\d\d', t) else None for t in toks]
        top, votes = get16(raw, r['oc'], r['rank100']); r['get16'] = top; r['get16_votes'] = [votes[x] for x in top]; r['gun4'] = get16.gun4; r['g48'] = get16.order48; done += 1
    json.dump(L, open(f'{LI}/{day}.json', 'w'), indent=0); print(f'GET16 made for {done} of 24 sets ({day})')
def freq40(s, n=None):
    """MOST-FREQUENT-40 (user 2026-12-06): the 40 numbers drawn most often in set s's results so far (first n) - the plain yardstick
    SUPREME-40 and Team A must beat (all-history test: 41.27% v 40% random)."""
    h = [int(v) for v in results(s)[:n]]
    return [int(v) for v in np.argsort(-np.bincount(h, minlength=100), kind='stable')[:40]]
def old_fill(day):
    """2026-12-13: DEEP SUPREME-40 went live; the OLD model's list is kept as 'listOld' (same inputs) for a live side-by-side count."""
    import supreme10 as s10
    T = json.load(open(f'{LI}/{day}.json')); M = pickle.load(open('tools/supreme40_model_old.pkl', 'rb'))
    for s in SETS:
        r = T[s]; oc = r.get('oc')
        if not oc: continue
        raw, c = [], 0
        for t in (t for row in rows(s) for t in row):
            if c == r['n_results']: break
            raw.append(int(t) if re.fullmatch(r'\d\d', t) else None); c += bool(re.fullmatch(r'\d\d', t))
        keep = s10._M40; s10._M40 = M
        try: r['listOld'] = s10.top40(raw, oc['pool'], oc['open'], oc['close'], oc['rate'], n=40)
        finally: s10._M40 = keep
    json.dump(T, open(f'{LI}/{day}.json', 'w'), indent=0)
def make(day):
    with ThreadPoolExecutor(4) as ex: L = dict(ex.map(page_inputs, SETS))
    out = {s: {'after': results(s)[-1], 'n_results': len(results(s)), 'list': L[s][0][:40], 'listA': L[s][1][:40], 'rank100': L[s][0], 'rankA100': L[s][1], 'listF': freq40(s), 'oc': L[s][2]} for s in SETS}
    out['_made_at'] = datetime.datetime.now().strftime('%d %b %Y %H:%M')
    json.dump(out, open(f'{LI}/{day}.json', 'w'), indent=0)
    try: get16_fill(day)
    except Exception as e: print('GET16 not made:', e); alert([f'GET16 list for {day} NOT made ({str(e)[:120]})'], day)
    try: subprocess.run([sys.executable, 'tools/oc44.py', 'fill', day], check=True)   # 🎯 OC 4x4 (user 2026-12-19)
    except Exception as e: print('OC 4x4 not made:', e); alert([f'🎯 KK-OC4x4RGUN grid for {day} NOT made ({str(e)[:120]}) - main email still goes; KK-OC4x4RGUN / KK-PANNA will wait'], day)
    try: old_fill(day)
    except Exception as e: print('old SUPREME-40 list not made:', e)
    make_extra(day)
    subprocess.run(['git', 'checkout', '--', 'rrr_records'], stderr=subprocess.DEVNULL)
    print(f'## SUPREME-40 lists for day {day} (next result of each set)\n\n| Set | after | 40 numbers (ascending) |\n|---|---|---|')
    for s in SETS: print(f"| {s} | {out[s]['after']} | {' '.join(f'{v:02d}' for v in sorted(out[s]['list']))} |")
def score(day, txt, quiet=False):
    """Record results for DAY (one set, some sets or all 24 in sequence); updates the table and the tally.
    The next day's lists are made once all 24 sets of DAY have a result."""
    L = json.load(open(f'{LI}/{day}.json'))
    got = {f'{int(k):02d}': v for k, v in re.findall(r'(?:set\s*)?(\d{1,2})\s*[=:]\s*(\d{1,2}|\*\*)', txt, re.I)}
    if not got and txt.strip() in ('', 'site'): got = {}
    elif not got:
        seq = re.findall(r'\d{1,2}|\*\*', txt)
        if len(seq) != 24: sys.exit(f'need "NN=result" pairs or 24 results in order (Set 01 ... Set 24), got {len(seq)}')
        got = dict(zip(SETS, seq))
    for s, v in site_update(day).items():
        if s not in got: got[s] = v; print(f'set {s}: {v} read from the site ({SITE_SETS[s].split("/")[-1].replace(".php", "")})')
        elif got[s] != '**' and v != '**' and int(got[s]) != int(v): print(f'set {s}: ⚠️ you sent {got[s]}, the site shows {v} - yours used')
    for s, v in got.items():
        v = v if v == '**' else f'{int(v):02d}'
        r = L[s]
        if r.get('known'):                                        # already in the chart (set a day ahead)
            if v != f"{int(r['result']):02d}": print(f'set {s}: today already has {r["result"]} (in the chart) - {v} ignored')
            continue
        if r.get('result') is not None:
            if r['result'] != v: print(f'set {s}: already recorded {r["result"]} - {v} ignored (fix by hand if needed)')
            continue
        have = results(s)
        if len(have) > r['n_results']:                               # the chart already holds a result after the list's history
            if v != '**' and have[r['n_results']] != v: print(f'set {s}: ⚠️ chart already has {have[r["n_results"]]} there, you sent {v} - not changed'); continue
            r['result'] = have[r['n_results']] if v != '**' else v; continue
        r['result'] = v; append(s, [v])
    json.dump(L, open(f'{LI}/{day}.json', 'w'), indent=0)
    tally()
    if not quiet: show(day)
    if all(L[s].get('result') is not None for s in SETS):
        nxt = (datetime.date.fromisoformat(day) + datetime.timedelta(days=1)).isoformat()
        if not os.path.exists(f'{LI}/{nxt}.json'): print(f'\nAll 24 in - making the lists for {nxt} ...\n'); make(nxt)
def make_extra(day):
    T = json.load(open(f'{LI}/{day}.json')); X = T.get('extras', {})
    todo = []
    for x in EXTRA:
        try: fetch_extra(x); todo.append(x)
        except Exception as e: print(f'extra {x} {EXTRA[x][0]}: could not read the site - {e}')
    with ThreadPoolExecutor(4) as ex: L = dict(ex.map(page_inputs, todo))
    for x in todo: X[x] = {'name': EXTRA[x][0], 'after': results(x)[-1], 'n_results': len(results(x)), 'listA': L[x][1][:40], 'list': L[x][0][:40], 'rank100': L[x][0], 'rankA100': L[x][1]}
    T['extras'] = X; json.dump(T, open(f'{LI}/{day}.json', 'w'), indent=0)
def score_extra(day):
    """The site is the record: the extra chart's result for DAY = the first result after the ones its list was made from."""
    T = json.load(open(f'{LI}/{day}.json')); X = T.get('extras', {}); changed = False
    lf = f'{D}/last_fetch.json'; last = json.load(open(lf)) if os.path.exists(lf) else {}; now = datetime.datetime.now()
    for x, r in X.items():
        if r.get('result') is not None: continue
        if x in last and (now - datetime.datetime.fromisoformat(last[x])).total_seconds() < 30 * 60: continue   # extra charts: at most every 30 min
        last[x] = now.isoformat(); json.dump(last, open(lf, 'w'))
        try: fetch_extra(x)
        except Exception as e: print(f'extra {x}: site not read - {e}'); continue
        res = results(x)
        later = [json.load(open(pf)).get('extras', {}).get(x, {}) for pf in sorted(glob.glob(f'{LI}/20??-??-??.json')) if os.path.basename(pf)[:10] > day]
        if any(l.get('n_results') == r['n_results'] for l in later): r['result'] = '**'; changed = True; continue   # a later list came after the same history = closed that day (13 Dec Meena Bazar)
        if len(res) > r['n_results'] and res[r['n_results'] - 1] != f"{int(r['after']):02d}":   # chart history shifted (site repaired) -> do not guess
            print(f"extra {x} {r['name']}: chart history changed since the list (cell before is {res[r['n_results'] - 1]}, list says after {r['after']}) - not scored, check by hand"); continue
        if len(res) > r['n_results']: r['result'] = res[r['n_results']]; changed = True
    if changed: T['extras'] = X; json.dump(T, open(f'{LI}/{day}.json', 'w'), indent=0)
    return X
def show_extra(day):
    X = score_extra(day)
    if not X: return
    print(f"\n## Extra charts (Team A main list; from dpbossss.com)\n\n| Chart | After | Result | Team A 40 numbers (ascending) | live |\n|---|---|---|---|---|")
    p = n = pl = 0
    for x in EXTRA:
        if x not in X: continue
        r = X[x]; res = r.get('result')
        if res is None: st = 'waiting'; lv = ''
        else:
            v = int(res); hit = v in r['listA']; p += hit; n += 1; pl += v in r['list']
            st = f"**{v:02d}** ✅ rank {r['listA'].index(v) + 1}" if hit else f"**{v:02d}** ❌"; lv = '✅' if v in r['list'] else '❌'
        print(f"| {r['name']} | {r['after']} | {st} | {' '.join(f'{v:02d}' for v in sorted(r['listA']))} | {lv} |")
    print(f"\n**Extra charts, Team A: {p} of {n} passed** (live would have had {pl})")
def addA(day):
    global rows
    T = json.load(open(f'{LI}/{day}.json')); cut = {}
    for s in SETS:
        flat = [t for r in rows(s) for t in r]; keep, k = [], 0
        for t in flat:
            if k >= T[s]['n_results']: break
            keep.append(t); k += re.fullmatch(r'\d\d', t) is not None
        cut[s] = [keep[i:i + 7] for i in range(0, len(keep), 7)]
        assert [t for r in cut[s] for t in r if re.fullmatch(r'\d\d', t)][-1] == T[s]['after'], (s, T[s]['after'])
    old = rows; rows = lambda s: cut[s]
    try:
        with ThreadPoolExecutor(4) as ex: L = dict(ex.map(page_inputs, SETS))
    finally: rows = old
    for s in SETS:
        assert L[s][0][:40] == T[s]['list'], f'set {s}: live list rebuilt differently - stop'
        T[s]['listA'] = L[s][1][:40]; T[s]['rank100'] = L[s][0]; T[s]['rankA100'] = L[s][1]
    json.dump(T, open(f'{LI}/{day}.json', 'w'), indent=0); subprocess.run(['git', 'checkout', '--', 'rrr_records'], stderr=subprocess.DEVNULL)
def tally():
    rows_ = []; P7 = []
    for f in sorted(glob.glob(f'{LI}/20??-??-??.json')):
        T = json.load(open(f)); day = os.path.basename(f)[:-5]
        sc = [(s, int(T[s]['result']) in T[s]['list'], int(T[s]['result']) in T[s].get('listA', []),
               int(T[s]['result']) in (T[s].get('listF') or freq40(s, T[s]['n_results']))) for s in SETS if T[s].get('result') not in (None, '**')]
        hasA = all('listA' in T[s] for s in SETS)
        if sc:
            P7.append((sum(x[1] for x in sc), len(sc))); w = P7[-7:]                  # user 2026-12-26: judge by % of sets scored + 7-day average
            rows_.append(f"| {day} | **{sum(x[1] for x in sc)}** | {sum(x[2] for x in sc) if hasA else '-'} | {sum(x[3] for x in sc)} | {len(sc)} | {100*P7[-1][0]/P7[-1][1]:.0f}% | {100*sum(a for a, _ in w)/sum(b for _, b in w):.1f}% | {' '.join(x[0] for x in sc if x[1])} |")
    tot = [sum(int(c.strip('* ')) for c in col if c.strip('* ').isdigit()) for col in zip(*[r.split('|')[2:6] for r in rows_])] if rows_ else []
    if tot: rows_.append(f"| **all days** | **{tot[0]}** | {tot[1]} | {tot[2]} | {tot[3]} | **{100*tot[0]/tot[3]:.1f}%** | | live {100*tot[0]/tot[3]:.1f}% · Team A {100*tot[1]/tot[3]:.1f}% · most-frequent {100*tot[2]/tot[3]:.1f}% · random 40% |")
    head = open(f'{D}/tracker.md').read().split('| Day |')[0] if os.path.exists(f'{D}/tracker.md') else ''
    keep = [l for l in (open(f'{D}/tracker.md').read().splitlines() if os.path.exists(f'{D}/tracker.md') else []) if l.startswith('| check')]
    open(f'{D}/tracker.md', 'w').write('# DAY-24 TRACKER: SUPREME-40 passes per day (target 18+ of 24; chance with 40 numbers about 9.6)\n\n'
        '**Read by %, not the count:** Mon-Fri 24 sets, Sat 21, Sun 14 - a Sunday count is always smaller. Day-to-day ups and downs are normal luck '
        '(846-day test, 2026-12-26: no high-then-low cycle; the day after a 13+ day averages 11.2, the same as any day). Judge by the 7-day % (random 40%).\n\n'
        '| Day | live passes | Team A passes | most-frequent-40 passes | of sets scored | live % | 7-day live % | live passing sets |\n|---|---|---|---|---|---|---|---|\n'
        + '\n'.join([k.replace('| **16** | 24 |', '| **16** | - | 24 |').replace('| **16** | - | 24 |', '| **16** | - | - | 24 |') for k in keep] + rows_) + '\n')
def show(day, team=''):
    T = json.load(open(f'{LI}/{day}.json')); key = 'listA' if team == 'A' else 'list'
    if team == 'A' and any(key not in T[s] for s in SETS): addA(day); T = json.load(open(f'{LI}/{day}.json'))
    print(f"## Day {day}: {'TEAM A' if team == 'A' else 'SUPREME-40'} lists (40 numbers) and results\n\n| Set | Name | After | Today's result | 40 numbers (ascending) |\n|---|---|---|---|---|")
    p = n = 0
    for s in SETS:
        r = T[s]; res = r.get('result'); r = dict(r, list=r[key])
        if res is None: st = 'waiting'
        elif res == '**': st = off_label(s, day)
        else:
            hit = int(res) in r['list']; p += hit; n += 1
            st = f"**{int(res):02d}** ✅ rank {r['list'].index(int(res)) + 1}" if hit else f"**{int(res):02d}** ❌"
        print(f"| {s} | {NAMES.get(s, '')} | {r['after']} | {st} | {' '.join(f'{v:02d}' for v in sorted(r['list']))} |")
    print(f"\n**{'TEAM A p' if team == 'A' else 'P'}asses today: {p} of {n} scored** (target 18+ of 24; chance with 40 numbers about 9.6)")
    if team != 'A': show_extra(day)
def status():
    have = sorted(os.path.basename(f)[:-5] for f in glob.glob(f'{LI}/*.json'))
    print(f'lists made for: {", ".join(have) or "none"}\n\n| Set | results | last 3 |\n|---|---|---|')
    for s in SETS: r = results(s); print(f'| {s} | {len(r)} | {" ".join(r[-3:])} |')
def final_mail(day):
    """DAY's ONE email (user 2026-12-07), sent the moment every set is over or closed: SPL/EDRPASS charts read once, then tools/day24_allmail.py =
    final (live + Team A, next day's lists, EDRPASS + SPL) + review + 4 PDF sheets.  Ticked off in day24/mailed_steps_DAY.json; tried 3 times,
    then again by the 5-minute watcher; still unsent -> warning email."""
    import time
    nxt = (datetime.date.fromisoformat(day) + datetime.timedelta(days=1)).isoformat()
    sf = f'{D}/mailed_steps_{day}.json'; done = json.load(open(sf)) if os.path.exists(sf) else {}
    if os.path.exists(f'{D}/mailed_final_{day}'): done.setdefault('final', 'before steps')
    if 'final' not in done and 'all' not in done and os.environ.get('DAY24_FORCE') != '1':   # user 2026-12-15: check everything BEFORE any email
        if not os.path.exists(f'{LI}/{nxt}.json'): make(nxt)
        ok, rep = verify(day, nxt, heal=True)
        if not ok:
            first = not os.path.exists(f'{D}/held_{day}')                     # warn ONCE; the hourly re-checks stay quiet
            open(f'{D}/held_{day}', 'w').write('\n'.join(rep)); print(f'{day}: ⛔ emails HELD - data check failed:\n' + '\n'.join(rep))
            if first: alert([f'{day} emails HELD (not sent) - the data check found a problem; checked again every hour while the laptop is on (until 11 PM), sent the moment it passes:'] + [l for l in rep if l.startswith('❌')], day)
            return
        if os.path.exists(f'{D}/held_{day}'): os.remove(f'{D}/held_{day}')
    if 'oma' not in done:                        # ONE MEN ARMY (user 2026-12-08): its own separate email, once per day
        for t in range(3):
            try:
                r = subprocess.run([sys.executable, 'tools/oma_mail.py', day], capture_output=True, text=True, timeout=900); print(r.stdout.strip()[-400:], r.stderr.strip()[-300:])
                if 'ONE MEN ARMY email sent' in r.stdout:
                    done['oma'] = datetime.datetime.now().isoformat(); json.dump(done, open(sf, 'w'), indent=1); break
            except Exception as e: print('ONE MEN ARMY failed:', e)
            time.sleep(30)
    def mpseq():                                 # user 2026-12-10: MANGALPUSHPA + Sets 01-24 (user's sequence) - own separate email after the main one
        if 'all' not in done and 'final' not in done or 'mpseq' in done: return
        for t in range(3):
            try:
                r = subprocess.run([sys.executable, 'tools/mp_seq_mail.py', nxt], capture_output=True, text=True, timeout=300); print(r.stdout.strip()[-300:], r.stderr.strip()[-300:])
                if 'MANGALPUSHPA + 1-24 email sent' in r.stdout:
                    done['mpseq'] = datetime.datetime.now().isoformat(); json.dump(done, open(sf, 'w'), indent=1); return
            except Exception as e: print('MANGALPUSHPA + 1-24 email failed:', e)
            time.sleep(30)
    def shubho():                                # user 2026-12-22: SHUBHODAYAM-MANGALAM - 15 mangalgames charts, Team A 40 (tools/shubho_mail.py, test spl/shubho_test.md)
        if 'shubho' in MAILS_OFF: return
        if 'all' not in done and 'final' not in done or 'shubho' in done: return
        for t in range(3):
            try:
                r = subprocess.run([sys.executable, 'tools/shubho_mail.py', nxt], capture_output=True, text=True, timeout=1500); print(r.stdout.strip().split(chr(10))[0][:300], r.stderr.strip()[-300:])
                if 'SHUBHODAYAM-MANGALAM email sent' in r.stdout:
                    done['shubho'] = datetime.datetime.now().isoformat(); json.dump(done, open(sf, 'w'), indent=1); return
            except Exception as e: print('SHUBHODAYAM-MANGALAM email failed:', e)
            time.sleep(30)
    def kim():                                # user 2026-12-26: KUBER-INDRA-MAYA - 9 khatri555 charts, SUPREME-40 + OC 4x4 + panna (tools/kim_mail.py, test spl/kim_test.md)
        if 'kim' in MAILS_OFF: return
        if 'all' not in done and 'final' not in done or 'kim' in done: return
        for t in range(3):
            try:
                r = subprocess.run([sys.executable, 'tools/kim_mail.py', nxt], capture_output=True, text=True, timeout=1500); print(r.stdout.strip().split(chr(10))[0][:300], r.stderr.strip()[-300:])
                if 'KUBER-INDRA-MAYA email sent' in r.stdout:
                    done['kim'] = datetime.datetime.now().isoformat(); json.dump(done, open(sf, 'w'), indent=1); return
            except Exception as e: print('KUBER-INDRA-MAYA email failed:', e)
            time.sleep(30)
    def edroc():                              # user 2026-12-31: EDRPASS OC4x4 ALL 20 SETS - OPEN 4 x CLOSE 4 for the EDRPASS 20 charts (tools/edroc_mail.py, test spl/edr_oc_test.md)
        if 'edroc' in MAILS_OFF: return
        if 'all' not in done and 'final' not in done or 'edroc' in done: return
        for t in range(3):
            try:
                r = subprocess.run([sys.executable, 'tools/edroc_mail.py', nxt], capture_output=True, text=True, timeout=900); print(r.stdout.strip().split(chr(10))[0][:300], r.stderr.strip()[-300:])
                if 'EDRPASS OC4x4 email sent' in r.stdout:
                    done['edroc'] = datetime.datetime.now().isoformat(); json.dump(done, open(sf, 'w'), indent=1); return
            except Exception as e: print('EDRPASS OC4x4 email failed:', e)
            time.sleep(30)
    def sagunmail():                          # user 2027-01-01: 🌟 SAGUN - OPEN 4 x CLOSE 4 + STRONG + SHOOTER for 20 dpboss charts (tools/sagun_mail.py, test spl/sagun_test.md)
        if 'sagun' in MAILS_OFF: return
        if 'all' not in done and 'final' not in done or 'sagun' in done: return
        for t in range(3):
            try:
                r = subprocess.run([sys.executable, 'tools/sagun_mail.py', nxt], capture_output=True, text=True, timeout=900); print(r.stdout.strip().split(chr(10))[0][:300], r.stderr.strip()[-300:])
                if 'SAGUN email sent' in r.stdout:
                    done['sagun'] = datetime.datetime.now().isoformat(); json.dump(done, open(sf, 'w'), indent=1); return
            except Exception as e: print('SAGUN email failed:', e)
            time.sleep(30)
    def ocmail():                                # user 2026-12-20: KK-OC4x4RGUN - own email IMMEDIATELY after the main email
        if 'oc44' in MAILS_OFF: return             # switched off by the user 2026-12-20 (grid still made: KK-PANNA + Maharani mid-day use it)
        if 'all' not in done and 'final' not in done or 'oc44' in done: return
        for t in range(3):
            try:
                r = subprocess.run([sys.executable, 'tools/oc44_mail.py', nxt], capture_output=True, text=True, timeout=300); print(r.stdout.strip()[-300:], r.stderr.strip()[-300:])
                if 'KK-OC4x4RGUN email sent' in r.stdout or 'not in the lists file' in r.stdout:
                    done['oc44'] = datetime.datetime.now().isoformat(); json.dump(done, open(sf, 'w'), indent=1); return
            except Exception as e: print('KK-OC4x4RGUN email failed:', e)
            time.sleep(30)
    def pannamail():                             # user 2026-12-20: KK-PANNA - own email right after KK-OC4x4RGUN
        if 'all' not in done and 'final' not in done or 'panna' in done or ('oc44' not in done and 'oc44' not in MAILS_OFF): return
        for t in range(3):
            try:
                r = subprocess.run([sys.executable, 'tools/panna_mail.py', nxt], capture_output=True, text=True, timeout=300); print(r.stdout.strip()[-300:], r.stderr.strip()[-300:])
                if 'KK-PANNA email sent' in r.stdout or 'no OC 4x4 in the lists file' in r.stdout:
                    done['panna'] = datetime.datetime.now().isoformat(); json.dump(done, open(sf, 'w'), indent=1); return
            except Exception as e: print('KK-PANNA email failed:', e)
            time.sleep(30)
    def g3mail():                                # user 2026-12-20: 🛡️ KK-G1G2G3 (G1-16 / G2-16 / G3-16 + pannas) - own email right after KK-PANNA
        if 'g3' in MAILS_OFF: return                # switched off by the user 2026-12-20
        if 'all' not in done and 'final' not in done or 'g3' in done: return
        for t in range(3):
            try:
                r = subprocess.run([sys.executable, 'tools/g3_mail.py', nxt], capture_output=True, text=True, timeout=300); print(r.stdout.strip()[-300:], r.stderr.strip()[-300:])
                if 'KK-G1G2G3 email sent' in r.stdout or 'no G tables in the lists file' in r.stdout:
                    done['g3'] = datetime.datetime.now().isoformat(); json.dump(done, open(sf, 'w'), indent=1); return
            except Exception as e: print('KK-G1G2G3 email failed:', e)
            time.sleep(30)
    def gapsmail():                              # user 2026-12-11: GAPS-SUPREME-40 (FFF-30/40 numbers not in SUPREME-40) - own separate email
        if 'all' not in done and 'final' not in done or 'gaps' in done: return
        for t in range(3):
            try:
                r = subprocess.run([sys.executable, 'tools/gaps_mail.py', nxt], capture_output=True, text=True, timeout=300); print(r.stdout.strip()[-300:], r.stderr.strip()[-300:])
                if 'GAPS-SUPREME-40 email sent' in r.stdout:
                    done['gaps'] = datetime.datetime.now().isoformat(); json.dump(done, open(sf, 'w'), indent=1); return
            except Exception as e: print('GAPS-SUPREME-40 email failed:', e)
            time.sleep(30)
    # user 2026-12-07: everything in ONE email (final + EDRPASS/SPL + review + the 4 PDF sheets) - tools/day24_allmail.py
    def sidecheck():                             # user 2026-12-20: any extra email still not sent after its 3 tries -> warning email at once
        miss = [n for k, n in (('oc44', '🎯 KK-OC4x4RGUN'), ('panna', '🎴 KK-PANNA'), ('g3', '🛡️ KK-G1G2G3'), ('gaps', '🔫 4 GUN BULLETS'), ('mpseq', '🌼 ALL LISTS'), ('shubho', '🌅 SHUBHODAYAM-MANGALAM'), ('kim', '🪔 KUBER-INDRA-MAYA')) if k not in done and k not in MAILS_OFF]
        if miss and ('all' in done or 'final' in done): alert([f'{nxt} lists: these emails did NOT go after 3 tries (tried again next hourly run): ' + ', '.join(miss)], day)
    if 'final' in done or 'all' in done: ocmail(); pannamail(); g3mail(); gapsmail(); mpseq(); shubho(); kim(); edroc(); sagunmail(); sidecheck(); return                        # this day's email already went (old 7-email days included)
    steps = [('all', ['tools/day24_allmail.py', day])]
    if not os.path.exists(f'{LI}/{nxt}.json'): make(nxt)
    if 'spl_read' not in done:                  # SPL: read all charts once, score + new picks, shown in the final email
        for t in range(2):
            try:
                rs = subprocess.run([sys.executable, 'tools/spl_daily.py', 'run'], capture_output=True, text=True, timeout=2400); print(rs.stdout.strip(), rs.stderr.strip()[-300:])
                if rs.returncode == 0: done['spl_read'] = datetime.datetime.now().isoformat(); break
            except Exception as e: print('SPL run failed:', e)
        if datetime.datetime.now().hour >= 6: open(f'{D}/spl_morning_{datetime.date.today().isoformat()}', 'w').write('done in final_mail')
        json.dump(done, open(sf, 'w'), indent=1)
    failed = []
    for k, cmd in steps:
        if k in done: continue
        for t in range(3):
            r = subprocess.run([sys.executable] + cmd, capture_output=True, text=True); print(r.stdout.strip(), r.stderr.strip()[-300:])
            if 'all-in-one email sent' in r.stdout: break
            print(f'{k}: not sent (try {t + 1} of 3)'); time.sleep(60)
        if 'all-in-one email sent' in r.stdout:
            done[k] = datetime.datetime.now().isoformat(); json.dump(done, open(sf, 'w'), indent=1)
            open(f'{D}/mailed_final_{day}', 'w').write(done[k]); open(f'{D}/mailed_entry_{nxt}', 'w').write(done[k])
        else: failed.append(k)
    ocmail(); pannamail(); g3mail(); gapsmail(); mpseq(); shubho(); kim(); edroc(); sagunmail(); sidecheck()   # user 2026-12-20: KK-OC4x4RGUN right after the main email, then KK-PANNA, then 4 GUN BULLETS
    if failed: alert([f'{day} emails not sent yet (will be tried again every 5 minutes): {" ".join(failed)}'], day)
USER_OK = json.load(open(f'{D}/user_confirmed.json')) if os.path.exists(f'{D}/user_confirmed.json') else {}
def _ank_ok(op, j, cp):
    """a real result: both pannas valid (digits ascending, 0 counts as 10) and the jodi = their digit sums."""
    ok = lambda p: [10 if c == '0' else int(c) for c in p] == sorted(10 if c == '0' else int(c) for c in p)
    return ok(op) and ok(cp) and j == f'{sum(map(int, op)) % 10}{sum(map(int, cp)) % 10}'
def live_board(s, url, day, last=None):
    """user 2026-12-18: on a sattamatkaji panel page the LIVE UPDATES box ('180-99-450' = open panna-jodi-close panna) is the day's result
    when the chart rows have not posted it yet. Used ONLY if (1) the box is for this set and shows a full result (not a half '140-5'),
    (2) now is after the day's close time and before 1 hour ahead of the next day's open time (the box cannot yet show the next day),
    (3) its pannas differ from the last posted cell on the chart (not the old result still showing). Returns the jodi or None."""
    import dpcache
    dp = dpcache.is_dp(url)
    if 'sattamatkaji.bet/panna/' not in url and not dp: return None
    o = next((x for x in json.load(open(f'{D}/app_order.json')) if x['set'] == s), None)
    if not o: return None
    t = lambda d, hm: datetime.datetime.strptime(f'{d} {hm}', '%Y-%m-%d %I:%M %p')
    nxt = (datetime.date.fromisoformat(day) + datetime.timedelta(days=1)).isoformat()
    import urllib.request
    if not (t(day, o['close']) <= datetime.datetime.now() <= t(nxt, o['open']) - datetime.timedelta(hours=1)): return None
    if dp:                                                              # user 2026-12-20: dpboss jodi page header 'NAME • 226-08-170' = latest result
        h = dpcache.cached(url)                                         # the page already read this run - never an extra visit
        if not h: return None
        m = re.search(r'class="s-mkt">\s*([^<]+?)\s*</span>\s*<span class="s-sep">[^<]*</span>\s*<span class="s-num">\s*(\d{3})-(\d{2})-(\d{3})\s*<', h)
        title = re.search(r'<title>\s*(.+?)\s+jodi\b', h, re.I | re.S)
        if not m or not title or re.sub(r'\W', '', m.group(1)).lower() != re.sub(r'\W', '', title.group(1)).lower(): return None
        if not _ank_ok(m.group(2), m.group(3), m.group(4)): return None
        if last is not None and f'{int(last):02d}' == m.group(3): return None     # header still shows the last posted day
        v = m.group(3)
    else:
        v = None
    if v is None:
      try: h = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read().decode('utf8', 'ignore')
      except Exception: return None
      i = h.find('LIVE UPDATES'); box = re.sub(r'<[^>]+>', ' ', h[i:i + 1500]) if i >= 0 else ''
      m = re.search(r'([A-Za-z][A-Za-z -]+?)\s+(\d{3})-(\d{2})-(\d{3})\b', re.sub(r'\s+', ' ', box))
      if not m or m.group(1).strip().lower() != NAMES[s].lower() or not _ank_ok(m.group(2), m.group(3), m.group(4)): return None
      cells = re.findall(r'(\d)\s*<br>\s*(\d)\s*<br>\s*(\d)\s*</font>\s*</td>\s*<th>\s*<font[^>]*>\s*(\d\d)\s*</font>\s*</th>\s*<td>\s*<font[^>]*>\s*(\d)\s*<br>\s*(\d)\s*<br>\s*(\d)', h)
      if not cells: return None
      lc = cells[-1]
      if (''.join(lc[:3]), ''.join(lc[4:])) == (m.group(2), m.group(4)): return None      # the box still shows the last posted day
      v = m.group(3)
    ov = json.load(open(f'{D}/site_overrides.json'))
    ov.setdefault(url, {})[day] = v; json.dump(ov, open(f'{D}/site_overrides.json', 'w'), indent=1, ensure_ascii=False)
    print(f'set {s}: {day} not on the chart rows yet - {"page header" if dp else "LIVE UPDATES box"} shows {m.group(2)}-{v}-{m.group(4)} (saved in site_overrides.json)')
    return v
def verify(day, nxt, heal=False):
    """User 2026-12-15: 'check carefully before sending the mail - all results correct, after number correct, site correct and its data
    correct; a redirected site must have correct data - confirm thoroughly and only then send'.  Returns (ok, report lines).
    1 every DAY result equals the chart cell after the list's history; 2 every NXT list: after = the chart's latest result and built
    from the whole chart; 3 every site set: the site is read again and our latest 12 results up to and including DAY's result line up on it
    exactly once (a redirected page is judged the same way); a set closed as ** while the site shows a number is a failure - with
    heal=True it is repaired (result into the chart + day file, that set's NXT list remade) and everything is checked again."""
    rep, bad, fix = [], [], {}
    T = json.load(open(f'{LI}/{day}.json')); N = json.load(open(f'{LI}/{nxt}.json'))
    for s in SETS:
        r, n, have = T[s], N[s], results(s); res = r.get('result')
        if res is None: bad.append(f'❌ set {s} {NAMES[s]}: no result recorded for {day}'); continue
        if r.get('known'): pass
        elif res != '**' and (len(have) <= r['n_results'] or have[r['n_results']] != f"{int(res):02d}"):
            bad.append(f'❌ set {s} {NAMES[s]}: {day} result {res} is not the chart cell after the list history'); continue
        if n['after'] != have[-1] or n['n_results'] != len(have):
            bad.append(f"❌ set {s} {NAMES[s]}: {nxt} list says after {n['after']} ({n['n_results']} results) but the chart ends {have[-1]} ({len(have)} results)"); continue
        if s not in SITE_SETS: rep.append(f'✅ set {s} {NAMES[s]}: after {have[-1]} (not on a site - user-sent)'); continue
        hist = have[:r['n_results']]; key = hist[-12:]; seen = []
        for src in ([BACKUP[s]] if s in BACKUP else []) + [SITE_SETS[s]]:
            src = src if src.startswith('http') else SITE.format(src)
            try: cells = [v for row in site_rows(src) for v in row]
            except Exception as e: seen.append(f'{src.split("/")[2]}: not read ({str(e)[:60]})'); continue
            pos = [i for i, v in enumerate(cells) if re.fullmatch(r'\d\d', v)]; site = [cells[i] for i in pos]
            at = [i + 12 for i in range(len(site) - 11) if site[i:i + 12] == key]
            host = (REDIRECTS.get(src) or src).split('/')[2] + (' (redirected from ' + src.split('/')[2] + ')' if src in REDIRECTS else '')
            if len(at) != 1: seen.append(f'{host}: our latest 12 found {len(at)} times'); continue
            nxt_site = site[at[0]] if at[0] < len(site) else None
            uc = USER_OK.get(day, {}).get(s)                                  # user 2026-12-17: a result the user confirmed counts ONLY while the site shows nothing
            if nxt_site is None and not uc: uc = live_board(s, src, day, site[-1] if site else None)     # user 2026-12-18: else the page's own LIVE UPDATES box (guarded)
            if nxt_site is None and uc:
                if res == '**': seen.append(f'{host}: not posted yet - confirmed {uc} (you / live box)'); fix[s] = uc; continue
                if f"{int(res):02d}" == f"{int(uc):02d}": rep.append(f'✅ set {s} {NAMES[s]}: {res} confirmed by you / the live box (not on the {host} rows yet), after {have[-1]}'); seen = None; break
            if res != '**':
                ahead = site[at[0] + 1:]                                     # user 2026-12-15: the site must not hold a result we do not have
                if ahead and not r.get('known') and datetime.datetime.now().hour < 9:   # (before 9 AM no new day's result exists yet)
                    seen.append(f'{host}: site already has {" ".join(ahead)} after {res} - our chart is behind (a late result was closed as ** and the days shifted?)'); continue
                if nxt_site == f"{int(res):02d}": rep.append(f'✅ set {s} {NAMES[s]}: {res} confirmed on {host}, after {have[-1]}'); seen = None; break
                seen.append(f'{host}: shows {nxt_site} after our history, we have {res}'); continue
            # ** : the site must not show a number for that day (a number = we missed it)
            c = pos[at[0] - 1] + 1
            wd = datetime.date.fromisoformat(day).weekday()
            if not (c < len(cells) and cells[c] == '**') and wd not in closed_weekdays(s) and nxt_site is None:   # (a number there = we missed it -> heal below)   # user 2026-12-15: ** only on a closed weekday or a ** cell
                seen.append(f'{host}: no result on a {datetime.date.fromisoformat(day):%A} (the set is normally open) - the site may post it late'); continue
            if c < len(cells) and cells[c] == '**' or nxt_site is None:
                rep.append(f'✅ set {s} {NAMES[s]}: no result ({"closed on the site" if c < len(cells) and cells[c] == "**" else "site shows nothing yet"}) - {host}'); seen = None; break
            seen.append(f'{host}: shows {nxt_site} but we closed the day as **'); fix[s] = nxt_site; continue
        if seen is not None: bad.append(f'❌ set {s} {NAMES[s]}: ' + '; '.join(seen))
    if fix and heal:
        for s, v in fix.items():
            p = f'{CH}/set{s}.txt'; L = open(p).read().rstrip('\n').split('\n')
            toks = [(i, j) for i, l in enumerate(L) for j, t in enumerate(l.split()) if t == '**']
            n_dig = len(results(s))
            if T[s]['n_results'] != n_dig or not toks: continue                      # only the simple case: the ** is the last cell
            i, j = toks[-1]; w = L[i].split(); w[j] = v; L[i] = '    '.join(w) if len(w) > 1 else v
            open(p, 'w').write('\n'.join(L) + '\n'); T[s]['result'] = v
            k, LL = page_inputs(s)
            N[s].update({'after': results(s)[-1], 'n_results': len(results(s)), 'list': LL[0][:40], 'listA': LL[1][:40], 'rank100': LL[0], 'rankA100': LL[1], 'listF': freq40(s), 'oc': LL[2]})
            print(f'set {s}: HEALED - site shows {v} for {day} (we had **); chart, {day} result and the {nxt} list fixed')
        json.dump(T, open(f'{LI}/{day}.json', 'w'), indent=0); json.dump(N, open(f'{LI}/{nxt}.json', 'w'), indent=0)
        try: get16_fill(nxt); old_fill(nxt)
        except Exception as e: print('GET16/old after heal:', e)
        try: subprocess.run([sys.executable, 'tools/oc44.py', 'fill', nxt], check=True)
        except Exception as e: print('OC 4x4 after heal:', e)
        return verify(day, nxt, heal=False)
    for pf in sorted(glob.glob(f'{LI}/20??-??-??.json')):                    # (c) the last 3 days' ** must fall on closed weekdays too
        pd = os.path.basename(pf)[:10]
        if not (datetime.date.fromisoformat(day) - datetime.timedelta(days=3)).isoformat() <= pd < day: continue
        P = json.load(open(pf))
        for s in SETS:
            if s in SITE_SETS and P[s].get('result') == '**' and datetime.date.fromisoformat(pd).weekday() not in closed_weekdays(s):
                bad.append(f'❌ set {s} {NAMES[s]}: {pd} ({datetime.date.fromisoformat(pd):%a}) recorded as no result on a normally open day - check the site')
    for x, r in T.get('extras', {}).items():                                  # extra charts (not the university 24): reported, never block
        v = r.get('result'); nx = N.get('extras', {}).get(x, {})
        if v is None: rep.append(f"⚠️ extra {r['name']}: no result scored for {day}")
        elif v != '**' and nx and f"{int(v):02d}" != f"{int(nx.get('after')):02d}": rep.append(f"⚠️ extra {r['name']}: result {v} but the {nxt} list says after {nx.get('after')}")
        else: rep.append(f"✅ extra {r['name']}: {'no result (closed)' if v == '**' else v}" + (f", next list after {nx.get('after')}" if nx else ''))
    out = bad + rep; os.makedirs(f'{D}/verify', exist_ok=True)
    open(f'{D}/verify/{day}.md', 'w').write(f'# data check {day} -> lists {nxt} ({datetime.datetime.now():%d %b %H:%M})\n\n' + '\n'.join(f'- {l}' for l in out) + '\n')
    print(f"data check {day}: {sum(l.startswith('✅ set') for l in rep)} of 24 sets confirmed, {len(bad)} problem(s)"); return not bad, out
def alert(lines, day):
    """Email a short warning once per distinct problem (site not read, results not lining up, a differing result)."""
    import hashlib, smtplib
    from email.message import EmailMessage
    lines = [l for l in lines if l.strip()]
    if not lines: return
    sig = hashlib.md5(('\n'.join(sorted(lines)) + day).encode()).hexdigest(); f = f'{D}/alerted.txt'
    seen = open(f).read().split() if os.path.exists(f) else []
    if sig in seen: return
    cfg = {}
    for l in open(os.path.expanduser('~/.config/day24/send.env')):
        if '=' in l and not l.strip().startswith('#'): k, v = l.split('=', 1); cfg[k.strip()] = v.strip()
    m = EmailMessage(); m['Subject'] = f'⚠️ DAY-24 CHECK NEEDED – {day}: {len(lines)} problem(s)'; m['From'] = cfg['MAIL_USER']; m['To'] = cfg['MAIL_TO']
    m.set_content('The automatic check could not use some results. Please look at these sets (or send their result yourself):\n\n'
                  + '\n'.join(lines) + '\n\nTo send a result yourself:  cd ~/DataScinceAnal && bash day24.sh score ' + day + ' "set NN: RR"')
    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=30) as smtp: smtp.login(cfg['MAIL_USER'], cfg['MAIL_APP_PASSWORD']); smtp.send_message(__import__("mailtime").stamp(m))
        open(f, 'a').write(sig + '\n'); print('alert mailed:', lines)
    except Exception as e: print('alert NOT mailed:', e)
def problems(out):
    """Problem lines of this run that were also seen in the previous run (one-off site glitches are not mailed)."""
    now = [l.strip() for l in out.splitlines() if ('⚠️' in l or 'not read' in l or 'could not read' in l)]
    key = lambda l: l.split(':')[0]                                   # 'set 19' / 'set 18 (night-time-bazar)'
    f = f'{D}/last_problems.txt'; prev = set(open(f).read().splitlines()) if os.path.exists(f) else set()
    open(f, 'w').write('\n'.join(sorted({key(l) for l in now})))
    return [l for l in now if key(l) in prev]
def closed_weekdays(s):
    """Weekdays (0=Mon) a set is regularly closed, learned from its chart: weekly rows of 7/6/5 columns, plus a column that is ** in 70%+ of weeks."""
    R = rows(s); n = collections.Counter(len(r) for r in R[-40:]).most_common(1)[0][0]
    full = [r for r in R[-60:] if len(r) == n][-25:]
    out = set(range(n, 7))
    for j in range(n):
        if full and sum(r[j] == '**' for r in full) >= 0.7 * len(full): out.add(j)
    return out
def off_label(s, day=None):
    """user 2026-12-15: a set with ** is shown as its day off, never a bare 'no result'.  e.g. 'closed today (runs Mon-Sat)'."""
    try:
        cw = closed_weekdays(s); W = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']; op = [i for i in range(7) if i not in cw]
        runs = f'{W[op[0]]}-{W[op[-1]]}' if op and op == list(range(op[0], op[-1] + 1)) else ' '.join(W[i] for i in op)
        if day and datetime.date.fromisoformat(day).weekday() not in cw: return 'closed today (site shows **)'
        return f'closed today (runs {runs})'
    except Exception: return 'closed today'
def day_closed(day, T):
    """User 2026-12-07: send the whole batch the moment every set is closed (not at 3 AM).  A set still without a result counts as closed if
    it is regularly closed on this weekday, or its game closed more than 90 minutes ago (late/holiday).  Returns (closed, still_waiting)."""
    wd = datetime.date.fromisoformat(day).weekday(); now = datetime.datetime.now(); shut, wait = [], []
    closes = {o['set']: o.get('close') for o in json.load(open(f'{D}/app_order.json'))} if os.path.exists(f'{D}/app_order.json') else {}
    for s in SETS:
        if T[s].get('result') is not None: continue
        if wd in closed_weekdays(s): shut.append(s); continue
        c = closes.get(s)
        if c:
            t = datetime.datetime.strptime(f'{day} {c}', '%Y-%m-%d %I:%M %p')
            if t.hour < 4: t += datetime.timedelta(days=1)
            if now > t + datetime.timedelta(minutes=90): shut.append(s); continue
        wait.append(s)
    return shut, wait
def watch():
    """Every 5 minutes (timer): read the sites for the newest days; the moment every set has a result or is closed, close the day and send
    ALL its emails at once (user 2026-12-07; was 3 AM).  final3() at 3 AM stays as the safety net."""
    days = sorted(os.path.basename(f)[:-5] for f in glob.glob(f'{LI}/20??-??-??.json'))
    for day in days[-2:]:
        T = json.load(open(f'{LI}/{day}.json'))
        if os.path.exists(f'{D}/mailed_final_{day}') or os.path.exists(f'{D}/final3_started_{day}'): continue
        if any(T[s].get('result') is None for s in SETS):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf): score(day, 'site', quiet=True)
            alert(problems(buf.getvalue()), day)
            T = json.load(open(f'{LI}/{day}.json'))
        shut, wait = day_closed(day, T)
        if wait: continue
        open(f'{D}/final3_started_{day}', 'w').write(datetime.datetime.now().isoformat())
        if shut: print(f'closing {day}: no result for sets {" ".join(shut)} (closed today)'); score(day, ' '.join(f'{s}=**' for s in shut), quiet=True)
        print(f'{datetime.datetime.now():%H:%M} {day} - all sets closed, sending all emails now'); final_mail(day)
    for day in days[-3:]:                                                  # batch started but an email failed -> send what is missing
        if os.path.exists(f'{D}/final3_started_{day}'): final_mail(day)
def sendnow(day=None):
    """user 2026-12-12: 'if I need it immediately from local, run the script and all mails should come'.  bash day24.sh sendnow [DAY]
    DAY = the finished day (default yesterday).  Not mailed yet -> the full 1 AM job now (read sites, close the day, all 4 emails).
    Already mailed -> send the 4 emails again now, same order: ONE MEN ARMY, main (all-in-one), 4 GUN BULLETS, ALL LISTS.
    Never for today (today's sets are not over).  Re-sending never double-scores: every list is scored once, when its new result appears."""
    import time
    today = datetime.date.today().isoformat()
    day = day or (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
    if day >= today: print(f'{day} is not over yet - sendnow is for a finished day (default yesterday)'); return
    if not os.path.exists(f'{LI}/{day}.json'): print('no lists for', day); return
    if not os.path.exists(f'{D}/mailed_final_{day}'):
        print(f'{day}: not mailed yet - running the full nightly job now'); final3_day(day); return
    nxt = (datetime.date.fromisoformat(day) + datetime.timedelta(days=1)).isoformat()
    if os.environ.get('DAY24_FORCE') != '1':                                # user 2026-12-15: a re-send is checked like the 1 AM send
        ok, rep = verify(day, nxt, heal=True)
        if not ok:
            print(f'⛔ {day}: NOT sent - the data check found a problem:\n' + '\n'.join(l for l in rep if l.startswith('❌'))
                  + f'\nCheck the sites yourself; if our numbers are right: DAY24_FORCE=1 bash day24.sh sendnow {day}'); return
        print(f'✅ {day}: data check passed (results = sites, every "after" = chart latest) - sending')
    for name, cmd, ok in (('ONE MEN ARMY', ['tools/oma_mail.py', day], 'ONE MEN ARMY email sent'),
                          ('MAIN (all-in-one)', ['tools/day24_allmail.py', day], 'all-in-one email sent'),
                          ('KK-OC4x4RGUN', ['tools/oc44_mail.py', nxt], 'KK-OC4x4RGUN email sent'),
                          ('KK-PANNA', ['tools/panna_mail.py', nxt], 'KK-PANNA email sent'),
                          ('4 GUN BULLETS', ['tools/gaps_mail.py', nxt], 'GAPS-SUPREME-40 email sent'),
                          ('ALL LISTS', ['tools/mp_seq_mail.py', nxt], 'MANGALPUSHPA + 1-24 email sent'),
                          ('SHUBHODAYAM-MANGALAM', ['tools/shubho_mail.py', nxt], 'SHUBHODAYAM-MANGALAM email sent'),
                          ('EDRPASS OC4x4 ALL 20 SETS', ['tools/edroc_mail.py', nxt], 'EDRPASS OC4x4 email sent'),
                          ('SAGUN', ['tools/sagun_mail.py', nxt], 'SAGUN email sent')):
        for t in range(3):
            try:
                r = subprocess.run([sys.executable] + cmd, capture_output=True, text=True, timeout=900)
                if ok in r.stdout: print(f'✅ {name} email sent'); break
                print(f'{name}: not sent (try {t + 1} of 3)', r.stdout.strip()[-200:], r.stderr.strip()[-200:])
            except Exception as e: print(f'{name}: failed (try {t + 1} of 3)', e)
            time.sleep(20)
        else: print(f'❌ {name} email NOT sent - check internet / ~/.config/day24/send.env'); alert([f'{day}: {name} email NOT sent by "bash day24.sh allmail" after 3 tries'], day)
def confirm(day, text):
    """user 2026-12-20: a set's result missing on the chart -> the day's LIVE result read by hand (app / live box) is recorded here.
    It counts ONLY while the site rows still show nothing for that day; a different site number later still fails the check."""
    f = f'{D}/user_confirmed.json'; U = json.load(open(f)) if os.path.exists(f) else {}
    got = {f'{int(a):02d}': f'{int(b):02d}' for a, b in re.findall(r'set\s*(\d+)\s*[:=]\s*(\d\d?)\b', text, re.I)}
    if not got: print('nothing understood - write it like:  bash day24.sh confirm 2026-12-20 "set 13: 35, set 24: 56"'); return
    bad = [k for k in got if k not in SETS]
    if bad: print('unknown set number(s):', bad); return
    U.setdefault(day, {}).update(got); json.dump(U, open(f, 'w'), indent=1, ensure_ascii=False)
    for k, v in got.items(): print(f'✅ {day} set {k} {NAMES[k]}: {v} saved as YOUR live confirmation (used only while the site shows nothing)')
    print('now:  bash day24.sh allmail ' + day + '   (checks again and sends every email)')
def final3():
    """1:00 AM (timer, user 2026-12-08: no hourly emails, no reading the sites all day - ONE check at 1 AM, then ONE email).
    For every recent day not mailed yet (oldest first; covers a laptop that was off or asleep): read the sites once, close the day
    (** for sets still missing), daily copied-block check, then the one email (final + Team A + EDRPASS/SPL + TARA DP + MANGALPUSHPA
    + review + 4 PDF sheets) and the next day's lists.  Persistent timer: if the laptop sleeps at 1 AM it runs right after it wakes."""
    days = sorted(os.path.basename(f)[:-5] for f in glob.glob(f'{LI}/20??-??-??.json'))
    today = datetime.date.today().isoformat()
    todo = [d for d in days[-3:] if d < today and not os.path.exists(f'{D}/mailed_final_{d}')]
    todo2 = [d for d in days[-3:] if d < today and os.path.exists(f'{D}/final3_started_{d}') and not os.path.exists(f'{D}/mailed_final_{d}')]
    if not todo and not todo2: print('all days mailed - nothing to do'); return
    import socket, time                                                    # user 2026-12-15: run by itself whenever the laptop is on - right after
    for _ in range(40):                                                    # wake-up the internet may not be up yet: wait up to 10 min (DNS only, no visit)
        try: socket.getaddrinfo('dpbossss.com', 443); socket.getaddrinfo('smtp.gmail.com', 465); break
        except OSError: time.sleep(15)
    else: print('no internet after 10 minutes - next hourly try'); return
    for day in todo: final3_day(day)
    for day in days[-3:]:                                                  # batch started but the email failed -> try again
        if day < today and os.path.exists(f'{D}/final3_started_{day}') and not os.path.exists(f'{D}/mailed_final_{day}'): final_mail(day)
def final3_day(day):
    import time
    for t in range(4):                                                     # a site not read is checked again (up to 4 reads, 3 min apart) before **
        if os.path.exists(f'{D}/last_fetch.json'): os.remove(f'{D}/last_fetch.json')   # no 15-minute pause at 3 AM
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf): score(day, 'site', quiet=True)
        out = buf.getvalue(); print(out[-1500:])
        T = json.load(open(f'{LI}/{day}.json')); left = [s for s in SETS if T[s].get('result') is None]
        bad = [s for s in left if any(l.startswith(f'set {s}') and 'not read' in l for l in out.splitlines())]
        if not bad: break
        if t == 3: alert([f'set {x}: site could not be read at the 1 AM check - closed as **; send it yourself if you have it' for x in bad], day); break
        print(f'sets {" ".join(bad)}: site not read - checking again in 3 minutes'); time.sleep(180)
    open(f'{D}/final3_started_{day}', 'w').write(datetime.datetime.now().isoformat())
    T = json.load(open(f'{LI}/{day}.json')); left = [s for s in SETS if T[s].get('result') is None]
    now = datetime.datetime.now(); dupcheck(now.date().isoformat(), now, day)
    if left: print(f'closing {day} at 1 AM: no result for sets {" ".join(left)}'); score(day, ' '.join(f'{s}=**' for s in left), quiet=True)
    try:                                                                   # user 2026-12-15: the 7 extra charts were never scored at 1 AM ('waiting')
        lf = f'{D}/last_fetch.json'; last = json.load(open(lf)) if os.path.exists(lf) else {}
        for x in EXTRA: last.pop(x, None)
        json.dump(last, open(lf, 'w')); X = score_extra(day)
        print(f"extra charts scored for {day}: {sum(r.get('result') is not None for r in X.values())} of {len(X)}")
    except Exception as e: print('extra charts not scored:', e)
    print(f'{datetime.datetime.now():%H:%M} {day} - 1 AM check: one email'); final_mail(day)
def dupcheck(today, now, day):
    """Once a day: no chart may hold a copied block (Set 22, 2026-12-08)."""
    dc = f'{D}/dupcheck_{today}'
    if not os.path.exists(dc):                                                  # once a day: a chart must never hold a copied block (Set 22, 2026-12-08)
        open(dc, 'w').write(now.isoformat()); bad = []
        for s in SETS:
            t = results(s); seen = set(); k = 0
            for i in range(len(t) - 6):
                w = tuple(t[i:i + 7]); k += w in seen; seen.add(w)
            if k > 0.01 * max(1, len(t)): bad.append(f'set {s}: chart has a copied block ({k} repeated 7-result runs) - the 40 would be built from doubled history; check the site/chart')
        for xf in sorted(glob.glob(f'{D}/extra/X*.txt')):                       # the 7 extra charts too (Super King Night, 2026-12-08)
            t = re.findall(r'\b\d\d\b', open(xf).read()); seen = set(); k = 0
            for i in range(len(t) - 6):
                w = tuple(t[i:i + 7]); k += w in seen; seen.add(w)
            if k: bad.append(f'extra chart {os.path.basename(xf)[:-4]}: copied block ({k} repeated 7-result runs) - check the site/chart')
        if bad: alert(bad, day)
def cron():
    """Hourly (crontab): read the sites, close yesterday at a new day, make today's lists, email the table if anything changed."""
    import hashlib, contextlib, io
    now = datetime.datetime.now(); today = now.date().isoformat()
    days = sorted(os.path.basename(f)[:-5] for f in glob.glob(f'{LI}/20??-??-??.json'))
    if not os.path.exists(f'{LI}/{today}.json'):
        prev = [d for d in days if d < today]
        if prev:
            p = prev[-1]; score(p, 'site')                                   # last chance for late results
            T = json.load(open(f'{LI}/{p}.json'))
            left = [s for s in SETS if T[s].get('result') is None]
            if left and now.hour >= 6: print(f'closing {p}: no result for sets {" ".join(left)}'); score(p, ' '.join(f'{s}=**' for s in left))
            if now.hour >= 6: final_mail(p)
        if not os.path.exists(f'{LI}/{today}.json') and now.hour >= 6: print(f'making the lists for {today}'); make(today)
    day = today if os.path.exists(f'{LI}/{today}.json') else (days[-1] if days else None)
    if not day: return
    if day == today and now.hour >= 6 and not os.path.exists(f'{D}/mailed_entry_{today}'):   # morning entry sheet, once a day
        r = subprocess.run([sys.executable, 'tools/day24_entry.py', today], capture_output=True, text=True); print(r.stdout.strip(), r.stderr.strip()[-300:])
        if 'sent' in r.stdout: open(f'{D}/mailed_entry_{today}', 'w').write(now.isoformat())
    if now.hour >= 6 and not os.path.exists(f'{D}/spl_morning_{today}'):        # SPL morning run: late night results + picks for every chart, once a day
        open(f'{D}/spl_morning_{today}', 'w').write(now.isoformat())
        try:
            rs = subprocess.run([sys.executable, 'tools/spl_daily.py', 'run'], capture_output=True, text=True, timeout=2400); print(rs.stdout.strip(), rs.stderr.strip()[-300:])
        except Exception as e: print('SPL run failed:', e)
    dupcheck(today, now, day)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): score(day, 'site')
    print(buf.getvalue()); alert(problems(buf.getvalue()), day)
    T = json.load(open(f'{LI}/{day}.json'))
    # day complete -> final batch now goes at 3:00 AM (final3, user 2026-12-06); the 6 AM close above stays as a fallback
    sig = hashlib.md5(json.dumps([day, [T[s].get('result') for s in SETS], [v.get('result') for v in T.get('extras', {}).values()]]).encode()).hexdigest()
    st = f'{D}/cron_last_mail.txt'
    same = os.path.exists(st) and open(st).read() == sig                    # user 2026-12-03: mail EVERY hour and on wake, even if nothing is new
    r = subprocess.run([sys.executable, 'tools/day24_send.py', day, '--mail-only'] + (['--no-new'] if same else []), capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr.strip())
    if 'sent' in r.stdout: open(st, 'w').write(sig)
if __name__ == '__main__':
    a = sys.argv[1:]; today = datetime.date.today().isoformat()
    if not a or a[0] == 'status': status()
    elif a[0] == 'add': append(f'{int(a[1]):02d}', a[2:]); print(f'set {int(a[1]):02d}: now ends', ' '.join(results(f"{int(a[1]):02d}")[-5:]))
    elif a[0] == 'sync': print(sync(f'{int(a[1]):02d}', ' '.join(a[2:])))
    elif a[0] == 'show': show(a[1] if len(a) > 1 else today)
    elif a[0] == 'sendnow': sendnow(a[1] if len(a) > 1 else None)
    elif a[0] == 'confirm': confirm(a[1], ' '.join(a[2:]))
    elif a[0] == 'check':                                  # user 2026-12-20: data check only, sends nothing
        dy = a[1] if len(a) > 1 and a[1] else (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
        ok, rep = verify(dy, (datetime.date.fromisoformat(dy) + datetime.timedelta(days=1)).isoformat(), heal=False)
        print('\n'.join(rep)); print(('✅ ' if ok else '⛔ ') + f'{dy}: data check ' + ('PASSED - emails can go' if ok else 'found a problem - nothing would be sent'))
    elif a[0] == 'watch': watch()
    elif a[0] == 'final3': print(f'===== {datetime.datetime.now():%Y-%m-%d %H:%M} final3'); final3()
    elif a[0] == 'cron': print(f'===== {datetime.datetime.now():%Y-%m-%d %H:%M}'); cron()
    elif a[0] == 'tally': tally(); print(open(f'{D}/tracker.md').read())
    elif a[0] == 'site': score(a[1] if len(a) > 1 else today, 'site')
    elif a[0] == 'extra': make_extra(a[1] if len(a) > 1 else today); show_extra(a[1] if len(a) > 1 else today)
    elif a[0] == 'showA': show(a[1] if len(a) > 1 else today, 'A')
    elif a[0] == 'make': make(a[1] if len(a) > 1 else today)
    elif a[0] == 'ocfill': oc_fill(a[1] if len(a) > 1 else today)
    elif a[0] == 'get16': get16_fill(a[1] if len(a) > 1 else today)
    elif a[0] == 'oldfill': old_fill(a[1] if len(a) > 1 else today)
    elif a[0] == 'score':
        score(a[1], ' '.join(a[2:]))
