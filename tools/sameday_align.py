"""Same-day family study, step 1 (user 2026-12-11 'more passes from which area'): put every set's results on calendar
dates by walking back from Thu 10 Dec 2026 over its open weekdays (7-day: all; 6-day: Mon-Sat; 5-day: Mon-Fri), ** = a
closed open-day.  Alignment check: holiday ** of two sets should fall on the same dates (peak at shift 0)."""
import os, sys, re, json, datetime, collections
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
import importlib.util as _u
_sp = _u.spec_from_file_location('day24', 'tools/day24.py'); d = _u.module_from_spec(_sp); _a = sys.argv; sys.argv = ['x']; _sp.loader.exec_module(d); sys.argv = _a
W6 = {'09', '12', '15', '18', '19'}; W5 = {'20', '21', '23'}
END = datetime.date(2026, 12, 10)
def dated(s):
    toks = [t for r in d.rows(s) for t in r if re.fullmatch(r'\d\d|\*\*', t)]
    while toks and toks[-1] == '**': toks.pop()
    days = set(range(7)) - ({6} if s in W6 else {5, 6} if s in W5 else set())
    out = {}; t = END
    for tok in reversed(toks):
        while t.weekday() not in days: t -= datetime.timedelta(days=1)
        out[t] = tok; t -= datetime.timedelta(days=1)
    return out
if __name__ == '__main__':
    DT = {s: dated(s) for s in d.SETS}
    for s in d.SETS: print(s, min(DT[s]), len(DT[s]), 'last', DT[s][max(DT[s])], end=' | ')
    print()
    # holiday coincidence vs shift
    tot = collections.Counter()
    for a in d.SETS:
        ha = {t for t, v in DT[a].items() if v == '**' and t.weekday() < 5}
        for b in d.SETS:
            if a >= b: continue
            hb = {t for t, v in DT[b].items() if v == '**' and t.weekday() < 5}
            for sh in range(-7, 8): tot[sh] += len({x + datetime.timedelta(days=sh) for x in ha} & hb)
    print('holiday ** coincidences by shift (days):', dict(sorted(tot.items())))
