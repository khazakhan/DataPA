# SUPREME-40 audit (2026-11-30)

| Check | Result |
|---|---|
| Live page SUPREME-40 = tested SUPREME-40 (last day, all 24 sets) | **BUG found and fixed**: load_data dropped blank cells (**), so the same-column (7 back) features read shifted cells on charts with blanks; 15 of 24 sets differed by 1-3 numbers. Fix: DataProcessing keeps `raw_cells` (blanks in place), used only when its numbers equal the chart. After fix: **24 of 24 identical (same 40, same order)** (tools/sup40_live_audit.py) |
| KING-20 / SUPREME 10 live = tested | 24 of 24 identical |
| Inputs (vote 40, OPEN / CLOSE order, repeat rate) live = study cache | identical (Sets 06, 08 checked field by field) |
| Future data leak | none: changing every later cell leaves the features unchanged |
| AF341 waiting page | SUPREME-40 unchanged by the fix (its blanks do not shift the columns that matter) |
| Page sections, errors, widths | all sections present, no errors; SUPREME-40 own try block |

Caveats (no code change):
- Sets 13-24 were used as the prove set for about 10 variants; the two live gains (gap fix z ~+3 on 13-24, team z +2.31)
  still stand, but the true gain may be slightly smaller than measured.
- "Day N" = the Nth result from the end of each set; sets may not end on the same calendar date.
- Disk is 100% full (1.4 GB free) - free space before long runs.
