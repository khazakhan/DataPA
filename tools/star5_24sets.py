"""STAR 5 family, ONE day across the 24 sets (user 2026-11-30 'I need only for one day hit ... across 24 sets').
For each set: the chart up to (not including) its last result is run through the full page (DataProcessing.py ->
chat_page -> BHARAT BUILDER 60), the 15 STARs (🟧 Saffron / ⬜ White / 🟩 Green STAR 5) are read off the page,
and the set's last result is checked against each STAR's family (chat_page.FAMILY).  Display / study only.
Usage: python3 tools/star5_24sets.py <workdir> [day=1] [jobs=3]"""
import sys, os, re, json, subprocess
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'tools'); from chat_page import FAMILY
W = sys.argv[1]; DAY = int(sys.argv[2]) if len(sys.argv) > 2 else 1; J = int(sys.argv[3]) if len(sys.argv) > 3 else 3
os.makedirs(W, exist_ok=True)
def one(k):
    toks = open(f'holdout_sets/set{k:02d}.txt').read().split()
    idx = [i for i, t in enumerate(toks) if t.isdigit()]
    cut = idx[-DAY]; res = int(toks[cut]); pre = toks[:cut]
    while pre and not pre[-1].isdigit():   # a blank cell (**) right before the result: the page starts from the last number
        pre.pop()
    f = os.path.join(W, f'set{k:02d}_d{DAY}.txt')
    open(f, 'w').write('\n'.join('    '.join(pre[i:i + 7]) for i in range(0, len(pre), 7)) + '\n')
    out = subprocess.run(['python3', 'tools/chat_page.py', f], capture_output=True, text=True, timeout=1800).stdout   # the final page only
    out = re.sub(r'\x1b\[[0-9;]*m', '', out); open(f.replace('.txt', '_page.txt'), 'w').write(out)
    st = {}
    i0, i1, i2 = out.rfind('STAR 5 pickers:'), out.rfind('⬜ White STAR 5:'), out.rfind('🟩 Green STAR 5:')
    i3 = out.find('\n\n', i2) if i2 >= 0 else -1
    for key, a_, b_ in (('saffron', i0, i1), ('white', i1, i2), ('green', i2, i3)):   # STAR lines wrap: read the whole block
        st[key] = [int(x) for x in re.findall(r'●(\d\d)', out[a_:b_])][:5] if a_ >= 0 and b_ > a_ else []
    return {'set': k, 'ep': int(toks[idx[-DAY - 1]]), 'result': res, **st}
with ThreadPoolExecutor(J) as ex:
    R = list(ex.map(one, range(1, 25)))
json.dump(R, open(os.path.join(W, f'star5_day{DAY}.json'), 'w'))
fam = lambda s: {FAMILY[x] for x in s}
print(f'### STAR 5 family hit, Day {DAY} (Day 1 = last result), 24 sets\n')
print('| Set | EP | Result (family) | 🟧 Saffron | ⬜ White | 🟩 Green | Any of 15 | STAR exact |\n|---|---|---|---|---|---|---|---|')
T = {'saffron': 0, 'white': 0, 'green': 0, 'any': 0, 'exact': 0, 'cover': 0}
for r in R:
    rf = FAMILY[r['result']]; c = []
    for b in ('saffron', 'white', 'green'):
        h = bool(r[b]) and rf in fam(r[b]); T[b] += h
        c.append(('✅ ' if h else '❌ ') + ' '.join(f'{x:02d}' for x in r[b]) if r[b] else '⚠ none')
    a = rf in fam(r['saffron'] + r['white'] + r['green']); e = r['result'] in r['saffron'] + r['white'] + r['green']
    T['any'] += a; T['exact'] += e
    T['cover'] += sum(1 for v in range(100) if FAMILY[v] in fam(r['saffron'] + r['white'] + r['green']))
    print(f"| {r['set']:02d} | {r['ep']:02d} | {r['result']:02d} ({rf}) | " + ' | '.join(c) + f" | {'✅' if a else '❌'} | {'✅' if e else '❌'} |")
print(f"| **Sets hit of 24** | | | **{T['saffron']}** | **{T['white']}** | **{T['green']}** | **{T['any']}** | **{T['exact']}** |")
print(f"\nThe 15 STARs' families cover on average {T['cover']/24:.0f} numbers per set (so 'any of 15' is expected about {T['cover']/24:.0f}% by chance = {T['cover']/100:.1f} of 24 sets).")
