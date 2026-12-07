"""OPS-4 (user idea 2026-12-08): the operation that turns 'after' into the result = (open digit step, close digit step) mod 10.
Find the last 3 operations of a set, look for the same 3-operation pattern earlier in its history, count which operation came NEXT,
and apply the 4 most-voted next operations to today's 'after' -> 4 numbers (backoff: most common operations overall).
Fair test 2026-12-08 on Sets 1-24 (only earlier data each time): newest 300 per set 5.12%, older 600 per set 4.50% (z +3.1); chance 4%.
Usage: python3 tools/ops4.py [DAY]"""
import sys, os, json, collections, datetime
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
def op(a, b): return ((b // 10 - a // 10) % 10, (b % 10 - a % 10) % 10)
def ap(a, o): return ((a // 10 + o[0]) % 10) * 10 + (a % 10 + o[1]) % 10
def ops4(hist, k=3):
    """hist = results so far (ints, oldest first) -> (4 numbers, last k ops, [(op, votes)])"""
    ops = [op(hist[j - 1], hist[j]) for j in range(1, len(hist))]; key = tuple(ops[-k:]); v = collections.Counter()
    for j in range(k, len(ops)):
        if tuple(ops[j - k:j]) == key: v[ops[j]] += 1
    top = v.most_common(4)
    for o, _ in collections.Counter(ops).most_common():
        if len(top) >= 4: break
        if o not in [x for x, _ in top]: top.append((o, 0))
    return [ap(hist[-1], o) for o, _ in top[:4]], key, top[:4]
if __name__ == '__main__':
    a = sys.argv; sys.argv = ['x']
    import importlib.util as u; sp = u.spec_from_file_location('d', 'tools/day24.py'); d = u.module_from_spec(sp); sp.loader.exec_module(d); sys.argv = a
    DAY = a[1] if len(a) > 1 else datetime.date.today().isoformat(); T = json.load(open(f'day24/lists/{DAY}.json'))
    fmt = lambda o: f'{"+" if o[0] <= 5 else "-"}{o[0] if o[0] <= 5 else 10 - o[0]}/{"+" if o[1] <= 5 else "-"}{o[1] if o[1] <= 5 else 10 - o[1]}'
    print(f'OPS-4 for {DAY}  (op = open digit step / close digit step)')
    for s in d.SETS:
        r = T[s]; h = [int(x) for x in d.results(s)[:r['n_results']]]
        nums, key, top = ops4(h)
        inL = [n for n in nums if n in r['list']]; res = r.get('result')
        hit = '' if res in (None, '**') else (' PASS' if int(res) in nums else ' miss') + f' (result {res})'
        print(f"Set {s} {d.NAMES.get(s, '')[:16]:16s} after {r['after']}  last ops {' '.join(fmt(o) for o in key)}  ->  "
              f"{'  '.join(f'{n:02d}' for n in nums)}   (in SUPREME-40: {' '.join(f'{n:02d}' for n in inL) or '-'}){hit}")
