import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
R = [(16,'Star Night',49.0,48.2,49.8,'3/5'),(1,'Raja Rani Morning',48.3,50.2,46.4,'3/6'),(24,'Maharani Night',48.3,46.1,50.4,'3/5'),
(2,'Sridevi',46.9,46.8,46.9,'2/5'),(7,'Raja Rani Day',46.5,46.3,46.6,'4/5'),(10,'Star Day',46.3,46.3,46.2,'1/5'),
(22,'Raja Rani Night',46.9,49.9,44.0,'4/5'),(13,'Maharani Day',45.9,44.1,47.7,'4/5'),(4,'Maharani',45.3,44.7,45.9,'4/5'),(14,'Sridevi Night',45.0,43.8,46.2,'3/5'),
(6,'Madhur Day',44.2,43.6,44.9,'1/5'),(3,'Star Morning',44.2,42.5,45.8,'0/5'),(5,'Time Bazar',43.9,43.3,44.6,'1/3'),(18,'Night Time Bazar',43.9,43.3,44.5,'4/4'),
(15,'Madhur Night',43.8,44.3,43.4,'2/4'),(12,'Kalyan',43.7,43.7,43.8,'3/4'),(23,'Main Bazar',43.7,42.9,44.5,'0/3'),(21,'Kalyan Night',43.6,42.3,44.9,'1/3'),
(11,'Supreme Day',43.4,42.6,44.1,'2/5'),(8,'Milan Day',43.2,43.7,42.8,'1/3'),(9,'Rajdhani Day',43.1,43.9,42.3,'1/4'),(17,'Supreme Night',43.0,43.3,42.8,'3/5'),
(19,'Milan Night',42.9,43.3,42.5,'1/4'),(20,'Rajdhani Night',42.4,43.1,41.6,'2/3')]
T = [('TOP 6 – best & steady in both halves','#008a17',6,'#e3f4e6'),('GOOD – above average','#257de0',4,'#e6f0fc'),('AVERAGE','#d99400',9,'#fdf4dc'),('WEAKEST (still above chance)','#ec4647',5,'#fde8e8')]
tier = []; [tier.extend([t]*n) for t in T for _ in [0]] if False else None
tier = sum(([t]*t[2] for t in T), [])
TXT, SUB, GRID = '#191919', '#666666', '#e6e6e6'
fig, ax = plt.subplots(figsize=(13, 12.5), dpi=170); fig.patch.set_facecolor('white')
n = len(R)
for i, ((s, nm, m, a, b, lv), t) in enumerate(zip(R, tier)):
    y = n - 1 - i
    ax.axhspan(y - 0.45, y + 0.45, color=t[3], zorder=0.6, lw=0)
    ax.plot([min(a, b), max(a, b)], [y, y], color=t[1], lw=2, alpha=0.55, solid_capstyle='round', zorder=2)
    ax.plot([a, b], [y, y], 'o', ms=5, mfc='white', mec=t[1], mew=1.5, zorder=3)
    ax.plot(m, y, 'o', ms=11, color=t[1], mec='white', mew=2, zorder=4)
    ax.text(m, y + 0.38, f'{m:.1f}%', ha='center', va='bottom', fontsize=8.5, color=TXT, fontweight='bold' if i < 6 else 'normal')
    ax.text(33.6, y, f'#{i+1:<2d}', ha='left', va='center', fontsize=10, color=SUB, family='DejaVu Sans Mono')
    ax.text(34.35, y, f'Set {s:02d}  {nm}', ha='left', va='center', fontsize=10.5, color=TXT, fontweight='bold' if i < 6 else 'normal')
    ax.text(51.0, y, ['TOP 6','GOOD','AVERAGE','WEAKEST'][T.index(t)], ha='center', va='center', fontsize=9, color=t[1] if T.index(t)!=2 else '#8a5e00', fontweight='bold')
    ax.text(52.9, y, lv, ha='center', va='center', fontsize=10, color=SUB)
ax.axvline(40, color='#9c9c9c', lw=1.5, ls=(0, (4, 3)), zorder=1)
ax.text(40, n - 0.35, 'chance 40%', ha='center', va='bottom', fontsize=9, color=SUB)
ax.text(52.9, n - 0.35, 'Live\n(since 03 Dec)', ha='center', va='bottom', fontsize=9, color=SUB)
ax.set_xlim(33.5, 53.8); ax.set_ylim(-0.8, n + 0.6)
ax.set_xticks(range(40, 51, 2)); ax.set_xticklabels([f'{v}%' for v in range(40, 51, 2)], color=SUB, fontsize=10)
ax.set_yticks([]); ax.grid(axis='x', color=GRID, lw=0.8); ax.set_axisbelow(True)
for sp in ax.spines.values(): sp.set_visible(False)
fig.text(0.04, 0.965, 'DAY-24 · Sets 1-24 ranked by SUPREME-40 pass rate (40 numbers)', fontsize=18, fontweight='bold', color=TXT)
fig.text(0.04, 0.943, 'Fair test on every past round (each set predicted by a model that never saw it) · 54,709 rounds · checked 08 Dec 2026',
         fontsize=11, color=SUB)
H = [Line2D([], [], marker='o', ls='', ms=10, color=t[1], label=t[0]) for t in T]
H += [Line2D([], [], marker='o', ls='-', ms=5, mfc='white', mec='#666', color='#999', label='1st half – 2nd half of history')]
fig.legend(handles=H, loc='upper left', bbox_to_anchor=(0.04, 0.935), ncol=3, frameon=False, fontsize=10, labelcolor=TXT)
fig.text(0.04, 0.025, 'Honest: the TOP 6 are a little better, but every set still misses about half the days. Expect the TOP 6 near 46-47% in future '
         '(part of any "best" score is luck).\nLive column = only 3-6 days so far, too few to judge a set. All 24 lists stay - the university counts all 24 every day.',
         fontsize=9.5, color=SUB)
plt.subplots_adjust(left=0.04, right=0.97, top=0.875, bottom=0.075)
out = '/home/khazakhan/Downloads/DAY24_Sets_Ranking_2026-12-08.png'; plt.savefig(out, facecolor='white'); print(out)
