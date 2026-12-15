"""SPL daily runner (user 2026-12-04: 'Single Prediction Logic, all sets of dpbossss + lottoluck, pass count per day').
run       : read every chart once (gently), score open SPL picks whose next result appeared, make a new pick for every chart.
show DAY  : print DAY's SPL table.   Data: spl/picks.json (open picks), spl/days/DAY.json (scored), spl/tracker.md.
A dpbossss result counts for the calendar day of (time found - 7 h) (runs are at day end and 06:05); lottoluck uses its own dates.
SPL = HGB scorer (spl/spl_final.pkl), unseen-test top-1 1.279% v 1% chance on 72,663 dpbossss rounds (lottoluck at chance)."""
import sys, os, json, re, datetime, pickle, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import importlib.util as _u
def _nx(day):   # the day the 'next' lists are for (user 2026-12-08: 'no date for next 40, how can we know')
    return (datetime.date.fromisoformat(day) + datetime.timedelta(days=1)).strftime('%a %d %b %Y')
def _mod(n, p):
    sp = _u.spec_from_file_location(n, p); m = _u.module_from_spec(sp); a = sys.argv; sys.argv = ['x']; sp.loader.exec_module(m); sys.argv = a; return m
F = _mod('spl_fetch_mod', 'tools/spl_fetch.py') if False else None
def fetch_mod():
    src = open('tools/spl_fetch.py').read().split('which = ')[0]; g = {'__file__': os.path.abspath('tools/spl_fetch.py')}; exec(src, g); g['PAUSE'] = 1.2; return g
MOD = _mod('spl_model_mod', 'tools/spl_model.py')
PK, DD = 'spl/picks.json', 'spl/days'; os.makedirs(DD, exist_ok=True)
nice_name = lambda key: key.split('_', 1)[1].replace('-', ' ').title() + (' (dpboss)' if key.startswith('dp_') else ' (lottoluck)')
def pick_for(digits):
    M = pickle.load(open('spl/spl_final.pkl', 'rb')) if not hasattr(pick_for, 'M') else pick_for.M; pick_for.M = M
    *_, (t, X) = MOD.feats(digits, start=len(digits)); return int(np.argmax(M.predict_proba(X)[:, 1]))
def top40_for(digits):
    pick_for(digits); *_, (t, X) = MOD.feats(digits, start=len(digits)); return sorted(int(v) for v in np.argsort(-pick_for.M.predict_proba(X)[:, 1])[:40])
def EDR(day=None):   # EDRPASS 20 (user 2026-12-04); from 08 Dec charts with copied history blocks are left out (fair replay), next ones move up
    if not os.path.exists('spl/edrpass_list.json'): return []      # days before 08 Dec keep the list they were really scored with (honest record)
    L = json.load(open('spl/edrpass_list.json')); bad = set(L.get('excluded_copied_history', []) + L.get('excluded_dead_pattern', [])) if (day or '9999') >= '2026-12-08' else set()
    return [c for c in L['edrpass'] if c not in bad][:20]
def freqk(dig, k):   # MOST-FREQUENT yardstick (user 2026-12-06): the k numbers drawn most often in this chart so far
    return [int(v) for v in np.argsort(-np.bincount([int(x) for x in dig], minlength=100), kind='stable')[:k]]
def freq_back(key, v, day):
    """Most-frequent-1 / -40 for a pick scored before they were saved with it: rebuilt from the chart as it was when the pick was made."""
    f = f'spl/charts/{key}.txt'
    if not os.path.exists(f): return None
    tok = [l.strip() for l in open(f) if l.strip()]
    if key.startswith('dp_'):
        dig = [int(x) for x in tok if x.isdigit()]; a = str(v.get('after', ''))
        if not (a.isdigit() and str(v['result']).isdigit()): return None
        at = [i for i in range(1, len(dig)) if dig[i] == int(v['result']) and dig[i - 1] == int(a)]
        return dig[:at[-1]] if at else None
    return [int(x.split()[1]) for x in tok if len(x.split()) > 1 and x.split()[1].isdigit() and x.split()[0] < day]
def freq_day(D, day):
    """DAY's passes for the most-frequent yardsticks: most-frequent-1 (all charts), most-frequent-40 (EDRPASS charts)."""
    f1 = f40 = 0; E = EDR(day)
    for k, v in D.items():
        fr1, fr40 = v.get('freq1'), v.get('freq40')
        if fr1 is None or ('top40' in v and fr40 is None):
            h = freq_back(k, v, day)
            if h: fr1 = freqk(h, 1)[0] if fr1 is None else fr1; fr40 = freqk(h, 40) if fr40 is None else fr40
        if not str(v['result']).isdigit(): continue
        if fr1 is not None: f1 += int(v['result']) == fr1
        if 'top40' in v and fr40 is not None and k[3:] in E: f40 += int(v['result']) in fr40
    return f1, f40
def _rtail(tok):   # last 12 tokens up to the latest real result (trailing ** placeholders left out)
    t = list(tok)
    while t and t[-1] == '**': t.pop()
    return t[-12:]
def dayfile(day):
    f = f'{DD}/{day}.json'; return json.load(open(f)) if os.path.exists(f) else {}
def run():
    g = fetch_mod(); P = json.load(open(PK)) if os.path.exists(PK) else {}; now = datetime.datetime.now(); dpday = (now - datetime.timedelta(hours=7)).date().isoformat()
    changed = {}; bad = []
    for kind in ('dp', 'll'):
        for slug in open(f'spl/{kind}_slugs.txt').read().split():
            key = f'{kind}_{slug}'
            try: tok = g[kind](slug)
            except Exception as e: bad.append(f'{key}: not read ({str(e)[:60]})'); continue
            if kind == 'dp':
                if len(tok) < 100: continue
                open(f'spl/charts/{key}.txt', 'w').write('\n'.join(tok) + '\n')
                o = P.get(key)
                if o:                                                          # score the open pick: the token right after its history
                    tail = list(o['tail'])
                    while tail and tail[-1] == '**': tail.pop()           # site dropped its trailing ** placeholders (2026-12-09): match on real results only
                    k = len(tail); pos = [i + k for i in range(len(tok) - k + 1) if tok[i:i + k] == tail]
                    if len(pos) != 1: bad.append(f'{key}: history not lined up - pick dropped'); P.pop(key)
                    elif pos[0] < len(tok):
                        j = pos[0]
                        while j < len(tok) - 1 and tok[j] == '**': j += 1             # skip ALL closed days at once (user 2026-12-06, Shagun ** ** ** 72)
                        r = tok[j]
                        if r == '**': o['tail'] = tok[max(0, j + 1 - 12):j + 1]      # only closed days so far: same pick waits for the next result
                        else:
                            D = changed.setdefault(dpday, dayfile(dpday)); D[key] = dict(name=nice_name(key), pick=o['pick'], result=r, ok=int(r) == o['pick'], made=o['made'], after=o.get('after', '-'))
                            if 'top40' in o: D[key].update(top40=o['top40'], ok40=int(r) in o['top40'])
                            for f_ in ('freq1', 'freq40'):
                                if f_ in o: D[key][f_] = o[f_]
                            P.pop(key)
                if key not in P:
                    dig = [int(x) for x in tok if x.isdigit()]
                    if len(dig) >= 100: P[key] = dict(pick=pick_for(dig), tail=_rtail(tok), made=now.strftime('%Y-%m-%d %H:%M'), after=f'{dig[-1]:02d}')
                    if key in P: P[key]['freq1'] = freqk(dig, 1)[0]
                    if key in P and key[3:] in EDR(): P[key]['top40'] = top40_for(dig); P[key]['freq40'] = freqk(dig, 40)
            else:
                if len(tok) < 3: continue
                open(f'spl/charts/{key}.txt', 'w').write('\n'.join(tok) + '\n')
                o = P.get(key); last = tok[-1].split()[0]
                if o:
                    later = [x.split() for x in tok if x.split()[0] > o['last_date']]
                    if later:
                        dday, r = later[0]
                        if r != '**':
                            D = changed.setdefault(dday, dayfile(dday)); D[key] = dict(name=nice_name(key), pick=o['pick'], result=r, ok=int(r) == o['pick'], made=o['made'])
                            if 'freq1' in o: D[key]['freq1'] = o['freq1']
                        P.pop(key)
                if key not in P:
                    dig = [int(x.split()[1]) for x in tok if x.split()[1].isdigit()]
                    P[key] = dict(pick=pick_for(dig), last_date=last, made=now.strftime('%Y-%m-%d %H:%M'), after=f'{dig[-1]:02d}', freq1=freqk(dig, 1)[0])
    for day, D in changed.items(): json.dump(D, open(f'{DD}/{day}.json', 'w'), indent=0)
    json.dump(P, open(PK, 'w'), indent=0); tracker()
    print(f'SPL run {now:%Y-%m-%d %H:%M}: scored days {sorted(changed)}; open picks {len(P)}; problems {len(bad)}')
    for b in bad[:20]: print('  ', b)
def summary(day):
    D = dayfile(day); n = len(D); p = sum(v['ok'] for v in D.values())
    dpn = sum(k.startswith('dp_') for k in D); dpp = sum(v['ok'] for k, v in D.items() if k.startswith('dp_'))
    return D, n, p, dpn, dpp
def tracker():
    L = ['# SPL tracker (one number per chart; chance 1% = about 1 pass per 100 charts)', '',
         '| Day | Charts with a result | SPL passes | most-frequent-1 passes | STRONG 40 passes | EDRPASS 20 (40 numbers) | most-frequent-40 on EDRPASS charts | dpboss passes | lottoluck passes | chance expects |',
         '|---|---|---|---|---|---|---|---|---|---|']
    tot = [0] * 6
    ST = [x['chart'] for x in json.load(open('spl/strong.json'))] if os.path.exists('spl/strong.json') else []
    for f in sorted(os.listdir(DD)):
        day = f[:-5]; D, n, p, dpn, dpp = summary(day); e1 = sum(1 for c in EDR(day) if D.get('dp_' + c, {}).get('ok40')); e2 = sum(1 for c in EDR(day) if 'top40' in D.get('dp_' + c, {})); f1, f40 = freq_day(D, day)
        L.append(f'| {day} | {n} | **{p}** | {f1} | {sum(1 for k in ST if D.get(k, {}).get("ok"))} of {sum(1 for k in ST if k in D)} | {e1} of {e2} | {f40} of {e2} | {dpp} of {dpn} | {p - dpp} of {n - dpn} | {n / 100:.1f} |')
        for i, x in enumerate((n, p, f1, e1, f40, e2)): tot[i] += x
    if tot[0]: L.append(f'| **all days** | {tot[0]} | **{tot[1]}** | {tot[2]} | - | {tot[3]} of {tot[5]} | {tot[4]} of {tot[5]} | - | - | {tot[0] / 100:.1f} |')
    open('spl/tracker.md', 'w').write('\n'.join(L) + '\n')
def notposted(o):
    """user 2026-12-15: no bare 'waiting' - say why: the site has not posted this chart's result yet, and since when."""
    import datetime as _d
    try: last = (_d.date.fromisoformat(o['made'][:10]) - _d.timedelta(days=1)).strftime('%a %d %b')
    except Exception: last = ''
    return f'not posted on site yet' + (f' (last result {o["after"]}, {last})' if o and last else '')
def html_section(day):
    """SPL block for the DAY-24 final email: DAY's scored charts (passes first) + the open picks."""
    D, n, p, dpn, dpp = summary(day); P = json.load(open(PK)) if os.path.exists(PK) else {}
    td = ''   # cell borders/padding come from the table (Gmail clips emails over ~102 KB; per-cell styles made this section 138 KB)
    rows = ''.join(f'<tr style="background:{"#e3f6e3" if v["ok"] else "#fff"}"><td {td}>{v["name"]}</td><td {td}><b>{v["pick"]:02d}</b></td><td {td}>{v["result"]}</td><td {td}><b>{"PASS" if v["ok"] else "miss"}</b></td></tr>'
                   for k, v in sorted(D.items(), key=lambda x: (not x[1]['ok'], x[1]['name'])))
    nxt = ''.join(f'<tr><td {td}>{nice_name(k)}</td><td {td}>{v["after"]}</td><td {td}><b>{v["pick"]:02d}</b></td></tr>' for k, v in sorted(P.items(), key=lambda x: nice_name(x[0])))
    head = (f'<h2 style="margin-top:28px">SPL – Single Prediction Logic – {day}</h2><table style="margin:8px 0"><tr><td style="padding:10px 16px;background:#fff3d6;border-radius:6px">'
            f'<b style="font-size:22px">{p} of {n}</b><br>charts passed (ONE number each)</td><td style="width:10px"></td><td style="padding:10px 16px;background:#f4f4f4;border-radius:6px">'
            f'dpboss {dpp} of {dpn} · lottoluck {p - dpp} of {n - dpn}<br>chance expects about {n / 100:.1f} · SPL tested 1.28% (dpboss)</td></tr></table>'
            + (lambda f, E: f'<p style="margin:4px 0 10px;padding:6px 10px;background:#eef3fb;border-left:4px solid #6b8fc9"><b>vs most-frequent</b> (the plain yardstick): '
               f'SPL <b>{p}</b> v most-frequent-1 <b>{f[0]}</b> of {n} charts · EDRPASS <b>{sum(1 for c in E if D.get("dp_" + c, {}).get("ok40"))}</b> v most-frequent-40 <b>{f[1]}</b> '
               f'of {sum(1 for c in E if "top40" in D.get("dp_" + c, {}))} charts</p>')(freq_day(D, day), EDR(day)))
    tbl = f'<table border="1" cellpadding="3" style="border-color:#bbb;border-collapse:collapse;font-size:12px"><tr style="background:#dfe8f5"><td {td}><b>Chart</b></td><td {td}><b>SPL</b></td><td {td}><b>Result</b></td><td {td}><b></b></td></tr>{rows}</table>' if D else '<p><i>No SPL results scored yet for this day.</i></p>'
    ST = json.load(open('spl/strong.json')) if os.path.exists('spl/strong.json') else []
    srows = ''
    for i, x in enumerate(ST, 1):
        k = x['chart']; v = D.get(k); o = P.get(k)
        res = (f'<b>{v["result"]}</b>', '<b>PASS</b>' if v['ok'] else 'miss', f'{v["pick"]:02d}') if v else (notposted(o), '', '')
        srows += (f'<tr style="background:{"#c9efc9" if v and v["ok"] else "#fff"}"><td {td}>{"⭐⭐⭐ " if i <= 5 else ""}{i}</td><td {td}><b>{nice_name(k).replace(" (dpboss)", "")}</b></td><td {td}>{x["rate"]}% ({x["both"]})</td>'
                  f'<td {td}><b style="font-size:15px">{res[2] or "-"}</b></td><td {td}>{res[0]}</td><td {td}>{res[1]}</td><td {td}><b style="font-size:15px">{f"{o[chr(112)+chr(105)+chr(99)+chr(107)]:02d}" if o else "-"}</b></td></tr>')
    sp = sum(1 for x in ST if D.get(x['chart'], {}).get('ok')); sn = sum(1 for x in ST if x['chart'] in D)
    SURE = ['✅ Clearly the best: steady in both halves, about 5x chance'] + ['🟡 better than chance, fewer hits so less sure'] * 4   # user 2026-12-04: these 5 are *** for SPL
    t5 = ''
    for i, x in enumerate(ST[:5], 1):
        k = x['chart']; v = D.get(k); o = P.get(k)
        t5 += (f'<tr style="background:{"#c9efc9" if v and v["ok"] else "#fffbea"}"><td {td}>⭐⭐⭐ {i}</td><td {td}><b>{nice_name(k).replace(" (dpboss)", "")}</b></td>'
               f'<td {td}>{f"{v[chr(112)+chr(105)+chr(99)+chr(107)]:02d} → {v[chr(114)+chr(101)+chr(115)+chr(117)+chr(108)+chr(116)]} <b>{chr(80)+chr(65)+chr(83)+chr(83) if v[chr(111)+chr(107)] else chr(109)+chr(105)+chr(115)+chr(115)}</b>" if v else notposted(o)}</td>'
               f'<td {td}>{o["after"] if o else "-"}</td><td {td}><b style="font-size:18px">{f"{o[chr(112)+chr(105)+chr(99)+chr(107)]:02d}" if o else "-"}</b></td><td {td}>{x["rate"]}% ({x["hits"]} hits in {x["rounds"]})</td><td {td}>{SURE[i - 1] if x["rate"] > 4 or i > 1 else SURE[1]}</td></tr>')
    ER = EDR(day); er = ''
    for i, c in enumerate(ER, 1):
        k = 'dp_' + c; v = D.get(k); o = P.get(k); RP = json.load(open('spl/replay.json')).get(c) if os.path.exists('spl/replay.json') else None      # fair replay (held-out last 60)
        rate = f'{100 * RP[0] / RP[3]:.0f}% ({RP[0]} of {RP[3]})' if RP else '-'
        aft = v.get('after', '-') if v else (o['after'] if o else '-')        # the result this day's 40 were made after
        if v and 'top40' in v:
            nums = ' '.join(f'<b style="background:#7ed37e">{x:02d}</b>' if x == int(v['result']) else f'{x:02d}' for x in v['top40']); res = f'<b>{v["result"]}</b>'; st = '<b>PASS</b>' if v['ok40'] else '<b style="color:#b00">MISS</b><br><span style="font-size:10px;color:#b00">not in the 40</span>'
        else: nums, res, st = '-', notposted(o), ''
        nxt = ' '.join(f'{x:02d}' for x in o['top40']) if o and 'top40' in o and v else '<span style="font-size:10px;color:#555">no result yet – the 40 on the left stay for its next result</span>'
        if not v and o and 'top40' in o: nums = ' '.join(f'{x:02d}' for x in o['top40'])                     # day still waiting: its 40 are the open list
        er += (f'<tr style="background:{"#c9efc9" if v and v.get("ok40") else ("#fde4e4" if v and "top40" in v else "#fff")}"><td {td}>{i}</td><td {td}><b>{nice_name(k).replace(" (dpboss)", "")}</b></td><td {td}>{rate}</td><td {td}><b>{aft}</b></td>'
               f'<td {td}><span style="font-family:monospace;font-size:11px">{nums}</span></td><td {td}>{res}</td><td {td}>{st}</td>'
               f'<td {td}><b>{o["after"] if o and v else "-"}</b></td><td {td}><span style="font-family:monospace;font-size:11px">{nxt}</span></td></tr>')
    ep = sum(1 for c in ER if D.get('dp_' + c, {}).get('ok40')); en = sum(1 for c in ER if 'top40' in D.get('dp_' + c, {}))
    edr = (f'<h2 style="margin-top:28px">EDRPASS 20 – charts that pass most often with 40 numbers: {ep} of {en} passed</h2>'
           f'<p style="font-size:14px;background:#fff3cd;border:2px solid #e0a800;padding:8px"><b>HOW TO READ:</b> the LEFT 40 numbers were for <b>{datetime.date.fromisoformat(day).strftime("%a %d %b %Y")}</b> (already checked: PASS / MISS). '
           f'The RIGHT column <b>"Next 40 numbers" is the NEW list for {_nx(day)}</b> – use these. A chart marked "not posted on site yet" keeps its left 40 until the site posts its result.</p>'
           f'<p style="font-size:12px;color:#555">HONEST LEVEL (fair re-check 08 Dec 2026: model trained without the last 60 results of every chart, then those 60 replayed like live): '
           f'EDRPASS 20 about 46% per chart per day, all charts 42.6%, random 40 numbers 40%. So about 9 passes from 20 charts on an average day (random: 8). '
           f'Charts whose site history has copied blocks are left out. No chart passes every day. The rate column = that chart\'s own replay (60 results, so +/- about 6%).</p>'
           f'<table border="1" cellpadding="3" style="border-color:#bbb;border-collapse:collapse;font-size:12px"><tr style="background:#cfe2ff"><td {td}><b>#</b></td><td {td}><b>Chart</b></td><td {td}><b>Fair replay pass rate (40)</b></td><td {td}><b>After</b></td>'
           f'<td {td}><b>40 numbers for {day} (result green)</b></td><td {td}><b>Result of {day}</b></td><td {td}><b>PASS = result inside the 40</b></td><td {td}><b>Next after<br><span style="font-weight:normal;font-size:10px">(= latest result, the 40 for {_nx(day)} start after it)</span></b></td><td {td}><b>Next 40 numbers – for {_nx(day)}</b><br><span style="font-weight:normal;font-size:10px">(or the chart\'s next open day)</span></td></tr>{er}</table>')
    etext = f'\n\nEDRPASS 20: {ep} of {en} passed\n' + '\n'.join(f'{i}. {nice_name("dp_" + c)}: next 40 for {_nx(day)}: ' + (f'after {P["dp_" + c]["after"]}: ' + ' '.join(f'{x:02d}' for x in P["dp_" + c]["top40"]) if "top40" in P.get("dp_" + c, {}) else '-') for i, c in enumerate(ER, 1))
    top5 = (f'<h3 style="margin-top:18px">⭐⭐⭐ SPL TOP 5 – the *** charts for SPL</h3><table border="1" cellpadding="3" style="border-color:#bbb;border-collapse:collapse;font-size:14px;border:2px solid #e0a800">'
            f'<tr style="background:#ffd966"><td {td}><b>***</b></td><td {td}><b>Chart</b></td><td {td}><b>SPL {day} → result</b></td><td {td}><b>Last result</b></td><td {td}><b>Next SPL – for {_nx(day)}</b></td><td {td}><b>Tested rate</b></td><td {td}><b>How sure</b></td></tr>{t5}</table>'
            f'<p style="font-size:12px;color:#555">Honest level (fair re-check 08 Dec 2026): these 5 charts about 1.7% per pick, all charts 1.28%, chance 1%. One number misses on almost every day; a hit is rare on any chart.</p>')
    stbl = (f'<h3>🎯 SPL STRONG 40 – the charts where SPL tested best: {sp} of {sn} passed</h3><p style="font-size:12px;color:#555">Chosen fairly: SPL beat chance on each chart in BOTH halves of results it never trained on (ranked by the weaker half). '
            f'Honest level (fair re-check 08 Dec 2026): as a group about 1.4% per pick (chance 1%). Tara Mumbai Night removed (its old pattern died: 0 of 60). One number can still miss on most days.</p>'
            f'<table border="1" cellpadding="3" style="border-color:#bbb;border-collapse:collapse;font-size:13px"><tr style="background:#ffe9b3"><td {td}><b>#</b></td><td {td}><b>Chart</b></td><td {td}><b>Tested SPL rate (hits/results, two halves)</b></td>'
            f'<td {td}><b>SPL for {day}</b></td><td {td}><b>Result</b></td><td {td}><b></b></td><td {td}><b>Next SPL – for {_nx(day)}</b></td></tr>{srows}</table>')
    nt = f'<h3>SPL – next pick for every chart ({len(P)})</h3><table border="1" cellpadding="3" style="border-color:#bbb;border-collapse:collapse;font-size:12px"><tr style="background:#dfe8f5"><td {td}><b>Chart</b></td><td {td}><b>After</b></td><td {td}><b>SPL</b></td></tr>{nxt}</table>'
    text = f'\n\nSPL {day}: {p} of {n} charts passed (dpboss {dpp}/{dpn}, lottoluck {p - dpp}/{n - dpn}; chance about {n / 100:.1f})\n' + '\n'.join(
        f'{v["name"]}: SPL {v["pick"]:02d} result {v["result"]} {"PASS" if v["ok"] else "miss"}' for v in D.values())
    text = text.replace('\n', f'\nSPL STRONG 40: {sp} of {sn} passed\n' + '\n'.join(f'{i}. {nice_name(x["chart"])} ({x["rate"]}%): next SPL {P[x["chart"]]["pick"]:02d}' for i, x in enumerate(ST, 1) if x['chart'] in P) + '\n', 1) if False else text
    text += f'\n\nSPL STRONG 40: {sp} of {sn} passed\n' + '\n'.join(f'{i}. {nice_name(x["chart"])} ({x["rate"]}% tested): next SPL ' + (f'{P[x["chart"]]["pick"]:02d}' if x['chart'] in P else '-') for i, x in enumerate(ST, 1))
    text += '\n\n*** SPL TOP 5:\n' + '\n'.join(f'*** {i}. {nice_name(x["chart"])}: next SPL ' + (f'{P[x["chart"]]["pick"]:02d}' if x['chart'] in P else '-') + f' (tested {x["rate"]}%)' for i, x in enumerate(ST[:5], 1))
    text = etext + text
    return edr + head + top5 + stbl + '<h3>All charts</h3>' + tbl + nt, text
if __name__ == '__main__':
    if sys.argv[1] == 'run': run()
    elif sys.argv[1] == 'show':
        D, n, p, dpn, dpp = summary(sys.argv[2]); print(f'SPL {sys.argv[2]}: {p} of {n} passed (dpboss {dpp}/{dpn})')
        for k, v in sorted(D.items(), key=lambda x: not x[1]['ok']): print(f"  {v['name']:40} SPL {v['pick']:02d}  result {v['result']}  {'PASS' if v['ok'] else 'miss'}")
