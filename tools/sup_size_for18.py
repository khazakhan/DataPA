"""How many numbers does 18+ of 24 sets EVERY day need? (user 2026-11-30 'target per day 18+ should above always').
Team SUPREME scores (out-of-fold, every set unseen) on all 846 days; for each list size N: per-round pass rate,
average sets / day, share of days with 18+, worst day, vs N random numbers (binomial, independent sets).
Usage: python3 tools/sup_size_for18.py <f4deep.pkl> <oof.npy>"""
import sys, pickle, numpy as np
from math import comb
D = pickle.load(open(sys.argv[1], 'rb')); P = np.load(sys.argv[2])
res = np.array([d['res'] for d in D]); rk = np.array([d['k'] for d in D])
by = {k: np.where(rk == k)[0] for k in range(1, 25)}; ND = min(len(v) for v in by.values())
R = np.argsort(np.argsort(-P, axis=1, kind='stable'), axis=1)[np.arange(len(D)), res]
P18 = lambda p: sum(comb(24, j) * p**j * (1 - p)**(24 - j) for j in range(18, 25))
print(f'{ND} days x 24 sets\n\n| size | pass per round | random | sets/day | days 18+ | random days 18+ | worst day | days below 18 |\n|---|---|---|---|---|---|---|---|')
for N in (40, 50, 60, 65, 70, 75, 80, 85, 88, 90, 92, 95):
    h = R < N; d = np.array([sum(int(h[by[k][-j]]) for k in by) for j in range(1, ND + 1)])
    print(f'| {N} | {100*h.mean():.1f}% | {N}% | {d.mean():.1f} | {100*(d>=18).mean():.1f}% | {100*P18(N/100):.1f}% | {d.min()} | {(d<18).sum()} of {ND} |')
