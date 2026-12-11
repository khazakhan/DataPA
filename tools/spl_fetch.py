"""SPL: gently download every chart. dpbossss jodi charts -> spl/charts/dp_<slug>.txt (one 2-digit result or ** per line, in order);
lottoluck results (30 days) -> spl/charts/ll_<slug>.txt.  Usage: python3 tools/spl_fetch.py [dp|ll|all] [--only-missing]"""
import sys, os, re, time, html as H, urllib.request, datetime
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36', 'Accept': 'text/html', 'Accept-Language': 'en-US,en;q=0.9'}
PAUSE = 2.5
def get(url):
    for a in range(2):
        try:
            time.sleep(PAUSE); r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60)
            from urllib.parse import urlparse   # 2026-12-12: dpbossss.com -> same page on dpbosse.mobi is fine (mirror)
            a, b = urlparse(url), urlparse(r.geturl())
            if r.geturl().rstrip('/') != url.rstrip('/') and not (a.netloc == 'dpbossss.com' and b.netloc in ('dpbosse.mobi', 'www.dpbosse.mobi', 'dpbosss.media', 'www.dpbosss.media') and a.path == b.path):
                raise RuntimeError('redirect ' + r.geturl())
            return r.read().decode('utf-8', 'ignore')
        except Exception as e:
            if a: raise
            time.sleep(30)
def dp(slug):
    t = get(f'https://dpbossss.com/jodi-chart-record/{slug}.php'); t = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S | re.I); out = []
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', t, flags=re.S | re.I):
        c = [H.unescape(re.sub(r'<[^>]+>', '', v)).strip() for v in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, flags=re.S | re.I)]
        out += [v if re.fullmatch(r'\d\d', v) else '**' for v in c if re.fullmatch(r'\d\d|\*\*|\d\*|\*\d', v)]
    return out
def ll(slug):
    t = get(f'https://www.lottoluck.asia/indian-lottery/{slug}/results'); s = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S); s = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s))
    s = s.split('result chart', 1)[-1]
    got = re.findall(r'(\w{3}, \d{1,2} \w{3}, \d{4}) Open Close Ank Jodi (\S+) (\S+) (\S) - (\S) (\d\d|\S+)', s)
    out = []
    for d, *_x, j in reversed(got):
        out.append(str(datetime.datetime.strptime(d, '%a, %d %b, %Y').date()) + ' ' + (j if re.fullmatch(r'\d\d', j) else '**'))
    return out
which = sys.argv[1] if len(sys.argv) > 1 else 'all'; only = '--only-missing' in sys.argv; os.makedirs('spl/charts', exist_ok=True)
for kind, fn in (('dp', dp), ('ll', ll)):
    if which not in (kind, 'all'): continue
    for slug in open(f'spl/{kind}_slugs.txt').read().split():
        f = f'spl/charts/{kind}_{slug}.txt'
        if only and os.path.exists(f): continue
        try:
            v = fn(slug)
            if len(v) < (100 if kind == 'dp' else 3): print(kind, slug, 'too short', len(v), flush=True); continue
            open(f, 'w').write('\n'.join(v) + '\n'); print(kind, slug, len(v), flush=True)
        except Exception as e: print(kind, slug, 'FAILED', e, flush=True)
print('done', datetime.datetime.now(), flush=True)
