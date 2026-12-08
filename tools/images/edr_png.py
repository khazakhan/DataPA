import json, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
rows = json.load(open('/tmp/claude-1000/s/261987418315/scratchpad/edr_rows.json'))
nice = lambda c: c.replace('-', ' ').title()
T = [('TOP 5 – best & 50%+ in both halves','#008a17','#e3f4e6','TOP 5'),('GOOD – 45-50%','#257de0','#e6f0fc','GOOD'),
     ('AVERAGE – 40-45%','#d99400','#fdf4dc','AVERAGE'),('WEAKEST – below chance in this check','#ec4647','#fde8e8','WEAKEST')]
def tier(r):
    m, a, b = r[0], r[1], r[2]
    if a >= .5 and b >= .5: return T[0]
    if m >= .45: return T[1]
    if m >= .40: return T[2]
    return T[3]
rows.sort(key=lambda r: (T.index(tier(r)), -r[0], -min(r[1], r[2])))
TXT, SUB = '#191919', '#666666'; n = len(rows)
fig, ax = plt.subplots(figsize=(13, 11), dpi=170)
for i, (m, a, b, c, lv) in enumerate(rows):
    t = tier((m, a, b)); y = n - 1 - i; top = t is T[0]
    ax.axhspan(y - 0.45, y + 0.45, color=t[2], zorder=0.6, lw=0)
    ax.plot([min(a, b)*100, max(a, b)*100], [y, y], color=t[1], lw=2, alpha=0.6, solid_capstyle='round', zorder=2)
    ax.plot([a*100, b*100], [y, y], 'o', ms=5, mfc='white', mec=t[1], mew=1.5, zorder=3)
    ax.plot(m*100, y, 'o', ms=11, color=t[1], mec='white', mew=2, zorder=4)
    ax.text(m*100, y + 0.36, f'{100*m:.1f}%', ha='center', va='bottom', fontsize=8.5, color=TXT, fontweight='bold' if top else 'normal')
    ax.text(-1.5, y, f'#{i+1:<2d}', ha='left', va='center', fontsize=10, color=SUB, family='DejaVu Sans Mono')
    ax.text(2.2, y, nice(c), ha='left', va='center', fontsize=10.5, color=TXT, fontweight='bold' if top else 'normal')
    ax.text(68.5, y, t[3], ha='center', va='center', fontsize=9, color=t[1] if t is not T[2] else '#8a5e00', fontweight='bold')
    ax.text(75, y, f'{lv[0]}/{lv[1]}' if lv[1] else 'new', ha='center', va='center', fontsize=10, color=SUB)
ax.axvline(40, color='#9c9c9c', lw=1.5, ls=(0, (4, 3)), zorder=1)
ax.text(40, n - 0.35, 'chance 40%', ha='center', va='bottom', fontsize=9, color=SUB)
ax.text(75, n - 0.35, 'Live\n(since 04 Dec)', ha='center', va='bottom', fontsize=9, color=SUB)
ax.set_xlim(-1.8, 78.5); ax.set_ylim(-0.8, n + 0.6)
ax.set_xticks(range(20, 65, 10)); ax.set_xticklabels([f'{v}%' for v in range(20, 65, 10)], color=SUB, fontsize=10)
ax.set_yticks([]); ax.grid(axis='x', color='#e6e6e6', lw=0.8); ax.set_axisbelow(True)
for sp in ax.spines.values(): sp.set_visible(False)
fig.text(0.04, 0.962, 'EDRPASS 20 · charts ranked by 40-number pass rate', fontsize=18, fontweight='bold', color=TXT)
fig.text(0.04, 0.938, 'Fair replay: model trained WITHOUT each chart\'s newest 60 results, then those 60 replayed like live · checked 08 Dec 2026 · group 45.3%',
         fontsize=11, color=SUB)
H = [Line2D([], [], marker='o', ls='', ms=10, color=t[1], label=t[0]) for t in T]
H += [Line2D([], [], marker='o', ls='-', ms=5, mfc='white', mec='#666', color='#999', label='older 30 – newer 30 results')]
fig.legend(handles=H, loc='upper left', bbox_to_anchor=(0.04, 0.93), ncol=3, frameon=False, fontsize=10, labelcolor=TXT)
fig.text(0.04, 0.022, 'Honest: each chart has only 60 replayed results, so every rate is +/- about 6%. The group (45%) is more reliable than any single chart.\n'
         'No chart passes every day. "new" = joined EDRPASS on 08 Dec. Live column = only a few days so far.', fontsize=9.5, color=SUB)
plt.subplots_adjust(left=0.04, right=0.97, top=0.865, bottom=0.08)
out = '/home/khazakhan/Downloads/EDRPASS20_Ranking_2026-12-08.png'; plt.savefig(out, facecolor='white'); print(out)
