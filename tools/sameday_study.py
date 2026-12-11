"""Same-day family study, step 2: does the EARLIER set's result of the same day say anything about the LATER set's result?
Families (earlier -> later): Raja Rani 01->07->22, Sridevi 02->14, Star 03->10->16, Maharani 04->13->24, Time Bazar 05->18,
Madhur 06->15, Milan 08->19, Rajdhani 09->20, Supreme 11->17, Kalyan 12->21, plus all other earlier->later pairs.
Relations of later result to earlier result; real same-date rate vs control = same weekday 1-4 weeks apart (keeps the
charts' own number habits).  Only dates where the pair's holiday closures agree (aligned) are used."""
import os, sys, datetime, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sameday_align import dated, d
DT = {s: dated(s) for s in d.SETS}
FAM = [('01', '07'), ('07', '22'), ('01', '22'), ('02', '14'), ('03', '10'), ('10', '16'), ('03', '16'), ('04', '13'), ('13', '24'), ('04', '24'),
       ('05', '18'), ('06', '15'), ('08', '19'), ('09', '20'), ('11', '17'), ('12', '21')]
cut = lambda x: (x + 5) % 10
REL = {'same number': lambda a, b: a == b, 'reverse (xy->yx)': lambda a, b: b == (a % 10) * 10 + a // 10,
       'same OPEN digit': lambda a, b: a // 10 == b // 10, 'same CLOSE digit': lambda a, b: a % 10 == b % 10,
       'later OPEN = earlier CLOSE': lambda a, b: b // 10 == a % 10, 'later CLOSE = earlier OPEN': lambda a, b: b % 10 == a // 10,
       'any shared digit': lambda a, b: bool({a // 10, a % 10} & {b // 10, b % 10}),
       'cut of a digit (n+5)': lambda a, b: bool({cut(a // 10), cut(a % 10)} & {b // 10, b % 10}),
       '+-1 number': lambda a, b: abs(a - b) == 1, 'same jodi total (sum%10)': lambda a, b: (a // 10 + a % 10) % 10 == (b // 10 + b % 10) % 10}
def aligned_dates(a, b):
    """dates whose +-14-day window has holiday ** agreeing better at shift 0 than at +-1 (simple local check)."""
    A, B = DT[a], DT[b]; com = sorted(set(A) & set(B)); good = set()
    H = lambda X, t: X.get(t) == '**'
    for t in com:
        win = [t + datetime.timedelta(days=k) for k in range(-60, 61)]
        s0 = sum(H(A, x) and H(B, x) for x in win); s1 = sum(H(A, x) and H(B, x + datetime.timedelta(days=1)) for x in win); s2 = sum(H(A, x) and H(B, x - datetime.timedelta(days=1)) for x in win)
        if s0 >= max(s1, s2): good.add(t)
    return good
def study(pairs, label):
    real = collections.Counter(); ctl = collections.Counter(); nr = nc = 0
    for a, b in pairs:
        A, B = DT[a], DT[b]; G = aligned_dates(a, b)
        for t in G:
            va, vb = A.get(t), B.get(t)
            if not (va and vb and va.isdigit() and vb.isdigit()): continue
            va, vb = int(va), int(vb); nr += 1
            for k, f in REL.items(): real[k] += f(va, vb)
            for w in (-28, -21, -14, -7, 7, 14, 21, 28):
                u = A.get(t + datetime.timedelta(days=w))
                if u and u.isdigit():
                    nc += 1
                    for k, f in REL.items(): ctl[k] += f(int(u), vb)
    print(f'\n### {label}: {nr} same-day pairs (aligned dates only)\n\n| relation | same day | control (other weeks) | lift |\n|---|---|---|---|')
    for k in REL:
        r, c = real[k] / max(nr, 1), ctl[k] / max(nc, 1)
        se = (c * (1 - c) / max(nr, 1)) ** .5
        print(f'| {k} | {100*r:.2f}% | {100*c:.2f}% | {r/c if c else 0:.2f}x (z {(r-c)/se if se else 0:+.1f}) |')
study(FAM, 'FAMILIES (Day -> Night of the same market)')
for a, b in FAM: study([(a, b)], f'{a} {d.NAMES[a]} -> {b} {d.NAMES[b]}')
