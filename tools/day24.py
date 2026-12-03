"""DAY-24 TRACKER (user 2026-12-02): the university's measure - how many of the 24 sets pass each day with SUPREME-40.
Charts: day24/charts/setNN.txt (own copies, started from holdout_sets/setNN_live.txt or setNN.txt; the originals are never changed).
  python3 tools/day24.py status                      last 3 results of every set + whether today's lists exist
  python3 tools/day24.py add NN r1 r2 ...            catch-up: append missed results to set NN (no scoring)
  python3 tools/day24.py make [DAY]                  SUPREME-40 list (40 numbers, live model) for the NEXT result of every set
  python3 tools/day24.py score DAY "01=23 02=45 ..." score that day's results v that day's lists, append them, update the
                                                      tracker (day24/tracker.md), then make the lists for the next day
A set passes when its result is one of its 40 numbers.  Target: 18+ of 24 a day.  Chance with 40 numbers: 9.6 a day."""
import sys, os, json, re, glob, shutil, subprocess, tempfile, datetime, collections
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'tools')
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from supreme10 import top40
D = 'day24'; CH = f'{D}/charts'; LI = f'{D}/lists'; os.makedirs(CH, exist_ok=True); os.makedirs(LI, exist_ok=True)
SETS = [f'{k:02d}' for k in range(1, 25)]
def chart(s):
    f = f'{CH}/set{s}.txt'
    if not os.path.exists(f):
        src = f'holdout_sets/set{s}_live.txt' if os.path.exists(f'holdout_sets/set{s}_live.txt') else f'holdout_sets/set{s}.txt'
        shutil.copy(src, f)
    return f
def rows(s): return [l.split() for l in open(chart(s)) if l.strip()]
def results(s): return [t for r in rows(s) for t in r if re.fullmatch(r'\d\d', t)]
def append(s, vals):
    R = rows(s); w = collections.Counter(len(r) for r in R).most_common(1)[0][0]
    for v in vals:
        v = f'{int(v):02d}' if str(v).isdigit() else '**'
        if R and len(R[-1]) < w: R[-1].append(v)
        else: R.append([v])
    open(chart(s), 'w').write('\n'.join('    '.join(r) for r in R) + '\n')
def sync(s, text):
    """Pasted last rows of set s: keep only the results after what is saved; report overlap / a gap."""
    new = [t if re.fullmatch(r'\d\d', t) else '**' for t in text.split() if re.fullmatch(r'\d{1,2}|\*\*|xx|\d\*|\*\d', t)]
    new = [f'{int(t):02d}' if t.isdigit() else '**' for t in new]
    old = [t for r in rows(s) for t in r]
    while old and old[-1] == '**': old.pop()
    best = 0
    for k in range(min(len(new), len(old)), 0, -1):          # longest end of the saved chart = start of the paste
        if old[-k:] == new[:k]: best = k; break
    if 0 < best < 3 and len(new) >= 3:
        return f'set {s}: ⚠️ only {best} cell(s) match the saved end ({" ".join(old[-7:])}) - too weak to be sure; nothing added'
    add = new[best:]
    if best == 0:
        inside = any(old[i:i + len(new)] == new for i in range(len(old) - len(new) + 1))
        if inside: return f'set {s}: these rows are already saved - nothing added'
        return f'set {s}: ⚠️ NO OVERLAP with the saved end ({" ".join(old[-7:])}) - results may be MISSING in between; nothing added'
    if not add: return f'set {s}: already up to date (ends {" ".join(old[-3:])}) - nothing added'
    append(s, add)
    return f'set {s}: matched {best} saved cells, added {len([a for a in add if a != "**"])} new results: {" ".join(add)}  -> now ends {" ".join(results(s)[-3:])}'
def page_inputs(s):
    toks = [t for r in rows(s) for t in r]
    while toks and not re.fullmatch(r'\d\d', toks[-1]): toks.pop()
    fd, f = tempfile.mkstemp(suffix='.txt'); os.close(fd); jf = f + '.json'
    open(f, 'w').write('\n'.join('    '.join(toks[i:i + 7]) for i in range(0, len(toks), 7)) + '\nEND\n'); open(jf, 'w').write('{}')
    env = dict(os.environ, CHAT_PAGE_OFF='1', COLUMNS='230', RRR3_DUMP2=jf)
    try:
        subprocess.run([sys.executable, 'DataProcessing.py'], stdin=open(f), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env, timeout=1800)
        d = json.load(open(jf)); oc = d.get('oc_final2') or {}
        raw = [int(t) if re.fullmatch(r'\d\d', t) else None for t in toks]
        return s, top40(raw, d['vote40'], oc['open'], oc['close'], d['rep_rate'])
    finally:
        for x in (f, jf):
            if os.path.exists(x): os.remove(x)
def make(day):
    with ThreadPoolExecutor(4) as ex: L = dict(ex.map(page_inputs, SETS))
    out = {s: {'after': results(s)[-1], 'n_results': len(results(s)), 'list': L[s]} for s in SETS}
    json.dump(out, open(f'{LI}/{day}.json', 'w'), indent=0)
    subprocess.run(['git', 'checkout', '--', 'rrr_records'], stderr=subprocess.DEVNULL)
    print(f'## SUPREME-40 lists for day {day} (next result of each set)\n\n| Set | after | 40 numbers (ascending) |\n|---|---|---|')
    for s in SETS: print(f"| {s} | {out[s]['after']} | {' '.join(f'{v:02d}' for v in sorted(out[s]['list']))} |")
def score(day, txt):
    L = json.load(open(f'{LI}/{day}.json')); got = dict(re.findall(r'(\d{1,2})\s*=\s*(\d{1,2}|\*\*)', txt)); got = {f'{int(k):02d}': v for k, v in got.items()}
    if not got:                                                   # 24 results in sequence, Set 01 first
        seq = re.findall(r'\d{1,2}|\*\*', txt)
        if len(seq) != 24: sys.exit(f'need 24 results in order (Set 01 ... Set 24), got {len(seq)}')
        got = {s: v for s, v in zip(SETS, seq)}
    for s in list(got):                                           # a set already a day ahead: same result -> already in
        if L[s].get('known') and got[s] != '**' and int(got[s]) == int(L[s]['result']): del got[s]
    rowsout, p = [], 0
    for s in SETS:
        if s not in got and L[s].get('known'):                      # result already in the chart (set ahead by a day)
            v = int(L[s]['result']); lst = L[s]['list']; hit = v in lst; p += hit
            rowsout.append((s, f'{v:02d}', (f'PASS (rank {lst.index(v) + 1})' if hit else 'miss') + ' (already in)')); continue
        if s not in got: rowsout.append((s, '-', 'no result')); continue
        v = got[s]
        if v == '**': rowsout.append((s, '**', 'no result (blank)')); append(s, ['**']); continue
        v = int(v); lst = L[s]['list']; hit = v in lst; p += hit
        rowsout.append((s, f'{v:02d}', f'PASS (rank {lst.index(v) + 1})' if hit else 'miss')); append(s, [v])
    for r in rowsout:
        if r[1] != '-': L[r[0]]['result'] = r[1]
    json.dump(L, open(f'{LI}/{day}.json', 'w'), indent=0)
    n = sum(1 for r in rowsout if r[2].startswith(('PASS', 'miss')))
    hdr = not os.path.exists(f'{D}/tracker.md')
    with open(f'{D}/tracker.md', 'a') as fh:
        if hdr: fh.write('# DAY-24 TRACKER: SUPREME-40 passes per day (target 18+ of 24; chance 9.6)\n\n| Day | passes | of sets scored | passing sets |\n|---|---|---|---|\n')
        fh.write(f"| {day} | **{p}** | {n} | {' '.join(r[0] for r in rowsout if r[2].startswith('PASS'))} |\n")
    print(f'## Day {day}: **{p} of {n}** sets passed (target 18+ of 24; chance with 40 numbers about 9.6)\n\n| Set | result | SUPREME-40 |\n|---|---|---|')
    for r in rowsout: print(f'| {r[0]} | {r[1]} | {r[2]} |')
    print('\n' + open(f'{D}/tracker.md').read())
def show(day):
    T = json.load(open(f'{LI}/{day}.json'))
    print(f"## Day {day}: SUPREME-40 lists (40 numbers) and results\n\n| Set | After | Today's result | 40 numbers (ascending) |\n|---|---|---|---|")
    p = n = 0
    for s in SETS:
        r = T[s]; res = r.get('result')
        if res is None: st = 'waiting'
        elif res == '**': st = 'no result'
        else:
            hit = int(res) in r['list']; p += hit; n += 1
            st = f"**{int(res):02d}** ✅ rank {r['list'].index(int(res)) + 1}" if hit else f"**{int(res):02d}** ❌"
        print(f"| {s} | {r['after']} | {st} | {' '.join(f'{v:02d}' for v in sorted(r['list']))} |")
    print(f"\n**Passes today: {p} of {n} scored** (target 18+ of 24; chance with 40 numbers about 9.6)")
def status():
    have = sorted(os.path.basename(f)[:-5] for f in glob.glob(f'{LI}/*.json'))
    print(f'lists made for: {", ".join(have) or "none"}\n\n| Set | results | last 3 |\n|---|---|---|')
    for s in SETS: r = results(s); print(f'| {s} | {len(r)} | {" ".join(r[-3:])} |')
if __name__ == '__main__':
    a = sys.argv[1:]; today = datetime.date.today().isoformat()
    if not a or a[0] == 'status': status()
    elif a[0] == 'add': append(f'{int(a[1]):02d}', a[2:]); print(f'set {int(a[1]):02d}: now ends', ' '.join(results(f"{int(a[1]):02d}")[-5:]))
    elif a[0] == 'sync': print(sync(f'{int(a[1]):02d}', ' '.join(a[2:])))
    elif a[0] == 'show': show(a[1] if len(a) > 1 else today)
    elif a[0] == 'make': make(a[1] if len(a) > 1 else today)
    elif a[0] == 'score':
        score(a[1], ' '.join(a[2:])); show(a[1]); nxt = (datetime.date.fromisoformat(a[1]) + datetime.timedelta(days=1)).isoformat(); print(); make(nxt)
