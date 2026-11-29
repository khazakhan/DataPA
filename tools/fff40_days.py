"""🔥 FFF-40 (OPEN 8 x CLOSE 5) passes per day across the 24 sets for the last N days (user 2026-11-29
'calculate FFF-40 passes for last 10 days and no of passes / 24').  Usage: python3 tools/fff40_days.py <f4deep.pkl> [N=10]"""
import sys, pickle
D = pickle.load(open(sys.argv[1], 'rb')); N = int(sys.argv[2]) if len(sys.argv) > 2 else 10
by = {}
for d in D: by.setdefault(d['k'], []).append(d)
hit = lambda d: d['res'] // 10 in d['o'][:8] and d['res'] % 10 in d['c'][:5]
print('| Set | ' + ' | '.join(f'Day -{b}' if b > 1 else 'Last day' for b in range(1, N + 1)) + ' | Passes |\n|---|' + '---|' * (N + 1))
col = [0] * N
for k, L in sorted(by.items()):
    c = []
    for b in range(1, N + 1):
        d = L[-b]; h = hit(d); col[b - 1] += h; c.append(f"✅{d['res']:02d}" if h else f"{d['res']:02d}")
    print(f'| {k:02d} | ' + ' | '.join(c) + f' | {sum(hit(L[-b]) for b in range(1, N + 1))} of {N} |')
print('| **Sets passed / 24** | ' + ' | '.join(f'**{x}/24**' for x in col) + f' | **{sum(col)} of {24*N}** |')
print(f'\nAverage {sum(col)/N:.1f} of 24 sets per day (chance 9.6); best day {max(col)}, lowest {min(col)}; days with 12+: {sum(x >= 12 for x in col)}, 18+: {sum(x >= 18 for x in col)}')
