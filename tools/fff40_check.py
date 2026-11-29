"""FFF-40 = Fire-Flame-From 40 (user 2026-11-29): FINAL 2 OPEN x CLOSE grid of 40 numbers, built like the live
FFF 30 (= OPEN 6 x CLOSE 5).  Shapes tested: OPEN 8 x CLOSE 5 (main), OPEN 5 x CLOSE 8, OPEN 4 x CLOSE 10.
Every round of the 24 sets: rate, sets passing per day (last 100 days), last 3 days, 7-result blocks.
Usage: python3 tools/fff40_check.py <f4deep.pkl>"""
import sys, pickle
D = pickle.load(open(sys.argv[1], 'rb'))
by = {}
for d in D: by.setdefault(d['k'], []).append(d)
SH = [('FFF 30 = OPEN 6 x CLOSE 5 (live)', 6, 5), ('FFF-40 = OPEN 8 x CLOSE 5', 8, 5), ('FFF-40 = OPEN 5 x CLOSE 8', 5, 8), ('FFF-40 = OPEN 4 x CLOSE 10', 4, 10)]
print('| List | every round | chance | last day | 2nd day | 3rd day | avg sets/day (100 days) | best day | days 18+ | days 12+ | 7-block avg sets |\n|---|---|---|---|---|---|---|---|---|---|---|')
for nm, no, nc in SH:
    hit = lambda d: d['res'] // 10 in d['o'][:no] and d['res'] % 10 in d['c'][:nc]
    allr = sum(hit(d) for d in D) / len(D)
    days = [sum(hit(L[-b]) for L in by.values()) for b in range(1, 101)]
    blk = [sum(any(hit(x) for x in L[len(L) - 7 * b:len(L) - 7 * (b - 1)]) for L in by.values()) for b in range(1, 21)]
    print(f'| {nm} | {100*allr:.2f}% | {no*nc}% | {days[0]} | {days[1]} | {days[2]} | {sum(days)/100:.2f} (chance {0.24*no*nc:.1f}) | {max(days)} | {sum(x>=18 for x in days)} | {sum(x>=12 for x in days)} | {sum(blk)/20:.1f} |')
