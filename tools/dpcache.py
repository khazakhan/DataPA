"""ONE VISIT per dpboss page (user 2026-12-12: 'only one time you go to this website before releasing the mail').
Every dpboss chart page read by any script (24-set read, SPL, ONE MEN ARMY, TARA DP, MANGALPUSHPA, Maharani mid-day) is kept
for 2 hours in ~/.cache/datascinceanal/dpcache, so one email run reads each page once.  dpboss mirrors (dpbossss.com, dpbosse.mobi,
dpbosss.media) are accepted only for the SAME page path; every reader still checks that the latest results line up before taking a result.
NOT accepted: dpbossme.com (checked 2026-12-12: its pages are /jodi-chart-record/<name> without .php and their numbers DIFFER from
ours, e.g. Maharani Day week of 30 Nov: dpbossme '** 70 96 43 98 18' v ours/dpbosse.mobi '46 37 14 06 72 81 21'; Sets 02/13/24 0 line-ups)."""
import os, re, time, hashlib
from urllib.parse import urlparse
DIR = os.path.expanduser('~/.cache/datascinceanal/dpcache'); TTL = 2 * 3600
DP = {'dpbossss.com', 'dpbosse.mobi', 'dpbosss.media', 'dpbossss.mobi'}   # dpbossss.mobi checked 2026-12-13: Sets 12/13/24 line up          # checked mirrors (same numbers); add a new one only after a line-up test
class _M:
    @staticmethod
    def fullmatch(h): return h.removeprefix('www.') in DP
MIRROR = _M
def is_dp(url): return bool(MIRROR.fullmatch(urlparse(url).netloc))
def same_page(url, got):
    a, b = urlparse(url), urlparse(got)
    if got.rstrip('/') == url.rstrip('/'): return True
    return is_dp(url) and bool(MIRROR.fullmatch(b.netloc)) and a.path.rstrip('/') == b.path.rstrip('/')
def _f(url): return os.path.join(DIR, hashlib.md5(urlparse(url).path.encode()).hexdigest() + '.html')
def cached(url):
    if not is_dp(url) or os.environ.get('DPCACHE') == '0': return None
    f = _f(url)
    if os.path.exists(f) and time.time() - os.path.getmtime(f) < TTL: return open(f, encoding='utf-8').read()
    return None
def store(url, text):
    if is_dp(url): os.makedirs(DIR, exist_ok=True); open(_f(url), 'w', encoding='utf-8').write(text)
