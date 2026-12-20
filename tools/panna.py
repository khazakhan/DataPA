"""🎴 KK-PANNA (user 2026-12-20 'work seriously on open panna and close panna'): for each OPEN 4 / CLOSE 4 digit of
KK-OC4x4RGUN, its 3 most common pannas (all 24 panel charts, both sides).  Study (tools/panna_study.py, panna_routes.py):
within a digit the panna follows a fixed frequency structure (singles 75.6%, triples 0.2%); history/ML added nothing
(12 pannas a side: ML 8.80% v most-common bar 8.77% v chance 5.45% on the newest 10%) -> the transparent frequency list.
Panna digits do not help the OC 4x4 either (final 18.71% v 19.36%).
Usage: python3 tools/panna.py freq      -> tools/panna_freq.json (from spl/panel/setNN.json)
       python3 tools/panna.py show       -> top 3 pannas of each digit"""
import os, sys, json, collections
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
FREQ = 'tools/panna_freq.json'
K = 3


def build_freq():
    import panna_study as ps
    c = collections.Counter()
    for s, seq in ps.seqs().items():
        for o, cl in seq: c[o] += 1; c[cl] += 1
    json.dump({'counts': dict(c), 'n': sum(c.values()), 'made': __import__('datetime').date.today().isoformat()}, open(FREQ, 'w'), indent=0)
    print('saved', FREQ, sum(c.values()), 'pannas')


_C = None
def top(d, k=K):
    """the k most common pannas whose digit sum ends in d."""
    global _C
    if _C is None: _C = json.load(open(FREQ))['counts']
    ps_ = [p for p in _C if sum(int(x) for x in p) % 10 == d]
    return sorted(ps_, key=lambda p: (-_C[p], p))[:k]


COLOUR = {'single': '#d62828', 'double': '#1e8e3e', 'triple': '#1d4ed8'}   # user 2026-12-20: single red, double green, triple blue


def kind(p):
    """single (3 different digits) / double (2 same) / triple (all same)."""
    return {3: 'single', 2: 'double', 1: 'triple'}[len(set(p))]


def chip(p):
    """the panna in its colour (inline style, works in every mail app)."""
    return f'<span style="color:{COLOUR[kind(p)]};font-weight:bold">{p}</span>'


def legend():
    return ('<span style="font:bold 11px Arial,sans-serif">'
            + ' &nbsp; '.join(f'<span style="color:{c}">■ {k.upper()} PANNA</span>' for k, c in COLOUR.items()) + '</span>')


if __name__ == '__main__':
    if sys.argv[1] == 'freq': build_freq()
    elif sys.argv[1] == 'show':
        for d in range(10): print(d, top(d))
