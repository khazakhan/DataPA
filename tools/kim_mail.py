"""🪔 KUBER-INDRA-MAYA (user 2026-12-26): 9 khatri555.com charts (Kuber / Indra / Maya - Morning, Day, Night).
  1. 40 numbers  = SUPREME-40 from the page run (won the fair test: 51.4% v Team A 47.2%, chance 40%, both halves)
  2. OC 4x4      = KK-OC4x4RGUN 24-set model (19.1% v chance 16%; the Mangal-trained model was 15.3% here, not used)
  3. PANNA 12+12 = 3 most common pannas per OC digit (KK-PANNA table, 7.5% / 7.1% a side v 5.45%)
Test: spl/kim_test.md (1,035 held-out results; Kuber only 45 per chart - young charts).
Data: the site's own result API (patakha.lappu.vip, the same feed khatri555.com/charts shows); one read per chart per run.
State: spl/kim.json; daily PASS/FAIL list scored on the first result after the list's chart position.
Usage: python3 tools/kim_mail.py DAY [--dry]   (DAY = the day the new lists are for)"""
import os, sys, re, json, tempfile, subprocess, datetime, urllib.request, importlib.util as u
import numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
import panna, oc44
sp = u.spec_from_file_location('sm', 'tools/shubho_mail.py'); sm = u.module_from_spec(sp); _a = sys.argv; sys.argv = ['x']; sp.loader.exec_module(sm); sys.argv = _a
API = 'https://patakha.lappu.vip/api/web/'; UA = {'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'}
STATE = 'spl/kim.json'; F = 'font-family:Arial,sans-serif'
CH = [('KUBER MORNING', 'kuber_morning'), ('KUBER DAY', 'kuber_day'), ('KUBER NIGHT', 'kuber_night'),
      ('INDRA MORNING', 'indra_morning'), ('INDRA DAY', 'indra_day'), ('INDRA NIGHT', 'indra_night'),
      ('MAYA MORNING', 'maya_morning'), ('MAYA DAY', 'maya_day'), ('MAYA NIGHT', 'maya_night')]
# fair test (spl/kim_test.md): SUPREME-40 pass % / OC 4x4 pass % on the held-out results (Kuber: 45, others 150)
TESTED = {'kuber_morning': (56.8, 26.7, 45), 'kuber_day': (48.9, 20.0, 45), 'kuber_night': (37.8, 11.1, 45),
          'indra_morning': (60.7, 21.3, 150), 'indra_day': (50.7, 20.7, 150), 'indra_night': (56.0, 16.0, 150),
          'maya_morning': (44.7, 18.0, 150), 'maya_day': (44.7, 16.7, 150), 'maya_night': (54.7, 22.0, 150)}


def post(ep, body):
    return json.load(urllib.request.urlopen(urllib.request.Request(API + ep, data=json.dumps(body).encode(), headers=UA), timeout=60))


def fetch(name, slug, games):
    """-> tokens (one cell per calendar day from the first week's Monday; '**' = closed / not posted / half result),
    panel rows [date, open panna, jodi, close panna] of posted days, first Monday."""
    gid = next(g['_id'] for g in games if g['providerName'] == name)
    d = post('panachart', {'id': gid, 'name': name.lower().replace(' ', '')})
    if not d.get('status'): raise RuntimeError(d.get('message', 'no data'))
    weeks = sorted(d['data'], key=lambda w: w['startDate']); start = datetime.date.fromisoformat(weeks[0]['startDate'])
    by = {}
    for w in weeks:
        for r in w['data']: by.setdefault(datetime.datetime.strptime(r['resultDate'], '%m/%d/%Y').date(), {})[r['session']] = r
    last = max(by); tok, pan = [], []
    for k in range((last - start).days + 1):
        x = by.get(start + datetime.timedelta(days=k), {})
        o, c = x.get('Open'), x.get('Close')
        j = f"{o['winningDigitFamily']}{c['winningDigitFamily']}" if o and c else ''
        if re.fullmatch(r'\d\d', j) and re.fullmatch(r'\d{3}', o['winningDigit']) and re.fullmatch(r'\d{3}', c['winningDigit']):
            tok.append(j); pan.append([(start + datetime.timedelta(days=k)).isoformat(), o['winningDigit'], j, c['winningDigit']])
        else: tok.append('**')
    while tok and tok[-1] == '**': tok.pop()
    if sum(t != '**' for t in tok) < 80: raise RuntimeError('too short')
    open(f'spl/kim/{slug}.txt', 'w').write('\n'.join(tok) + '\n')
    return tok, pan, start


def sup40(tokens):
    """SUPREME-40 from the page run (DataProcessing dump key supreme40); rrr_records left exactly as found."""
    st = lambda: set(subprocess.run(['git', 'status', '--porcelain', 'rrr_records'], capture_output=True, text=True).stdout.splitlines())
    before = st(); fd, f = tempfile.mkstemp(suffix='.txt'); os.close(fd); jf = f + '.json'
    open(f, 'w').write('\n'.join('    '.join(tokens[i:i + 7]) for i in range(0, len(tokens), 7)) + '\nEND\n'); open(jf, 'w').write('{}')
    try:
        subprocess.run([sys.executable, 'DataProcessing.py'], stdin=open(f), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                       env=dict(os.environ, CHAT_PAGE_OFF='1', COLUMNS='230', RRR3_DUMP2=jf), timeout=1800)
        L = [int(x) for x in json.load(open(jf))['supreme40'][:40]]
        if len(L) != 40: raise RuntimeError('page gave no SUPREME-40')
        return L
    finally:
        for x in (f, jf):
            if os.path.exists(x): os.remove(x)
        for l in st() - before: subprocess.run(['git', 'checkout', '--', l[3:]], stderr=subprocess.DEVNULL)


def pannas(g): return {'open': [p for x in g['open'] for p in panna.top(x)], 'close': [p for x in g['close'] for p in panna.top(x)]}


def build(DAY, dry=False):
    day = datetime.date.fromisoformat(DAY); prev = day - datetime.timedelta(days=1)
    dn, nx = prev.strftime('%a %d %b %Y'), day.strftime('%a %d %b %Y')
    st = json.load(open(STATE)) if os.path.exists(STATE) else {}
    mdl = oc44.load_model(); games = json.load(urllib.request.urlopen(urllib.request.Request(API + 'allgames', headers=UA), timeout=60))['data']
    rows, cards, warn, live_new = [], [], [], []
    for name, slug in CH:
        try: tok, pan, start = fetch(name, slug, games)
        except Exception as e: warn.append(f'{name.title()}: could not read the site - {e}'); continue
        last = len(tok) - 1; ld = start + datetime.timedelta(days=last); P = {p[0]: p for p in pan}
        old = st.get(slug); row = None
        newi = [i for i in range(old['idx'] + 1, len(tok)) if tok[i] != '**'] if old else []
        if old and newi:                                      # score the lists made last time on the first result after them (by position = date)
            i = newi[0]; r = int(tok[i]); pr = P.get((start + datetime.timedelta(days=i)).isoformat()); oc, pn = old['oc'], old['pan']
            row = {'name': name.title(), 'r': f'{r:02d}', 'panel': f'{pr[1]}-{pr[2]}-{pr[3]}' if pr else '',
                   'late': (start + datetime.timedelta(days=i)) != prev, 'l40': r in old['list'], 'od': r // 10 in oc['open'], 'cd': r % 10 in oc['close'],
                   'op': pr[1] in pn['open'] if pr else None, 'cp': pr[3] in pn['close'] if pr else None}
            row['oc'] = row['od'] and row['cd']
            live_new.append([prev.isoformat(), slug, r, int(row['l40']), row['oc'], row['od'], row['cd'], row['op'], row['cp']])
        if not old or last != old['idx']:
            try: L = sup40(tok)
            except Exception as e: warn.append(f'{name.title()}: page run failed - {e}'); continue
            nidx = last + 1                                         # OC week cell = the chart's next day (all 9 run every day)
            g = sm.oc_grid(tok, nidx, mdl)
            st[slug] = {'n': sum(t != '**' for t in tok), 'idx': last, 'after': tok[last], 'adate': ld.isoformat(), 'list': L, 'oc': g, 'pan': pannas(g), 'made': DAY}
        if not row: warn.append(f'{name.title()}: no new result on {dn} (closed / not posted yet) - list unchanged') if old and not newi else None
        rows.append(row or {'name': name.title(), 'none': True, 'latest': tok[last], 'ld': ld.strftime('%a %d %b'), 'new': not old})
        cards.append((name.title(), slug, st[slug]))
    if not dry: st.setdefault('log', []).extend(live_new); json.dump(st, open(STATE, 'w'), indent=0)
    Lg = st.get('log', []) + (live_new if dry else [])
    tal = lambda k: (sum(1 for x in Lg if x[k]), sum(1 for x in Lg if x[k] is not None))
    pct = lambda a, n: f'{a} of {n} ({100*a/n:.1f}%)' if n else 'starts with the next results'
    sc = [r for r in rows if not r.get('none')]
    n40, noc = sum(r['l40'] for r in sc), sum(r['oc'] for r in sc); nop, ncp = sum(bool(r['op']) for r in sc), sum(bool(r['cp']) for r in sc)
    mk = lambda b: '–' if b is None else ('✅' if b else '❌')
    th = ''.join(f'<th style="background:#3b1f63;color:#fff;padding:5px 6px;font-size:11px">{x}</th>' for x in
                 ('Chart', 'Result', 'Panna (open-jodi-close)', '40', 'OPEN digit', 'CLOSE digit', 'OC 4x4 jodi', 'OPEN panna', 'CLOSE panna'))
    tr = ''
    for i, r in enumerate(rows):
        bg = '#ffffff' if i % 2 else '#f6f3fb'
        if r.get('none'):
            tr += (f'<tr style="background:{bg}"><td style="padding:4px 6px"><b>{r["name"]}</b></td><td colspan="8" style="padding:4px 6px;color:#666">'
                   + (f'🆕 first list – latest result {r["latest"]} ({r["ld"]})' if r['new'] else f'⏳ no new result on {dn} (closed / not posted)') + '</td></tr>'); continue
        c = lambda b: f'<td style="text-align:center;padding:4px 6px">{mk(b)}</td>'
        tr += (f'<tr style="background:{bg}"><td style="padding:4px 6px"><b>{r["name"]}</b></td><td style="text-align:center;font:bold 14px Consolas,monospace">{r["r"]}{" *" if r["late"] else ""}</td>'
               f'<td style="text-align:center;font:12px Consolas,monospace">{r["panel"] or "–"}</td>' + c(r['l40']) + c(r['od']) + c(r['cd']) + c(r['oc']) + c(r['op']) + c(r['cp']) + '</tr>')
    if sc:
        tr += (f'<tr style="background:#fff4d6;font-weight:bold"><td style="padding:5px 6px">PASSED</td><td></td><td></td><td style="text-align:center">{n40}/{len(sc)}</td>'
               f'<td style="text-align:center">{sum(r["od"] for r in sc)}</td><td style="text-align:center">{sum(r["cd"] for r in sc)}</td><td style="text-align:center">{noc}/{len(sc)}</td>'
               f'<td style="text-align:center">{nop}</td><td style="text-align:center">{ncp}</td></tr>')
    table = (f'<div style="margin:12px 0 4px;font:bold 13px Arial;color:#3b1f63">📋 RESULT LIST – {dn} – PASS ✅ / FAIL ❌</div>'
             f'<table cellpadding="0" cellspacing="0" style="{F};font-size:12px;border-collapse:collapse;width:100%;border:1px solid #d8cde8"><tr>{th}</tr>{tr}</table>'
             f'<div style="font-size:11px;color:#777;margin-top:3px">* = an older day the site posted late</div>')
    t40, toc, top_, tcp = tal(3), tal(4), tal(7), tal(8)
    live = (f'<div style="margin:8px 0;padding:8px 10px;border-left:4px solid #ffd166;border-radius:6px;font-size:12px;color:#222">'
            f'<b>LIVE TALLY</b> (from 27 Dec 2026): 40 numbers {pct(*t40)} · OC 4x4 {pct(*toc)} · OPEN panna {pct(*top_)} · CLOSE panna {pct(*tcp)}'
            f'<br><span style="color:#666">Fair test on 1,035 held-out results: 40 (SUPREME-40) → 51.4% (chance 40%) · OC 4x4 → 19.1% (chance 16%) · '
            f'OPEN panna 7.5% / CLOSE panna 7.1% (chance 5.45%). Kuber charts are young (only 45 results tested each) - read their numbers loosely. Never sure hits.</span></div>')
    def card(name, slug, s):
        g = '<br>'.join(' '.join(f'{x:02d}' for x in sorted(s['list'])[i:i + 8]) for i in range(0, 40, 8))
        oc, pn = s['oc'], s['pan']; jod = ' '.join(sorted(f'{a}{b}' for a in oc['open'] for b in oc['close']))
        h40, hoc, n = TESTED[slug]; pr = lambda L: ' '.join(panna.chip(p) for p in sorted(L))
        return (f'<div style="display:inline-block;vertical-align:top;width:370px;margin:8px 8px 2px 0">'
                f'<table cellpadding="0" cellspacing="0" style="{F};width:100%;border:1px solid #d8cde8;border-radius:8px;border-collapse:separate">'
                f'<tr><td style="background:#f1ebfa;padding:7px 12px;border-radius:8px 8px 0 0"><b style="color:#3b1f63;font-size:15px">{name}</b> '
                f'<span style="color:#777;font-size:11px">· after {s["after"]} ({datetime.date.fromisoformat(s["adate"]).strftime("%d %b")}) · 40 tested {h40:.0f}% of {n}</span></td></tr>'
                f'<tr><td style="padding:6px 12px 2px"><div style="font-size:11px;color:#777">40 NUMBERS (SUPREME-40) – next result after {s["after"]}</div>'
                f'<div style="font:bold 14px/1.7 Consolas,Menlo,monospace;letter-spacing:2px;background:#f9f7fc;padding:5px 9px;border-radius:6px">{g}</div></td></tr>'
                f'<tr><td style="padding:6px 12px 2px;font-size:12px"><div style="font-size:11px;color:#777">🎯 OC 4x4 · 24-set model · tested {hoc:.0f}%</div>'
                f'OPEN <b style="font:bold 15px Consolas,monospace;color:#b45309">{" ".join(map(str, sorted(oc["open"])))}</b> × CLOSE <b style="font:bold 15px Consolas,monospace;color:#1d4ed8">{" ".join(map(str, sorted(oc["close"])))}</b>'
                f'<div style="font:12px/1.6 Consolas,monospace;color:#333">{jod}</div></td></tr>'
                f'<tr><td style="padding:6px 12px 10px;font-size:12px"><div style="font-size:11px;color:#777">🎴 PANNA 12 + 12</div>'
                f'<div>OPEN: <span style="font:12px Consolas,monospace">{pr(pn["open"])}</span></div><div>CLOSE: <span style="font:12px Consolas,monospace">{pr(pn["close"])}</span></div></td></tr></table></div>')
    head = (f'<div style="background:#2a1250;background-image:linear-gradient(135deg,#2a1250 0%,#8a5a00 100%);border-radius:14px;padding:16px">'
            f'<div style="font:bold 10px Arial;color:#ffd166;letter-spacing:2px">9 KHATRI555 CHARTS · 40 NUMBERS · OC 4x4 · PANNA 12+12</div>'
            f'<div style="font:bold 25px Georgia,serif;color:#fff;margin-top:4px">🪔 KUBER-INDRA-MAYA</div>'
            f'<div style="font:14px Arial;color:#e8ddf5;margin-top:2px">results of {dn} · new lists for {nx}</div></div>')
    wtxt = ''.join(f'<div style="font-size:12px;color:#9b1c1c">⚠️ {w}</div>' for w in warn)
    html = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"></head><body style="margin:0;background:#fff">'
            f'<div style="max-width:790px;margin:auto;padding:8px;{F}">{head}{table}{live}{wtxt}'
            f'<div style="margin:10px 0 0;font:bold 13px Arial;color:#3b1f63">NEW LISTS – for {nx} (or the chart\'s next open day) &nbsp; {panna.legend()}</div>'
            + ''.join(card(*c) for c in cards) + '</div></body></html>')
    txt = f'KUBER-INDRA-MAYA – results of {dn}, lists for {nx}\n' + '\n'.join(
        f'{n:14s} 40: {" ".join(f"{x:02d}" for x in sorted(s["list"]))} | OC {"".join(map(str, sorted(s["oc"]["open"])))}x{"".join(map(str, sorted(s["oc"]["close"])))} | '
        f'OP {" ".join(sorted(s["pan"]["open"]))} | CP {" ".join(sorted(s["pan"]["close"]))}' for n, sl, s in cards)
    subj = f'🪔 KUBER-INDRA-MAYA – 9 charts – 40 + OC 4x4 + PANNA – for {nx}' + (f' | {dn[:10]}: 40 {n40}/{len(sc)} · OC {noc} · panna {nop}+{ncp}' if sc else '')
    return subj, html, txt, warn


if __name__ == '__main__':
    DAY = sys.argv[1]; dry = '--dry' in sys.argv
    subj, html, txt, warn = build(DAY, dry)
    print(subj, len(html.encode()), 'bytes'); print(txt); [print('⚠️', w) for w in warn]
    if dry: open(os.path.expanduser('~/.cache/kim_preview.html'), 'w').write(html); sys.exit()
    import oma_mail; oma_mail.send(subj, html, txt)
    print('KUBER-INDRA-MAYA email sent')
