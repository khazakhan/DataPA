"""SPECIAL SET TARA DP: gently download the jodi charts of tara567.com (25 charts) and dpboss220patti.com (tbl 1-60).
Writes spl/charts/tr_<slug>.txt and spl/charts/p2_<slug>.txt, one 2-digit result or ** per line, oldest first.
Usage: python3 tools/sptd_fetch.py [tr|p2|all]"""
import sys, os, re, time, html as H, urllib.request
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'}
def get(url):
    sys.path.insert(0, os.path.abspath('tools'))                # cwd = project folder (chdir at the top)
    import dpcache; c = dpcache.cached(url)                  # one visit per dpboss page per email run (user 2026-12-12)
    if c: return c
    for a in range(2):
        try:
            time.sleep(2.5); t = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode('utf-8', 'ignore')
            dpcache.store(url, t); return t
        except Exception:
            if a: raise
            time.sleep(30)
def text(t):
    t = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S | re.I)
    return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', t)))
def toks(s): return [v if re.fullmatch(r'\d\d', v) else '**' for v in s.split() if re.fullmatch(r'\d\d|\*\*|\d\*|\*\d', v)]
def save(f, v, tag):
    if len(v) < 100: print(tag, 'too short', len(v), flush=True); return
    open(f, 'w').write('\n'.join(v) + '\n'); print(tag, len(v), flush=True)
if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if which in ('tr', 'all'):
        idx = get('https://www.tara567.com/charts/app')
        for s in sorted(set(re.findall(r'href="/mrecords/([^"]+)-jodi-chart"', idx))):
            slug = s.replace('%20', '-')
            try:
                body = text(get(f'https://www.tara567.com/mrecords/{s}-jodi-chart'))
                body = body.split('Go to Bottom', 1)[-1].split('Facebook', 1)[0]
                save(f'spl/charts/tr_{slug}.txt', toks(body), 'tr ' + slug)
            except Exception as e: print('tr', slug, 'FAILED', e, flush=True)
    if which in ('p2', 'all'):
        for n in range(1, 61):
            try:
                t = text(get(f'https://www.dpboss220patti.com/220patti-chart.php?tbl={n}'))
                m = re.search(r'Go To Bottom (.+?) CHART (.*?) Go To Top', t)
                if not m: print('p2', n, 'no chart', flush=True); continue
                slug = re.sub(r'[^a-z0-9]+', '-', m.group(1).strip().lower()).strip('-')
                save(f'spl/charts/p2_{slug}.txt', toks(m.group(2)), f'p2 {n} {slug}')
            except Exception as e: print('p2', n, 'FAILED', e, flush=True)
