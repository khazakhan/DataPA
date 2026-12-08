import json, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
T = [('50%+ (best)','#008a17','#e3f4e6','BEST'),('45-50%','#257de0','#e6f0fc','GOOD'),('40-45%','#d99400','#fdf4dc','AVERAGE'),('below 40% (chance)','#ec4647','#fde8e8','WEAK')]
tier = lambda m: T[0] if m >= .5 else T[1] if m >= .45 else T[2] if m >= .40 else T[3]
def draw(rows, title, sub, note, out):
    TXT, SUB = '#191919', '#666666'; n = len(rows)
    fig, ax = plt.subplots(figsize=(13, 2.2 + 0.62 * n + 1.6), dpi=170)
    for i, (nm, h) in enumerate(rows):
        k = len(h); m = sum(h) / k; a = sum(h[:k // 2]) / (k // 2); b = sum(h[k // 2:]) / (k - k // 2); t = tier(m); y = n - 1 - i
        l30 = sum(h[-30:]); l7 = ''.join('✓' if x else '·' for x in h[-7:])
        ax.axhspan(y - 0.42, y + 0.42, color=t[2], zorder=0.6, lw=0)
        ax.plot([min(a, b) * 100, max(a, b) * 100], [y, y], color=t[1], lw=2, alpha=.6, solid_capstyle='round', zorder=2)
        ax.plot([a * 100, b * 100], [y, y], 'o', ms=5, mfc='white', mec=t[1], mew=1.5, zorder=3)
        ax.plot(m * 100, y, 'o', ms=12, color=t[1], mec='white', mew=2, zorder=4)
        ax.text(m * 100, y + 0.3, f'{100*m:.1f}%', ha='center', va='bottom', fontsize=9, color=TXT, fontweight='bold')
        ax.text(16.2, y, f'#{i+1}', ha='left', va='center', fontsize=10, color=SUB, family='DejaVu Sans Mono')
        ax.text(18.3, y, nm, ha='left', va='center', fontsize=11, color=TXT, fontweight='bold')
        ax.text(66, y, t[3], ha='center', va='center', fontsize=9, color=t[1] if t is not T[2] else '#8a5e00', fontweight='bold')
        ax.text(71.5, y, f'{l30}/30', ha='center', va='center', fontsize=10, color=TXT)
        ax.text(78, y, l7, ha='center', va='center', fontsize=11, color=TXT, family='DejaVu Sans')
    for x, lab in ((71.5, 'Last 30'), (78, 'Last 7\n(✓ pass · miss)')): ax.text(x, n - 0.4, lab, ha='center', va='bottom', fontsize=9, color=SUB)
    ax.axvline(40, color='#9c9c9c', lw=1.5, ls=(0, (4, 3)), zorder=1); ax.text(40, n - 0.4, 'chance 40%', ha='center', va='bottom', fontsize=9, color=SUB)
    ax.set_xlim(16, 82); ax.set_ylim(-0.7, n + 0.5); ax.set_xticks(range(30, 61, 10)); ax.set_xticklabels([f'{v}%' for v in range(30, 61, 10)], color=SUB)
    ax.set_yticks([]); ax.grid(axis='x', color='#e6e6e6', lw=.8); ax.set_axisbelow(True)
    for s in ax.spines.values(): s.set_visible(False)
    H = 2.2 + 0.62 * n + 1.6
    fig.text(.04, 1 - .45 / H, title, fontsize=17, fontweight='bold', color=TXT); fig.text(.04, 1 - .8 / H, sub, fontsize=10.5, color=SUB)
    L = [Line2D([], [], marker='o', ls='', ms=10, color=t[1], label=t[0]) for t in T] + [Line2D([], [], marker='o', ls='-', ms=5, mfc='white', mec='#666', color='#999', label='older 75 – newer 75')]
    fig.legend(handles=L, loc='upper left', bbox_to_anchor=(.04, 1 - 1.0 / H), ncol=5, frameon=False, fontsize=9.5)
    fig.text(.04, .25 / H, note, fontsize=9.5, color=SUB)
    plt.subplots_adjust(left=.04, right=.97, top=1 - 1.75 / H, bottom=1.0 / H); plt.savefig(out, facecolor='white'); print(out)
H = json.load(open('/home/khazakhan/DataScinceAnal/spl/sptd_test_40.json'))['hits']
R = [('DP220 Main Matka Day', H['p2_main-matka-day']['model']), ('Tara567 Kamal Night', H['tr_kamal-night']['model']), ('DP220 Big Bazar', H['p2_big-bazar']['model']),
     ('Tara567 Andhra Night', H['tr_andhra-night']['model']), ('Tara567 Andhra Day', H['tr_andhra-day']['model']), ('Tara567 Andhra Morning', H['tr_andhra-morning']['model'])]
draw(R, 'SPECIAL SET TARA DP · TOP 3 + Tara Andhra 3 (40 numbers each)',
     'Fair test: newest 150 results of each chart held out and replayed like live · tara567 + dpboss220patti · checked 08 Dec 2026',
     'Honest: the TOP 3 were chosen on these same 150 results; best-chart picks fell back to about 41% on unseen rounds (chance 40%). Andhra 3 = your choice.\nNo chart passes every day. In the daily email from 09 Dec with a live PASS / miss tally.',
     '/home/khazakhan/Downloads/SPECIAL_SET_TARA_DP_2026-12-08.png')
P = json.load(open('/home/khazakhan/DataScinceAnal/spl/chart_pick_test.json'))['hits']
R = [('Mangal Day', P['dp_mangal-day']['h40']), ('Pushpa Day (mangalgames)', P['mg_pushpa-day']['h40']), ('Mangal Night', P['dp_mangal-night']['h40'])]
draw(R, 'MANGALPUSHPA · Mangal Day · Pushpa Day · Mangal Night (40 numbers each)',
     'Fair test: newest 150 results of each chart held out and replayed like live · best 3 of 15 (mangalgames + all Mangal + all Mahadevi) · 08 Dec 2026',
     'Honest: chosen on the older 75 they held 45.8% on the unseen newer 75 (chance 40%) - expect about 45-48%, not 50%+.\nNo chart passes every day. In the daily email from 09 Dec with a live PASS / miss tally.',
     '/home/khazakhan/Downloads/MANGALPUSHPA_2026-12-08.png')
