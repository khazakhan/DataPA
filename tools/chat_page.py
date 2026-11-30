#!/usr/bin/env python3
"""Chat-layout round page (user 2026-11-09: 'save this format and sequence ... when we
run from local also').  Builds the same tables, in the same order, as the chat reply
(template rrr_outputs/v13.md):

  result header + held/missed line -> Result check -> ROOT line -> 4. RRR: NEXT OPERATION
  (2 tables) -> MegaStar/PowerStar -> Other lists with operations on ROOT -> ONE-MEN-ARMY
  -> OCJP FINAL 4 with operations (OPEN/CLOSE, FINAL 4, FINAL 8, count 2+, all, 80-net)

  python3 tools/chat_page.py rrr_datasets/v12.txt            # print in the terminal
  python3 tools/chat_page.py rrr_datasets/v12.txt --md F.md  # also write the markdown

The dataset's last number is the result being checked; the page before it is the same
data without that number.  Everything is read from DataProcessing.py's own output, so
nothing here changes a prediction.  Display only.
"""
import functools
import textwrap
import os, re, sys, json, tempfile, subprocess

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANSI = re.compile(r'\x1b\[[0-9;]*m')
NUMOP = re.compile(r'(\d\d) \(([^)]*)\)')


# ── running the page ─────────────────────────────────────────────────────────
def _run(text, dump=False):
    # inner runs always at one width, so the page's content never depends on the user's terminal
    # (local window == chat page at any width; only render() adapts to the screen)
    env = dict(os.environ, CHAT_PAGE_OFF='1', COLUMNS='230')
    env.pop('RRR3_DUMP2', None); env.pop('OMA_OFF', None)
    jf = None
    if dump:
        jf = tempfile.mktemp(suffix='.json')
        env['RRR3_DUMP2'] = jf
    p = subprocess.Popen([sys.executable, os.path.join(HERE, 'DataProcessing.py')],
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, cwd=HERE, env=env, text=True)
    return p, jf


def _finish(p, jf):
    out = p.stdout.read(); p.wait()
    lines = ANSI.sub('', out).split('\n')
    if jf:
        try:
            with open(jf) as fh:
                d = json.load(fh)
        finally:
            if os.path.exists(jf):
                os.remove(jf)
        return d
    return lines


def _feed(text):
    return text.rstrip('\n') + '\nEND\n'


def drop_last_number(text):
    lines = text.rstrip().split('\n')
    toks = lines[-1].split()
    lines[-1] = ' '.join(toks[:-1])
    if not lines[-1].strip():
        lines.pop()
    return '\n'.join(lines) + '\n', int(toks[-1])


# ── reading the page ─────────────────────────────────────────────────────────
def last_idx(L, key, before=None):
    rng = range((before or len(L)) - 1, -1, -1)
    for i in rng:
        if key in L[i]:
            return i
    return None


def box_after(L, i):
    """Rows (cells joined over wrapped lines) of the first ┌..└ box at/after line i."""
    first = lambda ln: ln.lstrip()[:1]
    while i < len(L) and first(L[i]) != '┌':
        i += 1
    rows, cur = [], None
    i += 1
    while i < len(L) and first(L[i]) != '└':
        ln = L[i]
        if first(ln) == '├':
            if cur:
                rows.append(cur)
            cur = None
        elif '│' in ln:
            cells = [c.strip() for c in ln.split('│')[1:-1]]
            if cur is None:
                cur = cells
            else:
                cur = [(a + ' ' + b).strip() for a, b in zip(cur, cells + [''] * (len(cur) - len(cells)))]
        i += 1
    if cur:
        rows.append(cur)
    return rows, i


def find(L, start, key, stop=None):
    for i in range(start, stop or len(L)):
        if key in L[i]:
            return i
    return None


def live(s):
    m = re.search(r'[Ll]ive (\d+ of \d+)', s)
    return m.group(1) if m else '—'


def nums(s):
    return re.findall(r'\b\d\d\b', s)


def parse(L):
    P = {}
    s4 = last_idx(L, '■ 4. RRR: NEXT OPERATION')
    m = re.search(r'EP (\d+) \(([^)]*)\), ROOT (\d+)(?: \(([^)]*)\))?', L[s4])
    P['ep'], P['epop'], P['root'], P['rootop'] = m.group(1), m.group(2), m.group(3), m.group(4) or 'no earlier op'
    t1, e1 = box_after(L, s4)
    P['t1'] = [r[:12] for r in t1[1:]]
    P['stars'] = [(r[13], r[14], r[15]) for r in t1[1:] if len(r) > 15 and r[13] in ('MegaStar', 'PowerStar')]
    P['stars_live'] = live(' '.join(L[s4:e1 + 3]))
    if t1 and len(t1[0]) >= 18 and t1[0][12].startswith('old xy'):
        # wide terminal: both RRR tables in one box (old xy .. oldx·newx± are columns 12-17)
        P['t2'] = [[r[0], r[1]] + r[12:18] for r in t1[1:]]; e2 = e1
    else:
        t2, e2 = box_after(L, e1 + 1)
        P['t2'] = [r[:8] for r in t2[1:]]
    zone = L[s4:e2 + 12]   # the MegaStar / PowerStar box sits just below the RRR table(s)
    st = []
    for ln in zone:
        for m in re.finditer(r'(MegaStar|PowerStar)\s*│\s*(\d\d)\s*│\s*([^\s│]+)', ln):
            if m.group(1) not in [x[0] for x in st]:
                st.append(m.groups())
    if st:
        P['stars'] = st
    P['stars_live'] = live(' '.join(zone))
    g = lambda key: L[find(L, e2, key)] if find(L, e2, key) is not None else ''
    gi = lambda key: find(L, e2, key)
    i = gi('old/newold numbers:'); P['oldnew'] = ' '.join(nums(L[i].split(':', 1)[1])) if i else ''
    i = gi('± numbers:'); P['pm'] = ' '.join(nums(L[i].split(':', 1)[1])) if i else ''
    i = gi('~ numbers:'); P['tl'] = ' '.join(nums(L[i].split(':', 1)[1])) if i else ''
    i = gi('* numbers:'); P['st'] = ' '.join(nums(L[i].split(':', 1)[1])) if i else ''
    ln = g('EP·LAST old xy')
    m = re.search(r'number\) (\d+): (\d\d) \(([^)]*)\)', ln)
    P['eplast'] = (m.group(2), m.group(3), m.group(1), live(ln)) if m else None
    i = gi('EPROOTGEN (EP')
    if i:
        P['eprg_head'] = L[i].split('(', 1)[1].split(';')[0]
        j = find(L, i, 'ascending:')
        P['eprg'] = ' '.join(re.findall(r'(\d\d) \(', ' '.join(L[i + 1:j])))
        P['eprg_set'] = nums(L[j].split('ascending:')[1].split('live')[0])
        P['eprg_live'] = live(L[j])
    ln = g('Outer flip move'); m = NUMOP.search(ln.split(':', 1)[-1]) if ln else None
    P['oflip'] = (m.group(1), m.group(2), live(ln)) if m else None
    ln = g('Outer op move'); m = NUMOP.search(ln.split(':', 1)[-1]) if ln else None
    P['oop'] = (m.group(1), m.group(2), live(ln)) if m else None
    i = gi('■ CROSSED options')
    P['grid'] = []
    if i:
        b1, e = box_after(L, i); b2, _ = box_after(L, e + 1)
        P['grid'] = [c for r in b2[1:] for c in r[1:] if re.fullmatch(r'\d\d', c)]
    P['grid_live'] = live(L[find(L, i, 'different numbers')]) if i else '—'
    ln = g('Rule 28 (crossed) picks:')
    P['r28'] = NUMOP.findall(ln.split(':', 1)[1]) if ln else []
    P['r28_live'] = (re.search(r'\((\d+ of \d+)\)', ln) or [None, '—'])[1] if ln else '—'
    i = gi('■ LAST-OP 4:')
    P['lo_live'] = (re.search(r'top 4 (\d+ of \d+)', L[i]) or [None, '—'])[1] if i else '—'
    lo, _ = box_after(L, i) if i else ([], 0)
    P['lastop'] = [(r[1], r[2]) for r in lo[1:5]]
    f = last_idx(L, '■ OCJP FINAL 4 with operations')
    m = re.search(r'OPEN digit \(tens\): (\d)\s+strongest 3: (\d \d \d)\s+CLOSE digit \(units\): (\d)\s+strongest 3: (\d \d \d)', L[f + 2])
    P['open'], P['open3'], P['close'], P['close3'] = m.group(1), m.group(2).split(), m.group(3), m.group(4).split()
    i = find(L, f, 'OPEN full order:')
    m2 = re.search(r'OPEN full order: ([\d ]+?)\s+CLOSE full order: ([\d ]+)', L[i]) if i is not None else None
    P['open_full'], P['close_full'] = (m2.group(1).split(), m2.group(2).split()) if m2 else ([], [])
    i = find(L, f, 'OPEN x CLOSE grid (9):')
    P['ocgrid'] = nums(L[i].split(':', 1)[1].split('live')[0]) if i is not None else []
    P['ocgrid_live'] = live(L[i]) if i is not None else '—'
    m = re.search(r'live OPEN (\S+) of (\d+), CLOSE (\S+) of (\d+)', L[f + 3])
    P['oc_live'] = m.groups() if m else ('—', '—', '—', '—')
    fb, fe = box_after(L, f)
    P['f4'] = []
    for r in fb[1:]:
        b1 = NUMOP.search(r[4]); b2 = NUMOP.search(r[5])
        P['f4'].append(dict(rank=r[0], n=r[1], op=r[2], yx=r[3],
                            bxy=f'{b1.group(1)} ({b1.group(2)})' if b1 else '—',
                            byx=f'{b2.group(1)} ({b2.group(2)})' if b2 else '—',
                            how=r[6], src=r[7], votes=r[9] if len(r) > 9 else ''))
    gf = lambda key: find(L, fe, key)
    i = gf('OC-STRONG 4 (')
    P['ocs'] = NUMOP.findall(L[i].split(':', 1)[1]) if i is not None else []
    P['ocs_live'] = live(L[i + 1]) if i is not None else '—'
    i = gf('OPEN-STRONG 4 (')
    P['os4'] = NUMOP.findall(L[i].split(':', 1)[1]) if i is not None else []
    i = gf('FINAL 8 (FINAL 4 + ')
    P['f8'] = NUMOP.findall(L[i].split(':', 1)[1]); P['f8_live'] = live(L[i + 1])
    i = gf('yx column:'); P['yxcol'] = nums(L[i].split(':', 1)[1].split('live')[0]); P['yx_live'] = live(L[i])
    i = gf('BEST FORMS ('); j = find(L, i, 'ascending:')
    P['bf'] = nums(L[j].split('ascending:')[1]); P['bf_live'] = live(L[j + 1])
    i = gf('BOOSTER ('); j = find(L, i, 'live')
    P['booster'] = re.findall(r'(\d\d) \(', ' '.join(L[i + 1:j]))
    P['booster_ops'] = re.findall(r'(\d\d) \(([^)]+)\)', ' '.join(L[i + 1:j])); P['booster_live'] = live(L[j])
    i = gf('ascending, count 2+ ('); P['c2'] = nums(L[i].split(':', 1)[1])
    i = gf('ascending, all ('); P['all'] = nums(L[i].split(':', 1)[1])
    i = gf('left out (20):'); P['left'] = nums(L[i].split(':', 1)[1]); P['net_live'] = live(L[i + 1])
    o = last_idx(L, 'ONE-MEN-ARMY  —')
    P['oma'], P['oma_asc'], P['oma_live'] = [], [], '—'
    if o is not None:
        for k in range(o, o + 20):
            P['oma'] += re.findall(r'(\d+)\. (\d\d) \(([^)]*)\)', L[k])
            if 'ascending:' in L[k]:
                P['oma_asc'] = nums(L[k].split('ascending:')[1]); P['oma_live'] = live(L[k + 1]); break
    o = last_idx(L, 'ONE ROW PICK  —')
    P['orp'] = None
    if o is not None:
        k = find(L, o, 'PICK:'); m = NUMOP.findall(L[k]); t = find(L, o, 'On test')
        P['orp'] = (m[-1][0], m[-1][1], (re.search(r'live (\d+ of \d+)', L[t]) or [None, '—'])[1])
    def rec(key):
        i = last_idx(L, key)
        if i is None:
            return '—', ''
        c = [x.strip() for x in L[i].split('│')]
        return c[-2] if len(c) > 2 else '—', c[2] if len(c) > 3 else ''
    P['f4_rec'] = rec('│ OCJP FINAL 4 │')[0]; P['ms_rec'] = rec('│ OCJP MASTER  │')[0]
    i = last_idx(L, '│ PRIME 10 │')
    if i is not None:
        c = [x.strip() for x in L[i].split('│')]
        P['p10'] = NUMOP.findall(c[2]); P['p10_rec'] = c[3]
    else:
        P['p10'], P['p10_rec'] = [], '—'
    return P


# ── building the markdown ────────────────────────────────────────────────────
def op_on(root, res):
    sys.path.insert(0, HERE)
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        import DataProcessing as D
    r, x = int(root), int(res)
    return f"{D.OP_ABBREV[D.find_op(r // 10, x // 10)]}/{D.OP_ABBREV[D.find_op(r % 10, x % 10)]}"


def shadow_pick(seq, k=4):
    """Same rule as tools/shadow_f4.py pick(): chart digit-step statistics."""
    import collections
    S = list(zip(seq, seq[1:]))
    t = collections.Counter((b // 10 - a // 10) % 10 for a, b in S)
    u = collections.Counter((b % 10 - a % 10) % 10 for a, b in S)
    rep = t[0] / max(len(S), 1)
    e = seq[-1]
    sc = {n: (t[(n // 10 - e // 10) % 10] + 1) * (u[(n % 10 - e % 10) % 10] + 1) for n in range(100)
          if not (rep < 0.06 and n // 10 == e // 10)}
    return sorted(sc, key=lambda n: (-sc[n], n))[:k]


def final10_section(P, text):
    """OCJP FINAL 10 = FINAL 4 + their yx partners + SHADOW, topped up from 'Ascending, all'
    (same rule as tools/final10.py; history 54 of 329 = 16.4% vs chance 10%)."""
    seq = [int(x) for x in text.split() if x.isdigit()]
    f4 = [int(d['n']) for d in P['f4']]
    yx = [int(m.group(1)) for d in P['f4'] for m in [NUMOP.search(d['yx'])] if m]
    sh = shadow_pick(seq)
    allv = [int(x) for x in P.get('all') or []]
    src, out = {}, []
    for lab, L in (('FINAL 4', f4), ('yx partner', yx), ('SHADOW', sh), ('top-up', allv)):
        for v in L:
            if len(out) < 10 and v not in out:
                out.append(v); src[v] = lab
    yxof = {int(m.group(1)): int(d['n']) for d in P['f4'] for m in [NUMOP.search(d['yx'])] if m}
    rows = [['#', 'Number', f"Op on ROOT {P['root']} ({P['rootop']})", 'Source']]
    for k, v in enumerate(out, 1):
        s = src[v] + (f" of {yxof[v]:02d}" if src[v] == 'yx partner' and v in yxof else '')
        rows.append([('1 MASTER' if k == 1 else str(k)), f'**{v:02d}**', op_on(P['root'], v), s])
    lf = os.path.join(HERE, 'rrr_records', 'final10_live.jsonl')
    done = [json.loads(l) for l in open(lf)] if os.path.exists(lf) else []
    done = [r for r in done if r.get('result') is not None]
    h = sum(r['result'] in r['pick'] for r in done)
    return (f"### OCJP FINAL 10 with operations: EP {P['ep']} ({P['epop']}), ROOT {P['root']} ({P['rootop']})\n"
            + mk(rows) + f"\n\n**OCJP FINAL 10:** {' · '.join(f'{v:02d}' for v in out)} "
            f"(live {h} of {len(done)}, chance 10%; history 54 of 329 = 16.4%). No hit is promised.\n")


def oc_final2_section(P, D):
    """🎯 FINAL 2 OPEN / CLOSE (user 2026-11-27, display only, local + chat): best 2 tens and units
    digits from tools/openclose_study.py (24 sets, every round, chance 20%): OPEN = chart tens steps
    21.53%; CLOSE = units steps + avoid the vote's bottom-30 units 20.67%."""
    oc = (D or {}).get('oc_final2') or {}
    if not oc.get('open') or not oc.get('close'):
        return ''
    ep, root = P['ep'], P['root']
    o2, c2 = oc['open'][:2], oc['close'][:2]
    out = ["**3. 🎯 FINAL 2 OPEN / CLOSE** (best 2 tens and units digits, display only)", "",
           "| | FINAL 2 | Full order (strong → weak) | Rule | 24 sets (chance 20%) |",
           "|---|---|---|---|---|",
           f"| **OPEN (tens)** | **{o2[0]} · {o2[1]}** | {' '.join(map(str, oc['open']))} | ROBUST OPEN: tens steps + step after the same step "
           f"+ avoid the vote's bottom-30 tens | learn 21.89%, proof sets 21.72% (both halves up, 12 of 12 sets above chance) |",
           f"| **OPEN 4 (tens)** | **{' · '.join(map(str, oc['open'][:4]))}** | {' '.join(map(str, oc['open']))} | the same ROBUST OPEN order, first 4 digits "
           f"(user 2026-11-28 'add two more') | chance 40%: learn 42.58%, proof sets 42.30% (42.33 / 42.26 per half, 11 of 12 sets above chance; old step-only 41.28%) |",
           f"| **CLOSE (units)** | **{c2[0]} · {c2[1]}** | {' '.join(map(str, oc['close']))} | units steps + avoid the vote's bottom-30 units "
           f"| 20.67% (proof sets 20.71%, both halves up) |",
           f"| **CLOSE 4 (units)** | **{' · '.join(map(str, oc['close'][:4]))}** | {' '.join(map(str, oc['close']))} | the same CLOSE order, first 4 digits "
           f"(user 2026-11-28; new CLOSE rules tested, none beat it on the proof sets) | chance 40%: learn 40.80%, proof sets 41.24% "
           f"(41.70 / 40.78 per half, 10 of 12 sets above chance) |", "",
           f"OPEN {o2[0]}·{o2[1]} × CLOSE {c2[0]}·{c2[1]} (4 numbers, op on EP {ep} · op on ROOT {root}): "
           + ' · '.join(f"**{o}{c}** ({op_on(ep, o * 10 + c)} · {op_on(root, o * 10 + c)})" for o in o2 for c in c2)
           + " (about 4.4% per round, the same level as FINAL 4). Small edge; no hit is promised.", ""]
    return '\n'.join(out) + '\n'



def fireflame_section(P, D):
    """🔥 FIRE-FLAME-FROM 30, was 20 (user 2026-11-29: '20 numbers ... below of all tables'): OPEN 4 x CLOSE 5 =
    the 4 strongest tens x the 5 strongest units of the FINAL 2 orders.  tools/fireflame20_study.py, every round of
    the 24 sets: learn 21.94%, prove 21.59% (5,432 of 25,160), above 20% on 12 of 12 proof sets; best of 50 ways
    (vote top 20 only 20.35%).  Chance 20%: about 1 round in 4.6 - NOT every round.  Display only."""
    oc = (D or {}).get('oc_final2') or {}
    if not oc.get('open') or not oc.get('close'):
        return ''
    ep, root = P['ep'], P['root']
    o4, c5 = oc['open'][:6], oc['close'][:5]   # FFF 30 = OPEN 6 x CLOSE 5 (user 2026-11-29)
    hd = f"EP {ep} ({P['epop']}), ROOT {root} ({P['rootop']})"
    rows = [['OPEN \\ CLOSE'] + [f'**{u}**' for u in c5]]
    for t in o4:
        rows.append([f'**{t}**'] + [f"🔥**{t * 10 + u:02d}** ({op_on(ep, t * 10 + u)} · {op_on(root, t * 10 + u)})" for u in c5])
    nums = sorted(t * 10 + u for t in o4 for u in c5)
    return '\n'.join([f"\n### 🔥 FIRE-FLAME-FROM 30: {hd}", "",
        f"OPEN 6 (**{' · '.join(map(str, o4))}**) × CLOSE 5 (**{' · '.join(map(str, c5))}**) = 30 numbers; each cell = number "
        f"(op on EP {ep} · op on ROOT {root})", "", mk(rows), "",
        f"**FIRE-FLAME-FROM 30 ascending:** {' '.join(f'{v:02d}' for v in nums)}", "",
        "24 sets, every round: Sets 1-12 32.15%, Sets 13-24 **31.94%** vs 30% chance (was 20 numbers = OPEN 4 x CLOSE 5, 21.59% vs 20%; "
        "widened to 30 on 2026-11-29: OPEN 6 x CLOSE 5 beat OPEN 5 x CLOSE 6, and beats VOTE 40 per number). About 1 round in 3.1; "
        "most rounds it still misses. No hit is promised.", ""])

def fff40_section(P, D):
    """🔥 FIRE-FLAME-FROM 40 (user 2026-11-29 'yes pal add FFF-40 to the page'; target 18+ of 24 sets a day):
    FINAL 2 OPEN 8 x CLOSE 5 = 40 numbers, built like FFF 30.  tools/fff40_check.py, every round of the 24 sets:
    42.02% vs 40% chance; last 3 days 12 / 13 / 13 of 24 sets; last 100 days 10.42 sets a day (chance 9.6), best
    day 19, 18+ on 1 day, 12+ on 32 days; 3+ hits in a 7-result block: 15.3 of 24 sets (chance 13.9), last block
    18.  Beat OPEN 5 x CLOSE 8 and OPEN 4 x CLOSE 10 on best days.  Display only."""
    oc = (D or {}).get('oc_final2') or {}
    if not oc.get('open') or not oc.get('close'):
        return ''
    ep, root = P['ep'], P['root']
    o8, c5 = oc['open'][:8], oc['close'][:5]
    hd = f"EP {ep} ({P['epop']}), ROOT {root} ({P['rootop']})"
    rows = [['OPEN \\ CLOSE'] + [f'**{u}**' for u in c5]]
    for t in o8:
        rows.append([f'**{t}**'] + [f"🔥**{t * 10 + u:02d}** ({op_on(ep, t * 10 + u)} · {op_on(root, t * 10 + u)})" for u in c5])
    nums = sorted(t * 10 + u for t in o8 for u in c5)
    return '\n'.join([f"\n### 🔥 FIRE-FLAME-FROM 40: {hd}", "",
        f"OPEN 8 (**{' · '.join(map(str, o8))}**) × CLOSE 5 (**{' · '.join(map(str, c5))}**) = 40 numbers; each cell = number "
        f"(op on EP {ep} · op on ROOT {root})", "", mk(rows), "",
        f"**FIRE-FLAME-FROM 40 ascending:** {' '.join(f'{v:02d}' for v in nums)}", "",
        "24 sets, every round: **42.02%** vs 40% chance. Per day across 24 sets: about 10 pass on average (chance 9.6), "
        "12+ on about 1 day in 3, best day 19, 18+ only 1 day in 100. Per 7-result block: 15.3 of 24 sets get 3+ hits "
        "(chance 13.9), last block 18. Most rounds of one set it still misses; no hit is promised.", ""])


def supreme40_section(P, D):
    """🏆 SUPREME-40 (user 2026-11-29 'yes pal add SUPREME-40 to the page next to FFF-40'): the 40 best scores of
    the SUPREME model (tools/supreme10.py).  tools/best40_compare.py, every round of the 24 sets, each set scored by
    a model that never saw it: 43.47% (FFF-40 42.02%, VOTE 40 40.45%, chance 40%); 10.57 sets a day of 24
    (FFF-40 10.26, VOTE 40 9.97, chance 9.6); days 12+ 291 / 15+ 56 / 18+ 1 of 846; beats FFF-40 z +5.54 and
    VOTE 40 z +10.41, and wins the last 30 / 100 / 200 / 846-day windows.  Best 40 found.  Display only.
    2026-11-30 gap deep dive (user 'find the gaps in supreme-40 ... cause and operations'): misses sat evenly at
    ranks 41-80 and looked like the other numbers on every old feature; 17 new operation features (EP->number op
    frequency in the chart's own history, lag-2 ops, same column 7 back, tens / units gap + count, family count)
    -> tools/supreme40_model.pkl: 4 folds 44.41% vs 43.47% (z +4.13, all 4 folds up), 10.81 sets a day,
    days 12+ 332, 18+ 2.  2026-11-30 new angles (tools/sup40_angles.py): average of a slow-learn model and a
    3-model bag: learn +0.19, prove 13-24 44.77% vs 44.31% (z +2.31); all 24 sets 44.72%, 10.90 sets a day,
    days 12+ 338, 18+ 3.  Blend with FFF / VOTE and recency weighting failed."""
    s40 = (D or {}).get('supreme40') or []
    if len(s40) < 40:
        return ''
    ep, root = P['ep'], P['root']
    oc = (D or {}).get('oc_final2') or {}
    g = {t * 10 + u for t in (oc.get('open') or [])[:8] for u in (oc.get('close') or [])[:5]}
    hd = f"EP {ep} ({P['epop']}), ROOT {root} ({P['rootop']})"
    rows = [['Rank'] + [f'+{j}' for j in range(1, 6)]]
    for r in range(8):
        rows.append([f'**{5 * r + 1}-{5 * r + 5}**'] + [
            f"{'🔥' if v in g else ''}**{v:02d}** ({op_on(ep, v)} · {op_on(root, v)})" for v in s40[5 * r:5 * r + 5]])
    both = len(set(s40) & g)
    return '\n'.join([f"\n### 🏆 SUPREME-40: {hd}", "",
        f"Machine-learned score of all 100 numbers, best 40 in rank order, scored by a 4-model team with the 17 new EP / ROOT / column / family operation features; "
        f"🔥 = also in FIRE-FLAME-FROM 40 ({both} of 40 shared); each cell = number (op on EP {ep} · op on ROOT {root})", "", mk(rows), "",
        f"**SUPREME-40 ascending:** {' '.join(f'{v:02d}' for v in sorted(s40))}", "",
        "24 sets, every round, each set tested by a model that never saw it: **44.72%** (4-model team, was 44.41% / 43.47%; "
        "🔥 FFF-40 42.02%, VOTE 40 40.45%, chance 40%). Per day across 24 sets: **10.90** pass on average (FFF-40 10.26, "
        "VOTE 40 9.97, chance 9.6); 12+ on 338 of 846 days, 15+ on 50, 18+ on 3. Best 40-number list found. "
        "Most rounds of one set it still misses; no hit is promised.", ""])


F4FAM_CTX = []      # [ep, root, vote40] of the families table, for the BHARAT BUILDER fill-in


def fill_builder_families(md):
    """Families table: add the family members that BHARAT BUILDER 60 holds but VOTE 40 does not
    (user 2026-11-27: 'append from bharat builder also remaining').  Display only."""
    m = re.search(r'\*\*BUILDER \d+ ascending:\*\* ([\d ]+)', md)
    b60 = [int(x) for x in m.group(1).split()] if m else []
    if not F4FAM_CTX:
        return re.sub(r'⟪(?:B60|L80)(N?:[^⟫]*|ALL)⟫', '-', md)
    ep, root, v40, fcol, left = F4FAM_CTX
    # 80-number list = all 100 minus its 20 left out (user 2026-11-28: 'similarly add from 80 numbers table
    # also ... remaining family numbers'): family members in neither VOTE 40 nor BUILDER 60
    l80 = sorted(set(range(100)) - set(left)) if left else []
    s1 = set(v40) | set(b60)
    # all numbers of the table (VOTE 40 + BHARAT BUILDER members of the NEW FINAL 4 families) in sequence,
    # 4 per group (user 2026-11-27: 'below this table show all numbers in sequence order group by 4')
    alln = sorted(v for v in s1 | set(l80) if FAMILY[v] in fcol)
    src = lambda v: '' if v in v40 else ('ᴮ' if v in b60 else 'ᴸ')
    grp = [alln[i:i + 4] for i in range(0, len(alln), 4)]
    rows = [['Group', '1', '2', '3', '4']] + [
        [str(k + 1)] + [f"{fcol[FAMILY[v]]}**{v:02d}**{src(v)} ({op_on(ep, v)} · {op_on(root, v)})" for v in g] + [''] * (4 - len(g))
        for k, g in enumerate(grp)]
    allsec = (f"**All {len(alln)} family numbers above (VOTE 40 + BHARAT BUILDER 60 + 80-number list), in sequence, "
              f"4 per group** (no mark = VOTE 40, ᴮ = BHARAT BUILDER 60, ᴸ = 80-number list; "
              f"op on EP {ep} · op on ROOT {root}):\n\n" + mk(rows) if alln else '-')
    md = md.replace('⟪B60ALL⟫', allsec)
    def cell(mm):
        fam, cnt = mm.group(2), mm.group(1) == 'N'
        rest = [v for v in sorted(b60) if FAMILY[v] == fam and v not in v40]
        if cnt:
            return str(len(rest)) if m else '-'
        return '  '.join(f"**{v:02d}** ({op_on(ep, v)} · {op_on(root, v)})" for v in rest) or '-'
    def cell80(mm):
        fam, cnt = mm.group(2), mm.group(1) == 'N'
        rest = [v for v in l80 if FAMILY[v] == fam and v not in s1]
        if cnt:
            return str(len(rest)) if l80 else '-'
        return '  '.join(f"**{v:02d}** ({op_on(ep, v)} · {op_on(root, v)})" for v in rest) or '-'
    md = re.sub(r'⟪L80(N?):([^⟫]*)⟫', cell80, md)
    return re.sub(r'⟪B60(N?):([^⟫]*)⟫', cell, md)


def sharp_line(f4, epn, P, D=None):
    """🎯 SHARP PICK = the one NEW FINAL 4 number to back (user 2026-11-29 'continuously work on sharp pick
    found from new final 4'; 'by using all the methods and rules implement a sharp pick ... strong pick').
    Pick: the EP repeat (slot 4, on when the chart repeats >= 1%), else NEW FINAL 4 #1.  tools/sharp2_study.py:
    21 other single-number methods (slots, vote #1, EP / ROOT followers, hot 30 / 100, gap, STRONG 20, family,
    OPEN x CLOSE best, best per repeat band) - none beat it on Sets 13-24.  tools/sharp_level_study.py grades it
    (every round of the 24 sets, learn 1-12 / prove 13-24):
      ★★★ STAR   tens in OPEN 2, units = CLOSE #1          2.15% / 2.38%  (4.1% of rounds, ~1 in 44)
      ★★  STRONG tens OPEN 3 + units CLOSE 3, or repeats>=2% 1.52% / 1.87% (13.7%, ~1 in 58)
      ★   SHARP  other EP-repeat rounds                     1.24% / 1.33% (42.4%, ~1 in 78)
      ·   PLAIN  chart repeats < 1% -> NEW FINAL 4 #1        1.21% / 1.19% (39.9%, ~1 in 83)
    Chance = 1%.  Display only; it does not change NEW FINAL 4."""
    if not f4:
        return ''
    src = ' '.join(str(x) for x in (P['f4'][3].values() if len(P.get('f4') or []) > 3 else []))
    on = len(f4) == 4 and epn is not None and f4[3] == epn and 'EP repeat' in src
    v = f4[3] if on else f4[0]
    oc = (D or {}).get('oc_final2') or {}
    rr = (D or {}).get('rep_rate')
    lv = 'PLAIN'
    if on and oc.get('open') and oc.get('close'):
        o, c = oc['open'].index(v // 10), oc['close'].index(v % 10)
        lv = ('STAR' if o <= 1 and c == 0 else
              'STRONG' if (o <= 2 and c <= 2) or (rr is not None and rr >= 0.02) else 'SHARP')
    elif on:
        lv = 'SHARP'
    tag = {'STAR': ('★★★ STAR level', 'EP repeat, tens in OPEN 2, units = CLOSE #1', '2.15% / 2.38%', 44),
           'STRONG': ('★★ STRONG level', 'EP repeat, tens in OPEN 3 and units in CLOSE 3, or the chart repeats ≥ 2%', '1.52% / 1.87%', 58),
           'SHARP': ('★ SHARP level', 'EP repeat, slot 4 - this chart repeats ≥ 1%', '1.24% / 1.33%', 78),
           'PLAIN': ('· PLAIN level', 'NEW FINAL 4 #1 - this chart repeats < 1%, so no EP-repeat slot', '1.21% / 1.19%', 83)}[lv]
    rtxt = f", chart repeat rate {100*rr:.2f}%" if rr is not None else ''
    return (f"**🎯 SHARP PICK: {v:02d} - {tag[0]}** ({tag[1]}{rtxt}). 24 sets, this level: Sets 1-12 / 13-24 = {tag[2]} "
            f"(about 1 round in {tag[3]}; chance 1%). Levels: ★★★ 2.3% · ★★ 1.7% · ★ 1.3% · PLAIN 1.2%. "
            f"Sharpest single number found, NOT a guarantee.")


def king20_line(f4, D):
    """👑 SUPREME-KING-20 (user 2026-11-29 'yes pal make SUPREME-KING-20 for block'): the 20 best scores of the
    SUPREME model (tools/supreme10.py).  Block target = 12+ of 24 sets with 1+ pass in a 7-result block.
    tools/supreme10_days.py --n 20, every set predicted by a model that never saw it: 22.86% of rounds (chance
    20%); 7-result blocks: 20.2 of 24 sets on average (chance 19.0), 12+ in 20 of the last 20 blocks, last block
    21; one day: 5.64 of 24 on average, best 11, never 12.  Display only; NEW FINAL 4 unchanged."""
    k20 = (D or {}).get('supreme20') or []
    if not k20:
        return ''
    return (f"**👑 SUPREME-KING-20 (block target):** {' '.join((f'**{v:02d}**' if v in f4 else f'{v:02d}') for v in k20)} "
            f"(bold = also in NEW FINAL 4; first 10 = 🏆 SUPREME 10). 24 sets, unseen-set test: 22.86% of rounds (chance 20%); "
            f"7-result block: 20.2 of 24 sets pass on average, 12+ sets in 20 of the last 20 blocks (target met); one day: about 5.6 of 24.")


def supreme10_line(f4, D):
    """🏆 SUPREME 10 (user 2026-11-29 'target 12/24 sets pass, size 10, best of best supreme method').
    tools/supreme10.py: gradient-boosted trees score all 100 numbers (vote / re-rank place, OPEN / CLOSE place,
    gap, counts 10/30/100/300, EP / ROOT followers, EP / ROOT ops, cut / reverse, repeat rate).  Tested only on
    sets the model never saw: train 1-12 -> 13-24 12.06% vs NEW FINAL 10 11.23% (z 3.5); train 13-24 -> 1-12
    11.57% vs 11.30%; 4 quarter folds all up (11.97/11.57/12.41/11.67 vs 11.09/11.47/11.54/10.84); all 24 sets
    11.91% vs 11.27% (chance 10%).  Best 10-number list found.  Display only; NEW FINAL 4 unchanged."""
    sup = (D or {}).get('supreme10') or []
    if not sup:
        return ''
    return (f"**🏆 SUPREME 10:** {' '.join((f'**{v:02d}**' if v in f4 else f'{v:02d}') for v in sup)} "
            f"(machine-learned score of all 100 numbers; bold = also in NEW FINAL 4). 24 sets, every set tested unseen: "
            f"11.91% of rounds vs NEW FINAL 10 11.27% (chance 10%), all 4 quarters up. Best 10 found; about 3 of 24 sets a day, NOT 12.")


def wide10_line(f4, D):
    """🚀 NEW FINAL 10 (user 2026-11-29 'boost new final 4 ... gap fill ... at least 12 of 24 sets should pass';
    'best performance for new final 10').  NEW FINAL 4 + 6 numbers of the FINAL 2 OPEN 2 x CLOSE 5 grid (OPEN #1
    row first, CLOSE order).  tools/f10_search.py, 12 fills tried, chosen on Sets 1-12: grid 11.30% vs re-rank
    10.91%; proved on 13-24: 11.23% vs 11.03% (z 1.06); all 4 quarters up (10.83->11.09, 10.98->11.47,
    11.27->11.54, 10.72->10.84); sets with 1+ pass per 7-result block 14.5 of 24 (re-rank 13.8, chance 12.5).
    Chance 10%.  tools/f4_miss_study.py: results land ~1% at every place, so a wider net, not a sharper one."""
    oc = (D or {}).get('oc_final2') or {}
    if not f4 or not oc.get('open') or not oc.get('close'):
        return ''
    grid = [t * 10 + u for t in oc['open'][:2] for u in oc['close'][:5]]
    add = [v for v in grid if v not in f4][:6]
    return (f"**🚀 NEW FINAL 10 (wide net):** {' '.join(f'**{v:02d}**' for v in f4)} + {' '.join(f'{v:02d}' for v in add)} "
            f"(NEW FINAL 4 + OPEN 2 x CLOSE 5 grid). 24 sets: 11.27% of rounds (chance 10%), Sets 1-12 / 13-24 = 11.30% / 11.23%; "
            f"sets with 1+ pass in a 7-result block 14.5 of 24 on average (chance 12.5); one day: about 2.7 of 24. Wider, not sharper.")


def vote40_section(P, D):
    """NEW FINAL 4 + VOTE 40 in one table (user 2026-11-27: 'first New Final 4, under that Vote 40',
    same in local and chat, EP and ROOT with operations).  VOTE 40 = top 40 of the script's own
    vote ranking (DataProcessing dump 'vote40').  24-set test (all 54,709 rounds): 40.45% vs 40% chance (earlier partial count said 41.4%);
    7-round rows with 4+ hits 30.6% vs 29.0% (low-repeat charts 35%)."""
    v40 = [int(v) for v in (D or {}).get('vote40') or []]
    if not v40 or os.environ.get('VOTE40_OFF'):
        return ''
    f4 = [int(d['n']) for d in P['f4']]
    ep, root = P['ep'], P['root']
    hd = f"EP {ep} ({P['epop']}), ROOT {root} ({P['rootop']})"
    ops = lambda v: f"{op_on(ep, v)} · {op_on(root, v)}"
    out = [f"### 🆕 NEW FINAL 4 + VOTE 40 + FINAL 2 OPEN / CLOSE: {hd}", "",
           f"**1. NEW FINAL 4** (live; vote top 40 re-ranked by OPEN / CLOSE order (2026-11-29), slot 4 = EP repeat only when the chart repeats ≥ 1%; "
           f"24 sets: 2,592 of 54,709 = 4.74% vs 4% chance; before the re-rank 4.45%)", ""]
    # ★ STAR (user 2026-11-29: 'only one strong number, marked * in NEW FINAL 4 only when confident'):
    # lights only when the EP repeat is in NEW FINAL 4, its tens is in FINAL 2 OPEN and its units = CLOSE #1.
    # tools/star_confidence_study.py + star_confidence_rules.py, 24 sets: learn 20/931 = 2.15%, prove 32/1355 = 2.36%
    # vs 1% for one number (about 1 in 42); best of every 1-4 signal combination.  NOT a guarantee.
    oc = (D or {}).get('oc_final2') or {}
    try:
        epn = int(ep)
    except (TypeError, ValueError):
        epn = None
    star = (epn if epn in f4 and oc.get('open') and oc.get('close')
            and epn // 10 in oc['open'][:2] and epn % 10 == oc['close'][0] else None)
    rows = [['#', 'Number', f'Op on EP {ep}', f'Op on ROOT {root}']]
    for k, v in enumerate(f4, 1):
        rows.append([str(k), (f'★**{v:02d}**' if v == star else f'**{v:02d}**'), op_on(ep, v), op_on(root, v)])
    out += [mk(rows), "",
            (f"**★ STAR this round: {star:02d}** (EP repeat in NEW FINAL 4 + tens in OPEN 2 + units = CLOSE #1). "
             f"24 sets: hit 2.36% when lit (about 1 in 42) vs 1% for one number - the strongest condition found, "
             f"but NOT a guarantee." if star is not None else
             "**★ STAR:** not lit this round (lights only when the EP repeat is in NEW FINAL 4, its tens is in OPEN 2 "
             "and its units = CLOSE #1; 24 sets: 2.36% when lit, about 1 in 42, no guarantee). NEW FINAL 4 as it is."), "",
            sharp_line(f4, epn, P, D), "",
            supreme10_line(f4, D), "",
            king20_line(f4, D), "",
            wide10_line(f4, D), "",
            f"**2. VOTE 40** (top 40 of the vote ranking; ⭕ = also in NEW FINAL 4; each cell = number "
            f"(op on EP {ep} · op on ROOT {root}); 24 sets: 40.45% of rounds (22,129 of 54,709) vs 40% chance, "
            f"rows with 4+ of 7: 30.6% vs 29.0%)", ""]
    # families of the 4 NEW FINAL 4 numbers, one colour each (user 2026-11-27: 'families of new final 4
    # from vote 40 by marking with four different colour, ascending'); two FINAL 4 numbers of one family share
    # the first one's colour.  Family = the script's cut-pair family (FAMILY map).  Display only.
    F4COL = ['\U0001f7e5', '\U0001f7e6', '\U0001f7e9', '\U0001f7e8']     # 🟥 🟦 🟩 🟨
    fcol = {}
    for k, v in enumerate(f4[:4]):
        fcol.setdefault(FAMILY[v], F4COL[k])
    colv = lambda v: fcol.get(FAMILY[v], '')
    rows = [['Rank'] + [f'+{c}' for c in range(1, 5)]]
    for r in range(10):
        cells = []
        for c in range(4):
            v = v40[r * 4 + c] if r * 4 + c < len(v40) else None
            cells.append('' if v is None else colv(v) + (f"⭕**{v:02d}**" if v in f4 else f"**{v:02d}**") + f" ({ops(v)})")
        rows.append([f"{r * 4 + 1}-{r * 4 + 4}"] + cells)
    fl = lambda f: f"{f}-family" if f[0].isdigit() else f
    frows = [['Colour', 'NEW FINAL 4', 'Family', 'In VOTE 40 (ascending, op on EP · op on ROOT)', 'Count',
              '+ BHARAT BUILDER 60, not in VOTE 40 (ascending, op on EP · op on ROOT)', 'Count',
              '+ 80-number list, not in VOTE 40 or BUILDER 60 (ascending, op on EP · op on ROOT)', 'Count']]
    F4FAM_CTX[:] = [ep, root, list(v40), dict(fcol), [int(x) for x in P.get('left') or []]]
    for k, v in enumerate(f4[:4]):
        fam = FAMILY[v]
        inv = [m for m in sorted(v40) if FAMILY[m] == fam]
        same = next((f"{u:02d}" for u in f4[:k] if FAMILY[u] == fam), None)
        frows.append([fcol[fam], f"**{v:02d}**" + (f" (same family as {same})" if same else ''), fl(fam),
                      '  '.join(f"{'⭕' if m in f4 else ''}**{m:02d}** ({ops(m)})" for m in inv) or '-',
                      str(len(inv)), f"⟪B60:{fam}⟫", f"⟪B60N:{fam}⟫", f"⟪L80:{fam}⟫", f"⟪L80N:{fam}⟫"])
    out += [mk(rows), "",
            f"**VOTE 40 ascending:** {' '.join(colv(v) + f'{v:02d}' for v in sorted(v40))}", "",
            "**NEW FINAL 4 families in VOTE 40** (one colour per NEW FINAL 4 number; the same colour marks its "
            "family in the grid and the ascending line above; display only)", "",
            mk(frows), "", "⟪B60ALL⟫", "",
            oc_final2_section(P, D).rstrip('\n'), "",
            "No hit is promised: NEW FINAL 4 is the main pick; VOTE 40 is the wide net; FINAL 2 OPEN / CLOSE "
            "is a small digit edge (all display only)."]
    return '\n'.join(out) + '\n'


def mk(rows):
    return '\n'.join('| ' + ' | '.join(str(c) for c in r) + ' |' if k != 1 else
                     '|' + '---|' * len(rows[0]) for k, r in enumerate([rows[0], None] + rows[1:]))


def step_list(P):
    """FINAL 4 numbers with ONE side's step moved +1/-1 (user 2026-11-09, X5: 85 = 75 with x -2 -> -1).
    History 1293 rounds: held 165 vs chance 186.5 (~14 numbers) -> display only."""
    try:
        sys.path.insert(0, HERE)
        import io as _io, contextlib as _cl
        with _cl.redirect_stdout(_io.StringIO()):
            import DataProcessing as D
        rt = int(P['root']); ex, ey = rt // 10, rt % 10; stp = []
        f4 = [x['n'] for x in P['f4']]
        for v in map(int, f4):
            sx = D._op_side(D.OP_ABBREV[D.find_op(ex, v // 10)]); sy = D._op_side(D.OP_ABBREV[D.find_op(ey, v % 10)])
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = D._op_apply(ex, sx[0], sx[1] + dx) * 10 + D._op_apply(ey, sy[0], sy[1] + dy)
                if f'{n:02d}' not in f4 and n not in [q for q, _ in stp]:
                    stp.append((n, f"{D.OP_ABBREV[D.find_op(ex, n // 10)]}/{D.OP_ABBREV[D.find_op(ey, n % 10)]}"))
        return stp
    except Exception:
        return []


def turned_lists(P):
    """Digits turned (user 2026-11-09, X6: 51 = yx-column 15 turned).  rev(FINAL 4) and
    rev(FINAL 4 yx column).  History 1293: rev FINAL 4 54 vs 44.6, rev yx 48 vs 44.0;
    live 266: 9 vs 9.2 and 16 vs 9.1 -> display only."""
    try:
        sys.path.insert(0, HERE)
        import io as _io, contextlib as _cl
        with _cl.redirect_stdout(_io.StringIO()):
            import DataProcessing as D
        rt = int(P['root']); ex, ey = rt // 10, rt % 10
        op = lambda n: f"{D.OP_ABBREV[D.find_op(ex, n // 10)]}/{D.OP_ABBREV[D.find_op(ey, n % 10)]}"
        rev = lambda n: (n % 10) * 10 + n // 10
        f4 = [int(x['n']) for x in P['f4']]
        yxs = [int(NUMOP.search(x['yx']).group(1)) for x in P['f4'] if NUMOP.search(x['yx'])]
        a = [(rev(v), op(rev(v))) for v in f4 if rev(v) not in f4]
        b = [(rev(v), op(rev(v))) for v in yxs if rev(v) not in f4]
        return list(dict.fromkeys(a)), list(dict.fromkeys(b))
    except Exception:
        return [], []


def fullcut_list(P):
    """Both digits cut (n+5 on each digit) of FINAL 4 and of its yx column (user 2026-11-09,
    X7: 34 -> 89).  History 1293: FINAL 4 54 vs 49.2, yx 60 vs 45.5; live 266: 17 vs 10.1,
    11 vs 9.4 (one-digit cuts are below chance, not shown).  Display only."""
    try:
        sys.path.insert(0, HERE)
        import io as _io, contextlib as _cl
        with _cl.redirect_stdout(_io.StringIO()):
            import DataProcessing as D
        rt = int(P['root']); ex, ey = rt // 10, rt % 10
        op = lambda n: f"{D.OP_ABBREV[D.find_op(ex, n // 10)]}/{D.OP_ABBREV[D.find_op(ey, n % 10)]}"
        cut = lambda n: ((n // 10 + 5) % 10) * 10 + (n % 10 + 5) % 10
        f4 = [int(x['n']) for x in P['f4']]
        yxs = [int(NUMOP.search(x['yx']).group(1)) for x in P['f4'] if NUMOP.search(x['yx'])]
        out = []
        for v in f4 + yxs:
            n = cut(v)
            if n not in f4 and n not in [q for q, _ in out]:
                out.append((n, op(n)))
        return out
    except Exception:
        return []


def sameop_list(P):
    """SAME-OP ROW (user round AC91 = 59, 2026-11-16): an RRR row whose new x op equals its
    new y op (e.g. cut/cut) gives one number, its xy = yx.  Live records 687 rounds: 249 had
    such a row, 7 of 316 numbers held the result (expected 3.2); none of the 7 was in FINAL 4.
    Small sample, found after looking -> display only, live record from AC92."""
    out = []
    for r in P.get('t1', []):
        if len(r) > 6 and r[4] == r[5] and r[4]:
            m = NUMOP.search(r[6])
            if m and m.group(1) not in [n for n, _ in out]:
                out.append((m.group(1), m.group(2)))
    return out


LIVE_ROWS = os.path.join(HERE, 'rrr_records', 'display_rows_live.jsonl')


def row_live(series_round, res, prevP):
    """Live record of the display-only rows (STEP ±1, digits turned, FULL CUT), counted
    from 2026-11-09 X5.  One line per round in rrr_records/display_rows_live.jsonl."""
    R = f'{res:02d}'
    held = {'step': R in [f'{n:02d}' for n, _ in prevP['step']],
            'trf4': R in [f'{n:02d}' for n, _ in prevP['trf4']],
            'tryx': R in [f'{n:02d}' for n, _ in prevP['tryx']],
            'fcut': R in [f'{n:02d}' for n, _ in prevP['fcut']],
            'same': R in [n for n, _ in prevP['same']]}
    sizes = {k: len(prevP[k]) for k in held}
    recs = []
    if os.path.exists(LIVE_ROWS):
        recs = [json.loads(l) for l in open(LIVE_ROWS) if l.strip()]
    if series_round and not any(r['round'] == series_round for r in recs):
        recs.append({'round': series_round, 'result': res, 'held': held, 'sizes': sizes})
        with open(LIVE_ROWS, 'a') as fh:
            fh.write(json.dumps(recs[-1]) + '\n')
    out = {}
    for k in held:
        rr = [r for r in recs if k in r['held']]
        out[k] = f"live {sum(r['held'][k] for r in rr)} of {len(rr)} (chance {sum(r['sizes'][k] for r in rr) / 100:.1f})"
    return out


def build(series_round, prevP, prevD, P, res, curD=None):
    R = f'{res:02d}'
    prevP['step'] = step_list(prevP); P['step'] = step_list(P)
    prevP['trf4'], prevP['tryx'] = turned_lists(prevP); P['trf4'], P['tryx'] = turned_lists(P)
    prevP['fcut'] = fullcut_list(prevP); P['fcut'] = fullcut_list(P)
    prevP['same'] = sameop_list(prevP); P['same'] = sameop_list(P)
    LV = row_live(series_round, res, prevP)
    op = op_on(prevP['root'], res)
    ck = lambda b: '✓' if b else '✗'
    f4 = [d['n'] for d in prevP['f4']]
    f8 = [n for n, _ in prevP['f8']]
    oma = {n: k for k, n, _ in prevP['oma']}
    strong = [f'{x:02d}' for x in prevD.get('strong', [])]
    recl = [f'{x:02d}' for x in prevD.get('rec', [])]
    t, u = R[0], R[1]
    held, miss = [], []
    def note(name, b):
        (held if b else miss).append(name)
    note('OCJP FINAL 4', R in f4); note('FINAL 8', R in f8)
    if prevP.get('ocs'):
        note('OC-STRONG 4', R in [n for n, _ in prevP['ocs']])
    if prevP.get('os4'):
        note('OPEN-STRONG 4', R in [n for n, _ in prevP['os4']])
    note('the OPEN digit', t == prevP['open']); note('the CLOSE digit', u == prevP['close'])
    note(f"the OPEN 3-digit set ({' '.join(prevP['open3'])})", t in prevP['open3'] and t != prevP['open'])
    note(f"the CLOSE 3-digit set ({' '.join(prevP['close3'])})", u in prevP['close3'] and u != prevP['close'])
    note('the yx column', R in prevP['yxcol']); note('EPROOTGEN', R in prevP['eprg_set'])
    note(f"ONE-MEN-ARMY (#{oma[R]})" if R in oma else 'ONE-MEN-ARMY', R in oma)
    note(f"STRONG 20 (#{strong.index(R) + 1})" if R in strong else 'STRONG 20', R in strong)
    note('RECOMMENDED', R in recl)
    note('LAST-OP 4', R in [n for n, _ in prevP['lastop']])
    note('Rule 28', R in [n for n, _ in prevP['r28']])
    note('the CROSSED grid', R in prevP['grid'])
    note('the outer flip / outer op move', R in [x[0] for x in (prevP['oflip'], prevP['oop']) if x])
    yxl = [f'{x:02d}' for x in prevD.get('yx', [])]
    note('the RRR yx list', R in yxl)
    tbl = sorted({f'{(x[0] if isinstance(x, list) else x):02d}' for x in prevD.get('table', [])})
    note('the RRR table', R in tbl)
    note('the BOOSTER', R in prevP['booster']); note('count 2+', R in prevP['c2'])
    note('BEST FORMS', R in prevP['bf'])
    note('ONE ROW PICK', bool(prevP['orp']) and R == prevP['orp'][0])
    note('EP·LAST old xy (test)', bool(prevP.get('eplast')) and R == prevP['eplast'][0])
    note('MegaStar/PowerStar', R in [b for _, b, _ in prevP['stars']])
    cells = lambda rows, cols: {m for r in rows for c in cols if c < len(r) for m in re.findall(r'\b\d\d\b', r[c])}
    note('the ~ / ± / * numbers', R in (prevP['tl'] + ' ' + prevP['pm'] + ' ' + prevP['st']).split()
         or R in cells(prevP['t1'], (8, 9, 10, 11)) or R in cells(prevP['t2'], (6, 7)))
    note('SAME-OP ROW (test)', R in [n for n, _ in prevP['same']])
    note('FULL CUT (both digits) of FINAL 4 / yx', R in [f'{n:02d}' for n, _ in prevP['fcut']])
    note('FINAL 4 digits turned', R in [f'{n:02d}' for n, _ in prevP['trf4']])
    note('yx column digits turned', R in [f'{n:02d}' for n, _ in prevP['tryx']])
    note('FINAL 4 STEP ±1', R in [f'{n:02d}' for n, _ in prevP.get('step', [])])
    note('the RRR table old / newold columns', R in cells(prevP['t2'], (2, 3, 4, 5)) or R in prevP['oldnew'].split())
    note('the 80-number list', R not in prevP['left'])
    # every list the round record says held the result (rrr_records/live.jsonl, written by
    # record_round.py), so nothing the counters saw is left off the page
    NAMES = {'rec': None, 'strong': None, 'yx': None, 'table': None, 'wide': 'the wide list',
             'charrow': 'CharRow', 'hot': 'the hot list', 'top4': None, 'top10': 'ranked top 10',
             'top20': 'ranked top 20', 'top40': 'ranked top 40', 'prime10': 'PRIME 10',
             'prime4fam': 'PRIME 4 family', 'prime4rev': 'PRIME 4 reversed', 'finder': 'the finder',
             'lastop8': 'LAST-OP 8', 'ncspec': 'NC/CUT special', 'one_row': None}
    try:
        recs = [json.loads(l) for l in open(os.path.join(HERE, 'rrr_records', 'live.jsonl'))]
        rr = [r for r in recs if r.get('round') == series_round and r.get('result') == res]
        for k in (rr[-1]['held_by'] if rr else []):
            nm = NAMES.get(k, k.replace('rule', 'rule ') if k.startswith('rule') else k)
            if nm and nm not in held:
                held.append(nm)
    except Exception:
        pass
    miss[:] = [m for m in miss if '3-digit set' not in m]
    out = []
    A = out.append
    sr = series_round
    A(f"# {'Round ' + sr + ' result' if sr else 'Last result'}: {R} = {op} on ROOT {prevP['root']} ({prevP['rootop']}), EP {prevP['ep']} ({prevP['epop']})\n")
    A(f"{R} was held by " + (', '.join(f'**{h}**' for h in held) or 'no list') + '. '
      + ('Missed: ' + ', '.join(miss) + '.' if miss else '') + '\n')
    phd = f"EP {prevP['ep']} ({prevP['epop']}), ROOT {prevP['root']} ({prevP['rootop']})"
    A(f"## Result check: {sr or 'last result'} = {R} ({op} on ROOT {prevP['root']}): {phd}")
    ol = P['oc_live']
    tc, tcl = topcolor_live(series_round, int(R)) if series_round else (None, '')
    A(mk([['List', f'Held {R}?', 'Live now'],
          [f"OCJP FINAL 4 ({' '.join(f4)})", ck(R in f4), P['f4_rec']],
          [f"OCJP MASTER {f4[0]}", ck(R == f4[0]), P['ms_rec']],
          [f"FINAL 8 (+{' '.join(f8[4:])})", ck(R in f8), P['f8_live']],
          *([[f"OC-STRONG 4 ({' '.join(n for n, _ in prevP['ocs'])})", ck(R in [n for n, _ in prevP['ocs']]), P['ocs_live']]]
            if prevP.get('ocs') else []),
          *([[f"CLOSE weak 3 ({' '.join(prevP['close_full'][-3:])}) (actual {u})", ck(u in prevP['close_full'][-3:]),
              closeweak3_live(series_round, int(R))[1] if series_round else '—']]
            if len(prevP.get('close_full') or []) == 10 else []),
          *([[f"OPEN-STRONG 4 ({' '.join(n for n, _ in prevP['os4'])})", ck(R in [n for n, _ in prevP['os4']]),
              openstrong4_live(series_round, int(R))[1] if series_round else '—']]
            if prevP.get('os4') else []),
          *([[f"OPEN × CLOSE grid ({' '.join(prevP['ocgrid'])})", ck(R in prevP['ocgrid']), P['ocgrid_live']]]
            if prevP.get('ocgrid') else []),
          *([[f"Top colour family {tc['colour']} {tc['family']} ({' '.join(f'{v:02d}' for v in tc['members'])})",
              ck(int(R) in tc['members']), tcl]] if tc else []),
          [f"OPEN digit {prevP['open']} / set {' '.join(prevP['open3'])}", f"{ck(t == prevP['open'])} / {ck(t in prevP['open3'])}", f"{ol[0].replace('/', ' / ')} of {ol[1]}"],
          [f"CLOSE digit {prevP['close']} / set {' '.join(prevP['close3'])} (actual {u})", f"{ck(u == prevP['close'])} / {ck(u in prevP['close3'])}", f"{ol[2].replace('/', ' / ')} of {ol[3]}"],
          ['EPROOTGEN', ck(R in prevP['eprg_set']), P.get('eprg_live', '—')],
          [f"ONE-MEN-ARMY" + (f" (#{oma[R]} {R})" if R in oma else ''), ck(R in oma), P['oma_live']],
          [f"STRONG 20" + (f" (#{strong.index(R) + 1})" if R in strong else ''), ck(R in strong), '—'],
          ['RECOMMENDED', ck(R in recl), '—'],
          [f"yx column ({' '.join(prevP['yxcol'])})", ck(R in prevP['yxcol']), P['yx_live']],
          [f"LAST-OP 4 ({' '.join(n for n, _ in prevP['lastop'])})", ck(R in [n for n, _ in prevP['lastop']]), P['lo_live']],
          [f"Rule 28 ({' '.join(n for n, _ in prevP['r28'])})", ck(R in [n for n, _ in prevP['r28']]), P['r28_live']],
          [f"Outer flip / outer op ({' / '.join(x[0] for x in (prevP['oflip'], prevP['oop']) if x)})", ck(R in [x[0] for x in (prevP['oflip'], prevP['oop']) if x]), ' / '.join(x[2] for x in (P['oflip'], P['oop']) if x) or '—'],
          [f"RRR yx list ({' '.join(yxl)})", ck(R in yxl), '—'],
          [f"RRR table ({' '.join(tbl)})", ck(R in tbl), '—'],
          [f"FULL CUT of FINAL 4 + yx ({' '.join(f'{n:02d}' for n, _ in prevP['fcut'])})", ck(R in [f'{n:02d}' for n, _ in prevP['fcut']]), 'test 114 vs 94.7'],
          [f"SAME-OP ROW, test ({' '.join(n for n, _ in prevP['same']) or '—'})", ck(R in [n for n, _ in prevP['same']]), LV['same']],
          [f"CROSSED grid ({len(prevP['grid'])} numbers)", ck(R in prevP['grid']), P['grid_live']],
          [f"ONE ROW PICK ({prevP['orp'][0] if prevP['orp'] else '—'})", ck(bool(prevP['orp']) and R == prevP['orp'][0]), P['orp'][2] if P['orp'] else '—'],
          ['80-number list' + (f' ({R} left out)' if R in prevP['left'] else ''), ck(R not in prevP['left']), P['net_live']]]))
    _src = P['rootop'].split('→')[0]
    if _src != P['ep']:   # first-time EP: ROOT came from the stand-in (digits turned / cut)
        A(f"\n{P['ep']} is new on this chart (no earlier {P['ep']}), so its stand-in {_src} (digits turned / cut) is used: the earlier {_src} was followed by {P['root']}, so **ROOT = {P['root']} ({P['rootop']})**. {len(P['t1'])} rows qualify.\n")
    else:
        A(f"\nThe earlier {P['ep']} was followed by {P['root']}, so **ROOT = {P['root']} ({P['rootop']})**. {len(P['t1'])} rows qualify.\n")
    hd = f"EP {P['ep']} ({P['epop']}), ROOT {P['root']} ({P['rootop']})"
    A(f"## 4. RRR: NEXT OPERATION: {hd}")
    A(mk([['Pos', 'Source', 'old x', 'old y', 'new x', 'new y', 'xy (op)', 'yx (op)', '*xy (op)', '*yx (op)', '~xy (op)', '~yx (op)']] + P['t1']))
    A('')
    A(mk([['Pos', 'Source', 'old xy (op)', 'old yx (op)', 'newold xy', 'oldnew yx', 'oldy·newy±', 'oldx·newx±']] + P['t2']))
    A('')
    if P['stars']:
        A(f"## MegaStar / PowerStar: {hd}")
        A(mk([['Pick', 'Number', f"Op on ROOT {P['root']} ({P['rootop']})"]] + [[f'**{a}**', f'**{b}**', c] for a, b, c in P['stars']]))
        A(f"\nMegaStar / PowerStar live {P['stars_live']}.\n")
    A(f"## Other lists with operations: {hd}")
    rows = [['List', 'Numbers (op)', 'Live']]
    if P.get('eprg'):
        rows.append([f"EPROOTGEN ({P['eprg_head']})", P['eprg'], P['eprg_live']])
    rows.append(['Rule 28', ' · '.join(f'{n} ({o})' for n, o in P['r28']), P['r28_live']])
    yxo = ' · '.join(f"{d['yx']}" for d in P['f4'])
    rows.append(['FINAL 4 yx column', yxo, P['yx_live']])
    if P['oflip'] or P['oop']:
        rows.append(['Outer flip / outer op move',
                     ' · '.join(f'{a} ({b})' for a, b, _ in [x for x in (P['oflip'], P['oop']) if x]),
                     ' / '.join(x[2] for x in (P['oflip'], P['oop']) if x)])
    if P['p10']:
        rows.append(['PRIME 10 adds', ' · '.join(f'{n} ({o})' for n, o in P['p10']), P['p10_rec']])
    rows.append(['LAST-OP 4', ' · '.join(f'{n} ({o})' for n, o in P['lastop']), P['lo_live']])
    rows.append([f"BEST FORMS ({len(P['bf'])})", ' '.join(P['bf']), P['bf_live']])
    if P['eplast']:
        n, o, e, lv = P['eplast']
        rows.append(['EP·LAST old xy (test)', f'{n} ({o} on EP {e})', lv])
    if P['orp']:
        rows.append(['ONE ROW PICK', f"{P['orp'][0]} ({P['orp'][1]})", P['orp'][2]])
    rows.append(['FULL CUT, both digits, of FINAL 4 + yx (display only)', ' · '.join(f'{n:02d} ({o})' for n, o in P['fcut']) or '—',
                 f"history 114 vs 94.7; {LV['fcut']}"])
    rows.append(['SAME-OP ROW, new x op = new y op (test)', ' · '.join(f'{n} ({o})' for n, o in P['same']) or '— (no such row)',
                 f"history 7 of 316 vs 3.2; {LV['same']}"])
    rows.append(['FINAL 4 digits turned (display only)', ' · '.join(f'{n:02d} ({o})' for n, o in P['trf4']) or '—',
                 f"history 54 vs 44.6; {LV['trf4']}"])
    rows.append(['yx column digits turned (display only)', ' · '.join(f'{n:02d} ({o})' for n, o in P['tryx']) or '—',
                 f"history 48 vs 44.0; {LV['tryx']}"])
    rows.append(['FINAL 4 STEP ±1 (one side, display only)', ' · '.join(f'{n:02d} ({o})' for n, o in P['step']) or '—',
                 f"history 165 vs chance 186; {LV['step']}"])
    rows.append(['~ / ± / *', ' · '.join(x for x in (P['tl'], P['pm'], P['st']) if x), '—'])
    rows.append(['old/newold', P['oldnew'], '—'])
    rows, legend = mark_families(rows)
    if series_round and TOP_COLOUR:
        nxt = re.sub(r'\d+$', lambda m: str(int(m.group()) + 1), series_round)
        topcolor_live(None, entry={'round': nxt, 'colour': TOP_COLOUR[0], 'family': TOP_COLOUR[1],
                                   'members': TOP_COLOUR[2], 'times': TOP_COLOUR[3]})
    A(mk(rows))
    if legend:
        A(f"\n{legend}\n")
    A(f"\n## ONE-MEN-ARMY: {hd} (live {P['oma_live']})")
    A(f"**Ascending:** {' '.join(P['oma_asc'])}\n")
    cs = sorted(f'{x:02d}' for x in (curD or {}).get('strong', []))
    if cs:
        extra = sorted(set(cs) - set(P['oma_asc']))
        A(f"**STRONG 20** shares {20 - len(extra)} of 20 with ONE-MEN-ARMY"
          + (f"; STRONG 20 only: {' '.join(extra)}\n" if extra else " (same list this round)\n"))
    try:
        A(watch_section(P, curD))
    except Exception:
        pass
    A(f"## OCJP FINAL 4 with operations: {hd}\n")
    A(f"### OPEN / CLOSE digits: {hd}")
    A(mk([['', 'Strongest digit', 'Strongest 3', 'Full order (strong → weak)'],
          ['**OPEN (tens)**', f"**{P['open']}**", ' · '.join(P['open3']), ' '.join(P.get('open_full') or []) or '—'],
          ['**CLOSE (units)**', f"**{P['close']}**", ' · '.join(P['close3']), ' '.join(P.get('close_full') or []) or '—']]))
    if len(P.get('close_full') or []) == 10:
        A(f"\n**CLOSE weak 3** (the 3 weakest CLOSE digits, watch line): {' · '.join(P['close_full'][-3:])} (live {closeweak3_live(None)[1]})")
    if P.get('ocgrid'):
        A(f"\n**OPEN × CLOSE grid (9):** {' '.join(P['ocgrid'])} (live {P['ocgrid_live']}; chance 9%, logged X/Y/Z rounds 18 of 106)")
    if P.get('open_full') and len(P.get('close_full') or []) >= 4:
        oc14_ = [f"{P['open_full'][0]}{u}" for u in P['close_full'][:4]]
        A(f"\n**OPEN 1 × CLOSE 4** (strongest OPEN digit with the 4 strongest CLOSE digits, user AE52): **{' · '.join(oc14_)}** "
          f"(live {_lv_file('oc14_live.jsonl')}; tested 974 logged rounds 21 | 29 per half vs plain vote 29 | 22, chance 19.5 per half)")
        occ_ = [f"{(int(P['open_full'][0]) + 5) % 10}{u}" for u in P['close_full'][:4]]
        A(f"\n**OPEN CUT × CLOSE 4** (cut of the OPEN digit with the same 4 CLOSE digits, user AE58: 04 came, FINAL 4 had 54; watch line): **{' · '.join(occ_)}** "
          f"(live {_lv_file('occut4_live.jsonl')}; tested 980 logged rounds 22 | 21 per half, chance 19.6: at chance, display only)")
    A('')
    if P.get('ocs'):
        A(f"**OC-STRONG 4** (STRONG 20 numbers inside OPEN × CLOSE; low tens-repeat charts only): "
          + ' · '.join(f'**{n}** ({o})' for n, o in P['ocs'])
          + f" (live {P['ocs_live']}; logged X/Y/Z rounds 14 of 106 vs chance 4.2, FINAL 4 6 of 106)\n")
    if P.get('os4'):
        A(f"**OPEN-STRONG 4** (STRONG 20 numbers with tens = OPEN digit {P['open']}, OCJP rank order; live test): "
          + ' · '.join(f'**{n}** ({o})' for n, o in P['os4'])
          + f" (live {openstrong4_live(None)[1]}; logged Z rounds 7 of 60 vs chance 2.4, FINAL 4 1 of 60; X/Y 3 of 89 — not confirmed)\n")
    A(f"### OCJP FINAL 4: {hd}")
    rows = [['#', 'Number', f"Op on ROOT {P['root']} ({P['rootop']})", 'yx (op)', 'Booster xy / yx (first)', 'From which Op', 'Votes']]
    f4n_ = [d['n'] for d in P['f4']]
    for d in P['f4']:
        rk = '**MASTER = 1**' if d['rank'].startswith('MASTER') else d['rank']
        # user AD155: a yx that is already a FINAL 4 number is marked, not shown as a second number
        yxn_ = d['yx'][:2]
        # AD155: show the family's strongest other member instead (full cut, the only family
        # member above chance: 37 vs 30.8 in tools/family_member_study.py)
        fc_ = f"{(int(d['n'][0]) + 5) % 10}{(int(d['n'][1]) + 5) % 10}"
        yxc_ = (f"{fc_} (full cut; yx {yxn_} is already #{f4n_.index(yxn_) + 1})" if yxn_ in f4n_ and yxn_ != d['n'] and fc_ not in f4n_
                else f"{yxn_} (= #{f4n_.index(yxn_) + 1}, already in FINAL 4)" if yxn_ in f4n_ and yxn_ != d['n'] else d['yx'])
        # user AF106 (13 -> 18): a yx that is the number itself is not shown again; show its CLOSE cut
        # (then OPEN cut) instead. Display only: on 1125 logged rounds CLOSE cut 0 | 4 per half vs 2.0 | 2.1 (at chance).
        if yxn_ == d['n']:
            cc_ = f"{d['n'][0]}{(int(d['n'][1]) + 5) % 10}"; oc_ = f"{(int(d['n'][0]) + 5) % 10}{d['n'][1]}"
            rel_ = cc_ if cc_ not in f4n_ else oc_ if oc_ not in f4n_ else None
            if rel_: yxc_ = f"{rel_} ({'CLOSE' if rel_ == cc_ else 'OPEN'} cut; yx is {yxn_} itself)"
        rows.append([rk, f"**{d['n']}**", d['op'], yxc_, f"{d['bxy']} / {d['byx']}", d['src'], d['votes']])
    A(mk(rows))
    v40 = vote40_section(P, curD)
    if v40:
        A(v40)
    A(f"\n### FINAL 8 / Count 2+ / All / 80-number list: {hd}\n")
    A(f"**FINAL 8 (FINAL 4 + OPEN-STRONG / OC-STRONG / SHADOW):** " + ' · '.join(f'{n}' if k < 4 else f'**{n}** ({o})' for k, (n, o) in enumerate(P['f8'])))
    A(f"**FINAL 8 ascending:** {' '.join(sorted(n for n, _ in P['f8']))} (live {P['f8_live']})\n")
    if P.get('booster_ops'):
        A(f"**BOOSTER, full list ({len(P['booster_ops'])}, FINAL 4 left out, live {P['booster_live']}):** "
          + ' · '.join(f'{n} ({o})' for n, o in P['booster_ops']) + "\n")
    A(f"**Count 2+ ({len(P['c2'])}):** {' '.join(P['c2'])}\n")
    A(f"**Ascending, all ({len(P['all'])}):** {' '.join(P['all'])}\n")
    A(f"**80-number list, left out (20):** {' '.join(P['left'])}\n")
    A(f"FINAL 4 for the next round: **{', '.join(d['n'] for d in P['f4'])}** (live {P['f4_rec']}). Display of the script's own lists; no hit is promised.")
    return '\n'.join(out) + '\n'



def _yxcut(f4, yxs):
    """Cut forms (tens, units, both) of the yx partners, leaving out FINAL 4 and yx (user AD164 37 = full cut of 82, AD165 12 = tens cut of 62)."""
    out = []
    for v in yxs:
        t, u = divmod(v, 10)
        for c in (((t + 5) % 10) * 10 + u, t * 10 + (u + 5) % 10, ((t + 5) % 10) * 10 + (u + 5) % 10):
            if c not in f4 and c not in yxs and c not in out: out.append(c)
    return out

def _lv_file(fn_):
    import json as _j
    try:
        rows = [_j.loads(l) for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rrr_records', fn_))]
        done = [r for r in rows if r.get('result') is not None]
        return f"{sum(r['result'] in r['pick'] for r in done)} of {len(done)}"
    except Exception:
        return '0 of 0'

def _sh4():
    """SHADOW 4 for the next round, read from rrr_records/shadow_f4.jsonl (round.sh logs it before the page)."""
    import json as _j, re as _re
    r = os.environ.get('CHAT_PAGE_ROUND', '')
    if not r:
        return []
    nxt = _re.sub(r'\d+$', lambda m: str(int(m.group()) + 1), r)
    try:
        for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rrr_records', 'shadow_f4.jsonl')):
            d = _j.loads(l)
            if d['round'] == nxt:
                return d['pick']
    except Exception:
        pass
    return []

def _dop(r, e):
    """digit op r -> e as (cut, step): e = r + 5*cut + step (mod 10), step in -2..2."""
    d = (e - r) % 10
    return (0, {0: 0, 1: 1, 2: 2, 9: -1, 8: -2}[d]) if d in (0, 1, 2, 8, 9) else (1, {5: 0, 6: 1, 7: 2, 4: -1, 3: -2}[d])

def _ops(o):
    c, st = o
    return ('c' if c else '') + ({0: 'nc' if not c else 'ut', 1: '+1', 2: '+2', -1: '-1', -2: '-2'}[st])

def _bop(R, E):
    return f"{_ops(_dop(R // 10, E // 10))}/{_ops(_dop(R % 10, E % 10))}"

def bull8(R, E):
    """User AF33/AF34: the bull pick (EP repeat) op on the ROOT put on the EP itself,
    in xy order and yx order (tens takes the units op), each with signs as is / tens
    changed / units changed / both changed.  AF31 = 41 (xy, tens sign), AF34 = 17 (yx, both)."""
    ox, oy = _dop(R // 10, E // 10), _dop(R % 10, E % 10)
    fl = lambda o: (o[0], -o[1])
    out = []
    for nm, (a, b) in (('xy', (ox, oy)), ('yx', (oy, ox))):
        for k, (aa, bb) in (('', (a, b)), (' tens sign', (fl(a), b)), (' units sign', (a, fl(b))), (' both signs', (fl(a), fl(b)))):
            v = ((E // 10 + 5 * aa[0] + aa[1]) % 10) * 10 + (E % 10 + 5 * bb[0] + bb[1]) % 10
            if v not in [w for w, _ in out]:
                out.append((v, nm + k))
    return out

def watch_section(P, curD):
    """Watch lines (user 2026-11-17: 'add watching also when run from local, same window'):
    ARROW (EP repeat), MASTER CHANGED OPS 4, HUNTER 20 (FINAL 4 + yx + STRONG 20 fill), MASTER family.
    Same numbers as tools/master_changed_ops.py and tools/hunter20.py; display only."""
    import json as _j
    R, E = int(P['root']), int(P['ep'])
    f4 = [int(d['n']) for d in P['f4']]
    op_ = lambda a, b: ((b // 10 - a // 10) % 10, (b % 10 - a % 10) % 10)
    ap_ = lambda n, o: ((n // 10 + o[0]) % 10) * 10 + (n % 10 + o[1]) % 10
    yx = lambda v: ap_(R, op_(R, v)[::-1])
    x, y = op_(R, f4[0])
    forms = [('tens −1', ((x - 1) % 10, y)), ('swap (yx)', (y, x)), ('swap + cut', ((y + 5) % 10, (x + 5) % 10)), ('tens set to cut', (5, y)),
             ('units +1', (x, (y + 1) % 10)), ('units set to cut', (x, 5)), ('both cut', ((x + 5) % 10, (y + 5) % 10)),
             ('both flip', ((-x) % 10, (-y) % 10)), ('units −1', (x, (y - 1) % 10)), ('tens cut+flip', ((5 - x) % 10, y))]
    mo = [(ap_(R, o), k) for k, o in forms]
    b8 = bull8(R, E)
    h20 = list(f4)
    for v in [yx(v) for v in f4] + list((curD or {}).get('strong', [])):
        if len(h20) >= 20: break
        if v not in h20: h20.append(v)
    def lv(fn_):
        try:
            rows = [_j.loads(l) for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rrr_records', fn_))]
            done = [r for r in rows if r.get('result') is not None]
            return f"{sum(r['result'] in r['pick'] for r in done)} of {len(done)}"
        except Exception:
            return '—'
    from collections import Counter as _C
    def _fam(n):
        a_, b_ = n // 10, n % 10; s_ = set()
        for x_ in (a_, (a_ + 5) % 10):
            for y_ in (b_, (b_ + 5) % 10): s_ |= {x_ * 10 + y_, y_ * 10 + x_}
        return frozenset(s_)
    vs_ = f4 + [yx(v) for v in f4]; cnt_ = _C(_fam(v) for v in vs_); top_ = max(cnt_.values())
    sfam = sorted(next(_fam(v) for v in vs_ if cnt_[_fam(v)] == top_))
    sfam_in = [v for v in vs_ if v in sfam]
    fam = FAMILY.get(f4[0], '')
    mem = sorted(v for v, f in FAMILY.items() if f == fam)
    out = [f"### Watch lines (display only; FINAL 4 is not changed by them)",
           mk([['Line', 'Numbers', 'Live'],
               ['KING PICK = ARROW (EP repeat, one number; best single pick, tools/king_pick_study.py)', f"**{E:02d}**", '26 of 994 logged (11 and 15 per half vs MASTER 10 and 7, chance 5 per half)'],
               ['STRONG 20 #1 (one number)', f"**{list((curD or {}).get('strong', [0]))[0]:02d}**", lv('strong1_live.jsonl') + ' (chance 1%; logged from AD86)'],
               [f"MASTER CHANGED OPS 10 (MASTER {f4[0]:02d})", ' · '.join(f'{v:02d} ({k})' for v, k in mo), lv('master_ops10_live.jsonl') + ' (from AD138; old 4-form line ended 8 of 128; 10 forms tested at chance)'],
               ['HUNTER 20 (FINAL 4 + yx + STRONG 20)', ' '.join(f'{v:02d}' for v in h20), lv('hunter20_live.jsonl') + ' (chance 20%; live is the only clean test)'],
               ['SHADOW 4 (chart steps; was FINAL 4 AD158-AE49)', ' · '.join(f'{v:02d}' for v in _sh4()), lv('shadow_f4.jsonl') + ' (logged from 2026-11-09; series AE tally: tools/f4_yxpair_tally.py)'],
               ['FULL CUT 4 (both digits cut of each FINAL 4 number)', ' · '.join(f'{(((v // 10) + 5) % 10) * 10 + ((v % 10) + 5) % 10:02d}' for v in f4), lv('fullcut4_live.jsonl') + ' (chance 4%; tested 878 live 23 and 19 per half vs 16.7, x1.26)'],
               ['LAST-OP FULL CUT 4 (both digits cut of each LAST-OP 4 number; user AF108: 14 -> 69)', ' · '.join(f"{(((int(n) // 10) + 5) % 10) * 10 + ((int(n) % 10) + 5) % 10:02d}" for n, _ in P.get('lastop', [])) or '—', lv('lofc4_live.jsonl') + ' (tested 1067 logged rounds: 25 and 29 per half vs 21.0 and 21.1 by chance, x1.28; display only)'],
               ['yx CUT 12 (tens cut, units cut, both cut of each yx partner)', ' '.join(f'{v:02d}' for v in _yxcut(f4, [yx(v) for v in f4])), lv('yxcut12_live.jsonl') + ' (from AD166; tested 273 live: 16 and 18 per half vs 12.9 and 14.0 by chance, x1.25)'],
               [f"BULL PICK OPS ON EP 8 (bull pick op on ROOT {_bop(R, E)} put on EP {E:02d}: xy and yx, signs as is / changed)", ' · '.join(f'{v:02d} ({k})' for v, k in b8), lv('bullop8_live.jsonl') + ' (user AF33/AF34; tested 71,362 chart positions: 8 forms 1901 and 2225 per half vs chance 1971 and 2185, at chance; display only)'],
               [f"STRONGEST FAMILY (most of FINAL 4 + yx: {' '.join(f'{v:02d}' for v in dict.fromkeys(sfam_in))})", ' '.join(f'{v:02d}' for v in sfam), 'tested 839 live: 39 and 43 per half vs 32.5 by chance (x1.25); exact member at chance'],
               [f"MASTER {f4[0]:02d} family", ' '.join(f'{v:02d}' for v in mem), 'watch']]), '']
    return '\n'.join(out)

# ── terminal view of the markdown ────────────────────────────────────────────
def _cols():
    """Real terminal width, even when stdout is piped through tee (round.sh):
    COLUMNS, then any fd that is a tty, then /dev/tty; 200 if none."""
    if os.environ.get('COLUMNS', '').isdigit():
        return int(os.environ['COLUMNS'])
    for fd in (1, 2, 0):
        try:
            return os.get_terminal_size(fd).columns
        except OSError:
            pass
    try:
        fd = os.open('/dev/tty', os.O_RDONLY)
        try:
            return os.get_terminal_size(fd).columns
        finally:
            os.close(fd)
    except OSError:
        return 200


RING = '\u2b55'   # ⭕ red ring, no fill (user 2026-11-09)
# one colour per number family (user screenshot 2026-11-10: "same family numbers with one colour code")
FAM_COLORS = ['\U0001f7e5', '\U0001f7e6', '\U0001f7e9', '\U0001f7e8', '\U0001f7ea', '\U0001f7e7', '\U0001f7eb', '\u2b1b', '\u2b1c']
WIDE = [RING] + FAM_COLORS + list('🔥💥🟢🔴🔵🟡🟠🟣⚪⚫🔳🏆👑🚀🎯⭐✅❌')   # each is 2 columns wide in the terminal (🟢💥 etc. user screenshot 2026-11-30)
strip_marks = lambda s: re.sub('[' + ''.join(WIDE) + ']', '', s)


def _family_map():
    """DataProcessing.build_family_map: 10 cut-pair families of 8 (12 = 1/6 x 2/7), HALF CUT (d, cut d), DOUBLE (dd)."""
    fam, cut = {}, lambda d: (d + 5) % 10
    for i in range(1, 6):
        for j in range(i + 1, 6):
            for a in (i, cut(i)):
                for b in (j, cut(j)):
                    fam[a * 10 + b] = fam[b * 10 + a] = f"{i}{j}"
    for d in range(10):
        fam.setdefault(d * 10 + cut(d), 'half-cut')
        fam[d * 10 + d] = 'double'
    return fam


FAMILY = _family_map()
TOP_COLOUR = []      # [colour, family label, all members, times] of the last marked table
TOPCOL_LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rrr_records', 'topcolor_live.jsonl')


def topcolor_live(series_round, res=None, entry=None):
    """Top colour family live log (user 2026-11-10, Z22: 40 came from the 🟦 45-family, the highest
    colour count).  The page of round N saves its top family; the result of N scores it.
    Chance = family size / 100 (8 numbers -> 8%).  Display/test only."""
    recs = [json.loads(l) for l in open(TOPCOL_LOG)] if os.path.exists(TOPCOL_LOG) else []
    if entry:
        recs = [r for r in recs if r['round'] != entry['round']] + [entry]
    if res is not None:
        for r in recs:
            if r['round'] == series_round:
                r['result'] = res
    with open(TOPCOL_LOG, 'w') as fh:
        fh.write(''.join(json.dumps(r) + '\n' for r in recs))
    done = [r for r in recs if r.get('result') is not None]
    hits = sum(r['result'] in r['members'] for r in done)
    cur = next((r for r in recs if r['round'] == series_round), None)
    return cur, f"{hits} of {len(done)} (chance {sum(len(r['members']) for r in done) / 100:.2f})"


def mark_families(rows):
    """Other lists table (user 2026-11-10): the strongest numbers (on the most lists of the table)
    get a ⭕ ring, and every family with 2+ different numbers in the table gets one colour square.
    Numbers inside an op's brackets (e.g. 'on EP 41') are left alone.  Display only."""
    tok = re.compile(r'(?<![\d(])(\d\d)(?!\d)')
    def outside(cell):
        return re.sub(r'\([^)]*\)', lambda m: ' ' * len(m.group(0)), cell)
    cnt = {}
    for r in rows[1:]:
        for v in {m.group(1) for m in tok.finditer(outside(r[1]))}:
            cnt[v] = cnt.get(v, 0) + 1
    if not cnt:
        return rows, ''
    top = max(cnt.values())
    strong = sorted(v for v, c in cnt.items() if c == top and c >= 2)
    fams = {}
    for v in cnt:
        fams.setdefault(FAMILY[int(v)], set()).add(v)
    fams = sorted(((f, m) for f, m in fams.items() if len(m) >= 2), key=lambda t: (-len(t[1]), t[0]))[:len(FAM_COLORS)]
    col = {v: FAM_COLORS[k] for k, (f, m) in enumerate(fams) for v in m}
    out = [rows[0]]
    times = {}                       # colour count: how many times each family's numbers stand in the table
    for r in rows[1:]:
        c, o = r[1], outside(r[1])
        for m in tok.finditer(o):
            if m.group(1) in col:
                times[col[m.group(1)]] = times.get(col[m.group(1)], 0) + 1
        parts, last = [], 0
        for m in tok.finditer(o):
            v = m.group(1)
            parts.append(c[last:m.start()] + (RING if v in strong else '') + col.get(v, '') + v)
            last = m.end()
        out.append([r[0], ''.join(parts) + c[last:]] + list(r[2:]))
    fl = lambda f: f"{f}-family" if f[0].isdigit() else f
    legend = ((f"{RING} strongest: {' '.join(strong)} (on {top} lists of this table)" if strong else '')
              + ('  ·  ' if strong and fams else '')
              + '  ·  '.join(f"{FAM_COLORS[k]} {fl(f)} {' '.join(sorted(m))}" for k, (f, m) in enumerate(fams)))
    if times:
        fam_of = {FAM_COLORS[k]: f for k, (f, m) in enumerate(fams)}
        order = sorted(times, key=lambda k: (-times[k], FAM_COLORS.index(k)))
        TOP_COLOUR[:] = [order[0], fl(fam_of[order[0]]), sorted(v for v, f in FAMILY.items() if f == fam_of[order[0]]), times[order[0]]]
        legend += ("\n\n**Colour count** (times each family's numbers stand in this table, highest first): "
                   + '  ·  '.join((f"**{k} {fl(fam_of[k])} {times[k]}**" if times[k] == times[order[0]] else f"{k} {fl(fam_of[k])} {times[k]}")
                                  for k in order))
    return out, legend


def _near(r):
    """The result and the numbers one digit-step away from it (tens or units +-1, wrapping)."""
    a, b = r // 10, r % 10
    return {r, ((a + 1) % 10) * 10 + b, ((a - 1) % 10) * 10 + b, a * 10 + (b + 1) % 10, a * 10 + (b - 1) % 10}


def _scan(md):
    """Every number on a page with the place it stands (table cells and '**Name:** ...' lines),
    the same places the ⭕ Where section looks at.  Yields (place, value, text, has_op)."""
    tok = re.compile(r'(?<!\d)(\d\d)(?!\d)( \([^)]*\))?')
    head, sec = None, ''
    def grab(cell, allnum):
        c = strip_marks(cell.replace('**', ''))
        for m in tok.finditer(c):
            if allnum or m.group(2):
                yield int(m.group(1)), m.group(1) + (m.group(2) or ''), bool(m.group(2))
    for ln in md.split('\n'):
        if ln.startswith('## ') or ln.startswith('### '):
            sec = re.sub(r':.*', '', ln.lstrip('# ')); head = None; continue
        if ln.startswith('|'):
            cells = [c.strip() for c in ln.strip().strip('|').split('|')]
            if re.match(r'^[-| ]+$', ln.strip()):
                continue
            if head is None:
                head = cells; continue
            if sec.startswith('Result check') or sec.startswith(RING) or sec.startswith('Watch lines'):   # not a ⭕ section
                continue
            if sec.startswith(('🆕 NEW FINAL 4', '🎯 FINAL 2')):   # display only: not a list of its own, no votes
                continue
            for i, c in enumerate(cells[1:], 1):
                if head[i].lower().startswith(('live', 'votes', 'from which', 'source', 'op on', 'times', 'places')):
                    continue
                lab = f"{cells[0].replace('**', '')}" + ('' if head[i].startswith('Numbers') else f" · {head[i]}")
                pre = '' if sec.startswith('Other lists') else re.sub(r' with operations$', '', sec) + ' · '
                for v, t, op in grab(c, bool(re.fullmatch(r'[\d\s·*]+', strip_marks(c.replace('**', ''))))):
                    yield pre + lab, v, t, op
        elif ln.startswith('**') and ':**' in ln and not ln.startswith('**Colour count') and not sec.startswith(('🆕 NEW FINAL 4', '🎯 FINAL 2')):
            name, rest = ln.split(':**', 1)
            rest = re.sub(r'\(live[^)]*\)', '', rest)
            nm = name.strip('*')
            lab = 'ONE-MEN-ARMY ascending' if nm == 'Ascending' and sec.startswith('ONE-MEN') else nm
            for v, t, op in grab(rest, '(' not in rest):
                yield lab, v, t, op
        else:
            head = None if not ln.strip() else head


def ring_section(prev_md, R, label):
    """'Where R was' (user 2026-11-09, screenshot Y48): every place on the previous page where the
    result itself (exact, bold) or a number one step away from it stood, marked with a red ring."""
    near = _near(R)
    rows = []
    for place, v, t, op in _scan(prev_md):
        if v in near:
            m = f"{RING}{t}"
            m = f"**{m}**" if v == R else m + ' near'
            if rows and rows[-1][0] == place:
                rows[-1][1].append(m)
            else:
                rows.append([place, [m]])
    if not rows:
        return f"\n## {RING} Where {R:02d} was on the {label} page\n\n{R:02d} and its one-step neighbours were on no list of the {label} page.\n"
    body = '\n'.join(f"| {a} | {' · '.join(b)} |" for a, b in rows)
    return (f"\n## {RING} Where {R:02d} was on the {label} page ({RING} bold = exact, {RING} near = one digit-step away: "
            f"{' '.join(f'{v:02d}' for v in sorted(_near(R) - {R}))})\n| Where | Marked |\n|---|---|\n{body}\n")


STRONGEST = []
STRONG_LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rrr_records', 'strongest_live.jsonl')


def strongest_live(series_round, res=None, entry=None):
    """Live log of the page's ⭕ strongest 4 (saved by the page of round N, scored by its result)."""
    recs = [json.loads(l) for l in open(STRONG_LOG)] if os.path.exists(STRONG_LOG) else []
    if entry:
        recs = [r for r in recs if r['round'] != entry['round']] + [entry]
    if res is not None:
        for r in recs:
            if r['round'] == series_round:
                r['result'] = res
    with open(STRONG_LOG, 'w') as fh:
        fh.write(''.join(json.dumps(r) + '\n' for r in recs))
    done = [r for r in recs if r.get('result') is not None]
    cur = next((r for r in recs if r['round'] == series_round), None)
    return cur, f"{sum(r['result'] in r['nums'] for r in done)} of {len(done)} (chance {sum(len(r['nums']) for r in done) / 100:.2f})"


OPH_LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rrr_records', 'ophistory_live.jsonl')
OPN = {0: 'nc', 1: '+1', 2: '+2', 3: 'c-2', 4: 'c-1', 5: 'cut', 6: 'c+1', 7: 'c+2', 8: '-2', 9: '-1'}


def op_history(fl):
    """OP HISTORY 4 (user 2026-11-11: pick the operation history says is most suitable - same op,
    nc->cut, -1->nc, +1->cut, sign change, +-1, xy/yx crossed).  tools/op_transform_study.py model:
    A = op into the EP -> next op, B = ROOT op -> op on ROOT; every change counted from the chart's
    past.  Walk-forward 5,778 low-repeat predictions: top 4 A 5.1%, B 4.9% vs chance 4.4%."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from op_transform_study import Model, step, T, U
    low = len(fl) > 300 and sum(a // 10 == b // 10 for a, b in zip(fl, fl[1:])) / (len(fl) - 1) < 0.06
    MA, MB, last = Model(), Model(), {}
    for i in range(1, len(fl) - 1):
        ep, nx = fl[i], fl[i + 1]
        if i >= 2:
            MA.learn(step(fl[i - 2], fl[i - 1]), step(fl[i - 1], ep))
        j = last.get(ep)
        if j is not None and j + 1 < i:
            MB.learn(step(ep, fl[j + 1]), step(fl[j + 1], nx))
        last[ep] = i
    if len(fl) >= 3:
        MA.learn(step(fl[-3], fl[-2]), step(fl[-2], fl[-1]))
    ep = fl[-1]; j = max((k for k in range(len(fl) - 1) if fl[k] == ep), default=None)
    av = T(ep) if low else None
    cands = [n for n in range(100) if av is None or T(n) != av]
    out = {}
    for lab, M, base, src in (('A', MA, ep, step(fl[-2], ep)), ('B', MB, fl[j + 1] if j is not None else None, None)):
        if lab == 'B':
            if base is None:
                continue
            src = step(ep, base)
        st, su = M.side_scores(src, 0), M.side_scores(src, 1)
        sc = {n: st[(T(n) - T(base)) % 10] * su[(U(n) - U(base)) % 10] for n in cands}
        top = sorted(cands, key=lambda n: -sc[n])[:4]
        out[lab] = (base, [(n, f"{OPN[(T(n) - T(base)) % 10]}/{OPN[(U(n) - U(base)) % 10]}") for n in top])
    # C: the 4 best fixed EP/ROOT direct rules on low-repeat charts (tools/ep_root_direct_study.py,
    # 5,778 rounds: 1.44 / 1.38 / 1.35 / 1.33% each vs ~1.1% chance, both halves steady)
    if low and j is not None:
        root = fl[j + 1]; eo, ro = step(fl[-2], ep), step(ep, root)
        rules = [('EP op crossed, x sign, y cut sw', ep, (eo[1], eo[0]), lambda a: -a, lambda a: a + 5),
                 ('ROOT op crossed, x -1, y cut sw', ep, (ro[1], ro[0]), lambda a: a - 1, lambda a: a + 5),
                 ('ROOT op, both signs', ep, ro, lambda a: -a, lambda a: -a),
                 ('EP op crossed, y sign', ep, (eo[1], eo[0]), lambda a: a, lambda a: -a)]
        L = []
        for nm, b, s_, fx, fy in rules:
            n = ((T(b) + fx(s_[0])) % 10) * 10 + (U(b) + fy(s_[1])) % 10
            if n not in [q for q, _ in L]:
                L.append((n, f"{OPN[(T(n) - T(ep)) % 10]}/{OPN[(U(n) - U(ep)) % 10]} on EP"))
        out['C'] = (ep, L)
    return out


def oph_live(series_round, res=None, entry=None):
    recs = [json.loads(l) for l in open(OPH_LOG)] if os.path.exists(OPH_LOG) else []
    if entry:
        recs = [r for r in recs if r['round'] != entry['round']] + [entry]
    if res is not None:
        for r in recs:
            if r['round'] == series_round:
                r['result'] = res
    with open(OPH_LOG, 'w') as fh:
        fh.write(''.join(json.dumps(r) + '\n' for r in recs))
    done = [r for r in recs if r.get('result') is not None]
    cur = next((r for r in recs if r['round'] == series_round), None)
    lv = {k: f"{sum(r['result'] in r[k] for r in done if k in r)} of {sum(k in r for r in done)}" for k in ('A', 'B', 'C')}
    return cur, lv


NEAR_LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rrr_records', 'near8_live.jsonl')


def near8_live(series_round, res=None, entry=None):
    """NEAR 8 live log (2026-11-11, tools/f4_step_study.py): MASTER and #2 with one digit +-1.
    Low-repeat logged rounds 30 of 281 vs chance 19.6 (x1.53; live x1.45, history x1.65); normal charts at chance."""
    recs = [json.loads(l) for l in open(NEAR_LOG)] if os.path.exists(NEAR_LOG) else []
    if entry:
        recs = [r for r in recs if r['round'] != entry['round']] + [entry]
    if res is not None:
        for r in recs:
            if r['round'] == series_round:
                r['result'] = res
    with open(NEAR_LOG, 'w') as fh:
        fh.write(''.join(json.dumps(r) + '\n' for r in recs))
    done = [r for r in recs if r.get('result') is not None]
    cur = next((r for r in recs if r['round'] == series_round), None)
    return cur, f"{sum(r['result'] in r['nums'] for r in done)} of {len(done)} (chance {sum(len(r['nums']) for r in done) / 100:.2f})"


STEP_LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rrr_records', 'tensstep8_live.jsonl')


def tensstep8_live(series_round, res=None, entry=None):
    """TENS-STEP 8 live log (user 2026-11-11 'close with +1 -1 +2 -2'; tools/f4_change_study.py): FINAL 4 numbers with
    the tens -1 / -2.  Low-repeat logged rounds: tens -1 24/285 (x2.45; live x2.58, history x2.27), tens -1/-2 41/285
    vs 19.3 (x2.12); cut changes were below chance."""
    global NEAR_LOG
    keep = NEAR_LOG
    NEAR_LOG = STEP_LOG
    try:
        return near8_live(series_round, res, entry)
    finally:
        NEAR_LOG = keep


CW3_LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rrr_records', 'closeweak3_live.jsonl')


def closeweak3_live(series_round, res=None, entry=None):
    """CLOSE weak 3 live log (user 2026-11-11, Z70-Z75 'open and close from weak'): the 3 weakest CLOSE
    digits.  419 logged rounds: weakest 3 positions 30% vs strongest 3 32% (chance 30%) - watch only."""
    recs = [json.loads(l) for l in open(CW3_LOG)] if os.path.exists(CW3_LOG) else []
    if entry:
        recs = [r for r in recs if r['round'] != entry['round']] + [entry]
    if res is not None:
        for r in recs:
            if r['round'] == series_round:
                r['result'] = res
    with open(CW3_LOG, 'w') as fh:
        fh.write(''.join(json.dumps(r) + '\n' for r in recs))
    done = [r for r in recs if r.get('result') is not None]
    cur = next((r for r in recs if r['round'] == series_round), None)
    return cur, f"{sum(r['result'] % 10 in r['digits'] for r in done)} of {len(done)} (chance 30%)"


OS4_LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rrr_records', 'openstrong4_live.jsonl')


def openstrong4_live(series_round, res=None, entry=None):
    """OPEN-STRONG 4 live log (user 2026-11-11, Z61): STRONG 20 numbers with tens = OPEN digit,
    OCJP rank order, first 4 (DataProcessing._open_strong4).  Z pages 7 of 60 vs 2.4; X/Y not confirmed."""
    global NEAR_LOG
    keep = NEAR_LOG
    NEAR_LOG = OS4_LOG
    try:
        return near8_live(series_round, res, entry)
    finally:
        NEAR_LOG = keep


MFAM_LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rrr_records', 'masterfam_live.jsonl')


def masterfam_live(series_round, res=None, entry=None):
    """MASTER family live log (user 2026-11-11, Z30: MASTER 14 and result 96 same family).
    tools/f4_family_study.py: low-repeat charts 32 of 267 vs chance 19.9 (x1.6); normal charts at chance."""
    recs = [json.loads(l) for l in open(MFAM_LOG)] if os.path.exists(MFAM_LOG) else []
    if entry:
        recs = [r for r in recs if r['round'] != entry['round']] + [entry]
    if res is not None:
        for r in recs:
            if r['round'] == series_round:
                r['result'] = res
    with open(MFAM_LOG, 'w') as fh:
        fh.write(''.join(json.dumps(r) + '\n' for r in recs))
    done = [r for r in recs if r.get('result') is not None]
    cur = next((r for r in recs if r['round'] == series_round), None)
    return cur, f"{sum(r['result'] in r['nums'] for r in done)} of {len(done)} (chance {sum(len(r['nums']) for r in done) / 100:.2f})"


def strongest_section(md, label, k=4, avoid=None):
    """The same ⭕ view for the CURRENT page (user 2026-11-10, screenshot Z23): before the result
    is known, the numbers standing in the most places of this page, each with its places and how
    many places its one-step neighbours hold.  Display only - not a prediction."""
    places = {}
    for place, v, t, op in _scan(md):
        places.setdefault(v, [])
        if place not in places[v]:
            places[v].append(place)
    if not places:
        return ''
    # low tens-repeat chart: the EP's tens digit is left out, as in FINAL 4 (DataProcessing._tens_avoid)
    top = sorted((v for v in places if avoid is None or v // 10 != avoid), key=lambda v: (-len(places[v]), v))[:k]
    STRONGEST[:] = top
    rows = []
    for v in top:
        nb = sum(len(places.get(u, [])) for u in _near(v) - {v})
        rows.append(f"| {RING}**{v:02d}** | {len(places[v])} | {nb} | {' · '.join(places[v])} |")
    return (f"\n## {RING} Strongest on the {label} page (the {k} numbers in the most places; no result yet)\n"
            + (f"EP tens {avoid} left out (this chart repeats tens < 6%).\n\n" if avoid is not None else '')
            + f"| Number | Places | Near places (one step) | Where |\n|---|---|---|---|\n" + '\n'.join(rows) + '\n')


def render(md, width=None):
    """Terminal view: every markdown table becomes a box whose top bar names the
    EP and ROOT with their operations (user 2026-11-09), taken from the heading above."""
    B, N = '\x1b[1m', '\x1b[0m'
    bold = lambda s: re.sub(r'\*\*(.+?)\*\*', B + r'\1' + N, s)
    plain = lambda s: s.replace('**', '') + ' ' * sum(s.count(w) for w in WIDE)   # ⭕ and colour squares are 2 columns wide
    W = min(width or _cols(), 230) - 1
    out, tbl = [], []
    title = ['']
    ribbon = ['']     # 🏆 SUPREME-40 (team): gold border + ribbon label (user 2026-11-30, like the 3RRR STRONG ribbon table)
    GOLD, RIB = '\x1b[1;33m', '\x1b[1;30;43m'
    def flush():
        if not tbl:
            return
        start = len(out)
        if ribbon[0]:
            title[0] = ribbon[0]
        rows = [[c.strip() for c in r.strip().strip('|').split('|')] for r in tbl if not re.match(r'^\|[-|]+\|$', r.strip())]
        w = [max(len(plain(r[k])) for r in rows) for k in range(len(rows[0]))]
        t = title[0]
        # fit the box inside the terminal (user paste X33: wide rows wrapped and
        # overwrote each other): shrink the widest column, cells wrap inside it
        while 2 + sum(x + 3 for x in w) + 1 > W and max(w) > 6:
            w[w.index(max(w))] -= 1
        inner = sum(x + 2 for x in w) + len(w) - 1
        if t and len(t) + 2 > inner:
            w[-1] += len(t) + 2 - inner; inner = len(t) + 2
        line = lambda a, b, c: '  ' + a + b.join('─' * (x + 2) for x in w) + c
        if t:
            out.append('  ┌' + '─' * inner + '┐')
            out.append('  │ ' + B + t + N + ' ' * (inner - len(t) - 1) + '│')
            out.append(line('├', '┬', '┤'))
        else:
            out.append(line('┌', '┬', '┐'))
        for k, r in enumerate(rows):
            # wrap by screen width: each 2-column mark becomes two private chars while wrapping
            enc = lambda s: functools.reduce(lambda a, kw: a.replace(kw[1], chr(0xE000 + kw[0]) + '\ue0ff'), enumerate(WIDE), s)
            dec = lambda s: functools.reduce(lambda a, kw: a.replace(chr(0xE000 + kw[0]) + '\ue0ff', kw[1]), enumerate(WIDE), s)
            parts = [[c] if len(plain(c)) <= w[i] else [dec(x.replace('\x00', ' ')) for x in textwrap.wrap(enc(c.replace('**', '')).replace(' (', '\x00('), w[i], break_on_hyphens=False)] or [''] for i, c in enumerate(r)]
            for j in range(max(len(x) for x in parts)):
                cells = [x[j] if j < len(x) else '' for x in parts]
                out.append('  │' + '│'.join(' ' + bold(c) + ' ' * (w[i] - len(plain(c)) + 1) for i, c in enumerate(cells)) + '│')
            out.append(line('├', '┼', '┤') if k < len(rows) - 1 else line('└', '┴', '┘'))
        tbl.clear()
        if ribbon[0]:
            for j in range(start, len(out)):
                out[j] = re.sub(r'([┌┐└┘├┤┬┴┼─│]+)', GOLD + r'\1' + N, out[j])
            if t:
                out[start + 1] = '  ' + GOLD + '│' + N + RIB + t.center(inner) + N + GOLD + '│' + N
            ribbon[0] = ''
    for ln in md.split('\n'):
        if ln.startswith('|'):
            tbl.append(ln); continue
        flush()
        if ln.startswith('#'):
            out.append('  ' + B + '■ ' + ln.lstrip('# ') + N)
            m = re.search(r'EP \d+ \([^)]*\), ROOT \d+ \([^)]*\)', ln)
            title[0] = m.group(0) if m else ''
            ribbon[0] = (f"★  SUPREME-40 (TEAM)  —  {title[0]}  ★" if 'SUPREME-40' in ln and title[0] else '')
        elif ln:
            out += ['  ' + bold(x) for x in textwrap.wrap(ln, min(190, W - 4))]
        else:
            out.append('')
    flush()
    return '\n'.join(out)


# 5 stars (red, blue, green, yellow, white): the local output window starts after this
# line, with the same tables and order as the chat reply (user 2026-11-09).
FIVE_STARS = '  ' + '  '.join(f'\033[1;{c}m★\033[0m' for c in (31, 34, 32, 33, 97))


def _label_from_datasets(text):
    """Round label (e.g. Z9) of a local run: the rrr_datasets/<s><n>.txt with the same numbers."""
    import glob
    want = re.findall(r'\d\d|\*\*', text)
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rrr_datasets')
    for f in sorted(glob.glob(os.path.join(base, '*.txt')), key=os.path.getmtime, reverse=True):
        m = re.match(r'([a-z]+)(\d+)\.txt$', os.path.basename(f))
        if m and re.findall(r'\d\d|\*\*', open(f).read()) == want:
            return f'{m.group(1).upper()}{m.group(2)}'
    return ''


def all_lists_section(md, P):
    """ALL LISTS, UNIQUE (user AE93): every number of FINAL 4, the OPEN/CLOSE lines, KING PICK,
    SHADOW 4, the watch lines, FINAL 10 and FINAL 8, each once, with its op on the ROOT and how
    many of those lists hold it; strongest (most lists) first. Display only, put right under
    the OCJP FINAL 4 table."""
    def two(s):
        return re.findall(r'(?<!\d)\d\d(?!\d)', s)

    def line(prefix):
        L = next((s for s in md.split('\n') if s.startswith(prefix)), None)
        if L is None:
            return []
        body = L.split(':** ', 1)[1] if ':** ' in L else ''
        if re.match(r'\d\d', body):   # plain list after the label (FINAL 10, FINAL 8, grid)
            return two(re.sub(r'\([^)]*\)', '', body.split('(live')[0]))
        b = re.findall(r'\*\*([\d · ]+)\*\*', L)
        return two(b[-1]) if b else []

    def row(prefix):
        m = re.search(r'^\| ' + re.escape(prefix) + r'[^|]*\| ([^|]*)\|', md, re.M)
        return two(re.sub(r'\([^)]*\)', '', m.group(1))) if m else []

    lists = [('FINAL 4', [d['n'] for d in P['f4']]),
             ('Grid', line('**OPEN × CLOSE grid (9):**')),
             ('OPEN 1 × CLOSE 4', line('**OPEN 1 × CLOSE 4**')),
             ('OPEN CUT × CLOSE 4', line('**OPEN CUT × CLOSE 4**')),
             ('KING PICK', row('KING PICK')),
             ('SHADOW 4', row('SHADOW 4')),
             ('HUNTER 20', row('HUNTER 20')),
             ('FULL CUT 4', row('FULL CUT 4')),
             ('yx CUT 12', row('yx CUT 12')),
             ('BULL PICK OPS ON EP 8', row('BULL PICK OPS ON EP 8')),
             ('STRONGEST FAMILY', row('STRONGEST FAMILY')),
             ('MASTER CHANGED OPS 10', row('MASTER CHANGED OPS 10')),
             ('FINAL 10', line('**OCJP FINAL 10:**')),
             ('FINAL 8', line('**FINAL 8 (FINAL 4'))]
    lists = [(n, L) for n, L in lists if L]
    order, cnt = [], {}
    for _, L in lists:
        for v in dict.fromkeys(L):
            if v not in cnt:
                order.append(v); cnt[v] = 0
            cnt[v] += 1
    if not order:
        return md
    order.sort(key=lambda v: -cnt[v])   # stable: same count keeps first-seen order
    root = P['root']
    out = [f"### ALL LISTS, UNIQUE: {len(order)} numbers from {len(lists)} lists (FINAL 4, grid, OPEN 1 / CUT × CLOSE 4, "
           f"KING, SHADOW, watch lines, FINAL 10, FINAL 8), op on ROOT {root}, most lists first",
           f"**Total: {len(order)} unique numbers** ({sum(len(set(L)) for _, L in lists)} list places). "
           + ' · '.join(f"{n} {len(set(L))}" for n, L in lists) + "\n"]
    # one table, one border (user AE93): blocks of 10 stacked as Number / Op / Lists rows
    rows_ = []
    for i in range(0, len(order), 10):
        ch = order[i:i + 10]
        pad = [''] * (10 - len(ch))
        rows_ += [['Number'] + [f"**{v}**" for v in ch] + pad,
                  [f'Op on ROOT {root}'] + [op_on(root, v) for v in ch] + pad,
                  ['Lists'] + [str(cnt[v]) for v in ch] + pad]
    out.append(mk(rows_) + '\n')
    out.append("Display only: a number on many lists is not more likely to come (tested: triple-star 1.7% vs 1.2% per number, "
               "no FINAL 4 gain). No hit is promised.\n")
    sec = '\n'.join(out)
    k = md.find('\n### OCJP FINAL 10 with operations')
    if k < 0:
        k = md.find('\n### FINAL 8 / Count 2+')
    return md[:k] + '\n' + sec + md[k:] if k >= 0 else md + '\n' + sec


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__); return
    path = a[0]
    md_out = a[a.index('--md') + 1] if '--md' in a else None
    label = a[a.index('--round') + 1] if '--round' in a else None
    text = open(path).read()
    prev_text, res = drop_last_number(text)
    if label is None:
        m = re.match(r'([a-z]+)(\d+)\.txt$', os.path.basename(path))
        label = f'{m.group(1).upper()}{m.group(2)}' if m else _label_from_datasets(text)
    jobs = [_run(prev_text), _run(prev_text, dump=True), _run(text), _run(text, dump=True)]
    for k, (p, _) in enumerate(jobs):
        p.stdin.write(_feed(prev_text) if k < 2 else _feed(text)); p.stdin.close()
    prevL, prevD, curL, curD = [_finish(p, j) for p, j in jobs]
    curP = parse(curL)
    md = build(label, parse(prevL), prevD, curP, res, curD)
    # OCJP FINAL 10 with operations (user 2026-11-15: same window in local runs as in chat)
    try:
        f10 = final10_section(curP, text)
        i = md.find('\n### FINAL 8 / Count 2+')
        md = md[:i] + '\n' + f10 + md[i:] if i >= 0 else md + '\n' + f10
    except Exception:
        pass
    # red rings on the previous page's numbers that matched / were one step from the result
    # (local runs too: the previous page is rrr_outputs/<round>.md of the result's round)
    prev_md = prev_lab = None
    if md_out and res is not None:
        m = re.match(r'(.*?)([a-z]+)(\d+)\.md$', md_out)
        if m:
            prev_md = f"{m.group(1)}{m.group(2)}{int(m.group(3)) - 1}.md"
            prev_lab = f"{m.group(2).upper()}{int(m.group(3)) - 1}"
    elif res is not None and re.match(r'[A-Z]+\d+$', label or ''):
        prev_md = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rrr_outputs', label.lower() + '.md')
        prev_lab = label
    if True:
        if prev_md and os.path.exists(prev_md):
            sec = ring_section(open(prev_md).read(), int(res), prev_lab)
            oc_, olv = oph_live(label, int(res))
            if oc_:
                sec += ''.join(f"\n{RING} OP HISTORY {k} of the {prev_lab} page ({' '.join(f'{v:02d}' for v in oc_[k])}): "
                               f"{'✓ held' if int(res) in oc_[k] else '✗'} {res:02d} · live {olv[k]} (chance 4%)\n" for k in ('A', 'B', 'C') if k in oc_)
            nr, nlv = near8_live(label, int(res))
            if nr:
                sec += (f"\n{RING} NEAR 8 of the {prev_lab} page ({' '.join(f'{v:02d}' for v in nr['nums'])}): "
                        f"{'✓ held' if int(res) in nr['nums'] else '✗'} {res:02d} · live {nlv}\n")
            ts_, tlv = tensstep8_live(label, int(res))
            if ts_:
                sec += (f"\n{RING} TENS-STEP 8 of the {prev_lab} page ({' '.join(f'{v:02d}' for v in ts_['nums'])}): "
                        f"{'✓ held' if int(res) in ts_['nums'] else '✗'} {res:02d} · live {tlv}\n")
            mf, mlv = masterfam_live(label, int(res))
            if mf:
                sec += (f"\n{RING} MASTER {mf['master']:02d} family of the {prev_lab} page ({' '.join(f'{v:02d}' for v in mf['nums'])}): "
                        f"{'✓ held' if int(res) in mf['nums'] else '✗'} {res:02d} · live {mlv}\n")
            cur, lv = strongest_live(label, int(res))
            if cur:
                sec += (f"\n{RING} strongest 4 of the {prev_lab} page ({' '.join(f'{v:02d}' for v in cur['nums'])}): "
                        f"{'✓ held' if int(res) in cur['nums'] else '✗'} {res:02d} · live {lv}\n")
            i = md.find('\nThe earlier ')
            md = md[:i] + '\n' + sec + md[i:] if i >= 0 else md + sec
    # the same ⭕ view for the current page, just before the OCJP FINAL 4 section
    cur_lab = re.sub(r'\d+$', lambda m: str(int(m.group()) + 1), label) if re.search(r'\d+$', label or '') else 'current'
    mcw = re.search(r'^\*\*CLOSE weak 3\*\* \([^)]*\)[^:]*: ([\d ·]+)', md, re.M)
    if mcw and re.search(r'\d+$', label or ''):
        closeweak3_live(None, entry={'round': cur_lab, 'digits': [int(x) for x in re.findall(r'\d', mcw.group(1))]})
    mo4 = re.search(r'^\*\*OPEN-STRONG 4\*\* \(STRONG 20[^:]*: (.*)', md, re.M)
    if mo4 and re.search(r'\d+$', label or ''):
        openstrong4_live(None, entry={'round': cur_lab, 'nums': [int(x) for x in re.findall(r'\*\*(\d\d)\*\*', mo4.group(1).split(' (live')[0])]})
    fl = [int(x) for x in re.findall(r'(?<![\d*])\d\d(?![\d*])', text)]
    rep_ = sum(a // 10 == b // 10 for a, b in zip(fl, fl[1:])) / max(1, len(fl) - 1)
    sec = strongest_section(md, cur_lab, avoid=fl[-1] // 10 if len(fl) > 300 and rep_ < 0.06 else None)
    if STRONGEST and re.search(r'\d+$', label or ''):
        strongest_live(None, entry={'round': cur_lab, 'nums': STRONGEST})
    # OP HISTORY 4 (models A / B), just before the OCJP FINAL 4 section
    oh = op_history(fl)
    if oh:
        _, lv0 = oph_live(None)
        frm = lambda k, b: {'A': f'op into EP {fl[-2]:02d}→{fl[-1]:02d}', 'B': f'ROOT op {fl[-1]:02d}→{b:02d}',
                            'C': 'best 4 direct EP/ROOT rules'}[k]
        rows_ = [f"| {k} | {frm(k, b)} | "
                 + ' · '.join(f"**{n:02d}** ({o})" for n, o in L4) + f" | {lv0[k]} |" for k, (b, L4) in oh.items()]
        sec2 = (f"\n## OP HISTORY 4: the ops history says come next (on {cur_lab})\n"
                f"Learned from this chart's past: after an op, how often the next op was the same, sign flipped, ±1/±2, cut switched, or crossed xy/yx. "
                f"A applies it on the EP, B on the ROOT. Walk-forward 5,778 low-repeat rounds: top 4 held 5.1% (A) / 4.9% (B) vs chance 4.4% — close to chance. C = the 4 best of 200 fixed rules (EP or ROOT op on EP or ROOT, as is or crossed, each side same / cut sw / sign / ±1): 1.33–1.44% each vs ~1.1%.\n\n"
                f"| Model | From | 4 numbers (op) | Live |\n|---|---|---|---|\n" + '\n'.join(rows_) + '\n')
        k3 = md.find('\n## OCJP FINAL 4 with operations')
        md = md[:k3] + '\n' + sec2 + md[k3:] if k3 >= 0 else md + sec2
        if re.search(r'\d+$', label or ''):
            oph_live(None, entry={'round': cur_lab, **{k: [n for n, _ in L4] for k, (b, L4) in oh.items()}})
    # MASTER family under the FINAL 4 table (low tens-repeat charts only; normal charts at chance)
    mm = re.search(r'\| \*\*MASTER = 1\*\* \| \*\*(\d\d)\*\*', md)
    av_ = fl[-1] // 10 if len(fl) > 300 and rep_ < 0.06 else None
    if mm and av_ is not None:
        mv = int(mm.group(1)); fam = FAMILY[mv]
        mem = sorted(v for v, f in FAMILY.items() if f == fam and v // 10 != av_)
        flab = f"{fam}-family" if fam[0].isdigit() else fam
        line = (f"\n**MASTER {mv:02d} family** ({flab}, EP tens {av_} out): {' '.join(f'{v:02d}' for v in mem)}"
                f" (logged low-repeat rounds 32 of 267 vs chance 19.9; live {masterfam_live(None)[1]})\n")
        # NEAR 8: MASTER and #2 with one digit +-1 (tens or units), FINAL 4 and EP tens left out
        m2 = re.search(r'\n\| 2 \| \*\*(\d\d)\*\*', md)
        f4n = [int(x) for x in re.findall(r'\n\| (?:\*\*MASTER = 1\*\*|[234]) \| \*\*(\d\d)\*\*', md)]
        if m2:
            nb = lambda n: [((n // 10 + d) % 10) * 10 + n % 10 for d in (1, -1)] + [(n // 10) * 10 + (n % 10 + d) % 10 for d in (1, -1)]
            near = []
            for base in (mv, int(m2.group(1))):
                for v in nb(base):
                    if v not in near and v not in f4n and v // 10 != av_:
                        near.append(v)
            line += (f"\n**NEAR 8** (MASTER {mv:02d} and #2 {int(m2.group(1)):02d}, one digit ±1): {' '.join(f'{v:02d}' for v in near)}"
                     f" (logged low-repeat rounds 30 of 281 vs chance 19.6; live {near8_live(None)[1]})\n")
            if re.search(r'\d+$', label or ''):
                near8_live(None, entry={'round': cur_lab, 'nums': near})
        # TENS-STEP 8: every FINAL 4 number with the tens -1, then with the tens -2
        if f4n:
            st8 = []
            for d in (9, 8):
                for n in f4n:
                    v = ((n // 10 + d) % 10) * 10 + n % 10
                    if v not in st8 and v not in f4n and v // 10 != av_:
                        st8.append(v)
            line += (f"\n**TENS-STEP 8** (FINAL 4 with the tens −1, then −2): {' '.join(f'{v:02d}' for v in st8)}"
                     f" (logged low-repeat rounds: tens −1 24 of 285 vs 9.8, tens −1/−2 41 of 285 vs 19.3; live {tensstep8_live(None)[1]})\n")
            if re.search(r'\d+$', label or ''):
                tensstep8_live(None, entry={'round': cur_lab, 'nums': st8})
        k2 = md.find('\n### FINAL 8')
        md = md[:k2] + '\n' + line + md[k2:] if k2 >= 0 else md + line
        if re.search(r'\d+$', label or ''):
            masterfam_live(None, entry={'round': cur_lab, 'master': mv, 'nums': mem})
    k = md.find('\n## OCJP FINAL 4 with operations')
    md = md[:k] + '\n' + sec + md[k:] if k >= 0 else md + sec
    try:
        md = all_lists_section(md, curP)
    except Exception:
        pass
    # 🟧⬜🟩 BHARAT BUILDER 60 + Saffron / White / Green STAR 5 at the very end (user AF146/AF150; local runs too)
    try:
        import builder60
        _cwd = os.getcwd(); os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
        try:
            md = md.rstrip('\n') + '\n' + builder60.page_section(md, cur_lab)
        finally:
            os.chdir(_cwd)
    except Exception as e:
        md += f"\n(BHARAT BUILDER not available: {e})\n"
    try:
        md = fill_builder_families(md)
    except Exception:
        md = re.sub(r'⟪(?:B60|L80)(N?:[^⟫]*|ALL)⟫', '-', md)
    try:
        md = md.rstrip('\n') + '\n' + fireflame_section(curP, curD)      # FIRE-FLAME-FROM 20: very last table
        md = md.rstrip('\n') + '\n' + fff40_section(curP, curD)          # FIRE-FLAME-FROM 40 right after FFF 30
        md = md.rstrip('\n') + '\n' + supreme40_section(curP, curD)      # 🏆 SUPREME-40 next to FFF-40
    except Exception:
        pass
    if md_out:
        with open(md_out, 'w') as fh:
            fh.write(md)
    print('\n' + FIVE_STARS)
    print(render(md))


if __name__ == '__main__':
    main()
