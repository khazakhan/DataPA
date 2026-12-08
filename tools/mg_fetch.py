"""mangalgames.com jodi charts -> spl/charts/mg_<slug>.txt (one 2-digit result or ** per line, oldest first).
(jodichart.online was checked 2026-12-08: all 49 markets are dpboss copies we already have, so it is not read.)
Usage: python3 tools/mg_fetch.py"""
import os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from sptd_fetch import get, text, toks
idx = get('https://mangalgames.com/')
for slug, uid in sorted(set(re.findall(r'href="/charts/main/([^"]+)-jodi-chart/([^"]+)"', idx))):
    try:
        body = text(get(f'https://mangalgames.com/charts/main/{slug}-jodi-chart/{uid}')).split('Go to Bottom', 1)[-1]
        v = toks(body.split('Go to Top', 1)[0])
        while v and v[-1] == '**': v.pop()                      # trailing future blanks
        if len(v) < 100: print('mg', slug, 'too short', len(v), flush=True); continue
        open(f'spl/charts/mg_{slug}.txt', 'w').write('\n'.join(v) + '\n'); print('mg', slug, len(v), flush=True)
    except Exception as e: print('mg', slug, 'FAILED', e, flush=True)
