"""🌅 SHUBHODAYAM-MANGALAM (user 2026-12-22): 15 mangalgames.com charts, three lists each + yesterday's PASS / FAIL table.
  1. 40 numbers  = Team A (tools/teamA_model.pkl)
  2. OC 4x4      = Mangal-trained model (tools/oc44mg.py, tools/oc44mg_model.pkl, from 2026-12-23; falls back to the 24-set KK-OC4x4RGUN model): OPEN 4 x CLOSE 4 = 16 jodis
  3. PANNA 12+12 = 3 most common Mangal pannas for each OC digit (spl/mg_panna_freq.json, frozen 2026-12-22)
Fair tests (newest 150 results of every chart held out = 2,250 rounds, history cut before each; no model saw these charts):
  40: Team A 49.73% (z +9.4) v DEEP 46.27%, MANGALPUSHPA model 44.93%, frequency 42.05%, chance 40%
  OC 4x4: Mangal model 25.20% (z +11.9; leave-one-chart-out 24.13%) v 24-set model 19.38% v frequency grid 17.1%, chance 16%  (open 4 50.0%, close 4 50.4%)
  PANNA with the Mangal OC digits: OPEN 12.0% / CLOSE 10.2% (24-set digits 10.2 / 9.3), chance 5.45%
  PANNA: open 9.83%, close 9.12% v chance 5.45% (24-chart table 9.03 / 8.50, each chart's own 9.30 / 9.07)
  Report: spl/shubho_test.md.  Lucky Ank Starline = single-digit chart, no jodi -> left out.
Each run reads the 15 jodi + 15 panel charts once, checks the newest result is in the result day's column (and the panel jodi
equals the jodi chart), scores last time's lists on the first result after them, makes the next lists.  State + live log: spl/shubho.json
Usage: python3 tools/shubho_mail.py DAY [--dry]     (DAY = the day the new lists are for)"""
import os, sys, re, json, tempfile, subprocess, datetime, importlib.util as u
import numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from sptd_fetch import get, text, toks
import mg_panel, panna, oc44, oc44mg, oc44_study as o
CH = [('mangal-morning', 'Mangal Morning', 77), ('mangal-day', 'Mangal Day', 77), ('mangal-night', 'Mangal Night', 74),
      ('milan-morning', 'Milan Morning', 71), ('madhyana', 'Madhyana', 83), ('subhodaya', 'Subhodaya', 77),
      ('pushpa', 'Pushpa', 75), ('pushpa-day', 'Pushpa Day', 68), ('pushpa-night', 'Pushpa Night', 67),
      ('mangal-bazar', 'Mangal Bazar', 71), ('bahubali', 'Bahubali', 67), ('triveni-morning', 'Triveni Morning', 75),
      ('triveni-day', 'Triveni Day', 84), ('mahalaxmi', 'Mahalaxmi', 77), ('sitara-bazar', 'Sitara Bazar', 76)]   # (slug, name, Team A test hits of 150)
STATE = 'spl/shubho.json'
PF = json.load(open('spl/mg_panna_freq.json'))
sp = u.spec_from_file_location('d24', 'tools/day24.py'); d = u.module_from_spec(sp); _a = sys.argv; sys.argv = ['x']; sp.loader.exec_module(d); sys.argv = _a
F = 'font-family:Arial,sans-serif'


def fetch(slug, idx):
    m = re.search(rf'href="/charts/main/{slug}-jodi-chart/([^"]+)"', idx)
    if not m: raise RuntimeError('chart link not on the home page')
    body = text(get(f'https://mangalgames.com/charts/main/{slug}-jodi-chart/{m.group(1)}')).split('Go to Bottom', 1)[-1]
    cells = [x for x in body.split('Go to Top', 1)[0].split() if re.fullmatch(r'\d\d|\d|\*\*|\d\*|\*\d|\*', x)]
    v = [x if re.fullmatch(r'\d\d', x) else '**' for x in cells]  # full week rows Mon..Sun; future cells ** ; a half result ('4' = open only) = not out yet
    if len(v) < 300: raise RuntimeError(f'too short ({len(v)})')
    full = v[:]
    while v and v[-1] == '**': v.pop()
    open(f'spl/charts/mg_{slug}.txt', 'w').write('\n'.join(v) + '\n')
    return full, v


def teamA(tokens):
    """the same page run as the nightly extra charts (day24.page_inputs), on a token list; rrr_records left exactly as found."""
    st = lambda: set(subprocess.run(['git', 'status', '--porcelain', 'rrr_records'], capture_output=True, text=True).stdout.splitlines())
    before = st()
    fd, f = tempfile.mkstemp(suffix='.txt'); os.close(fd); jf = f + '.json'
    open(f, 'w').write('\n'.join('    '.join(tokens[i:i + 7]) for i in range(0, len(tokens), 7)) + '\nEND\n'); open(jf, 'w').write('{}')
    try:
        subprocess.run([sys.executable, 'DataProcessing.py'], stdin=open(f), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                       env=dict(os.environ, CHAT_PAGE_OFF='1', COLUMNS='230', RRR3_DUMP2=jf), timeout=1800)
        D = json.load(open(jf)); oc = D['oc_final2']
        raw = [int(t) if re.fullmatch(r'\d\d', t) else None for t in tokens]
        return d.topA(raw, D['vote40'], oc['open'], oc['close'], D['rep_rate'], n=40)
    finally:
        for x in (f, jf):
            if os.path.exists(x): os.remove(x)
        for l in st() - before:                                  # anything the run touched in rrr_records -> put back
            subprocess.run(['git', 'checkout', '--', l[3:]], stderr=subprocess.DEVNULL)


# ⭐ / ⚠️ chart mark for the OC 4x4 (user 2026-12-23): Mangal-trained model, newest 150 results per chart, jodi pass rate (chance 16%).
# STRONG = 25%+ in BOTH halves of the test; WEAK = near chance.  Frozen from spl/shubho_test.md - a guide, never a promise.
OC_MARK = {'madhyana': ('⭐ STRONG', 37.3), 'mangal-day': ('⭐ STRONG', 30.7), 'triveni-day': ('⭐ STRONG', 30.0), 'subhodaya': ('⭐ STRONG', 29.3),
           'triveni-morning': ('⭐ STRONG', 28.0), 'pushpa-day': ('', 27.3), 'mahalaxmi': ('', 27.3), 'pushpa-night': ('', 24.0), 'bahubali': ('', 23.3),
           'mangal-night': ('', 20.0), 'mangal-morning': ('', 19.3), 'pushpa': ('', 19.3), 'sitara-bazar': ('', 19.3),
           'mangal-bazar': ('⚠️ WEAK', 16.7), 'milan-morning': ('⚠️ WEAK', 13.3)}


def oc_mark_html(slug):
    m, r = OC_MARK.get(slug, ('', None))
    if r is None: return ''
    col = {'⭐ STRONG': '#166534;background:#dcfce7', '⚠️ WEAK': '#9a3412;background:#ffedd5'}.get(m, '#555;background:#f1f1f1')
    return f' <span style="font:bold 11px Arial;color:{col};padding:1px 6px;border-radius:9px">{m + " · " if m else ""}OC tested {r:.0f}%</span>'


def oc_grid(v, nxt_idx, mdl):
    """OC 4x4 for the next result of a mangalgames chart (same scoring as oc44.predict; week cell = row / weekday column)."""
    seq = [(int(x), i // 7, i % 7) for i, x in enumerate(v) if x != '**'] + [(0, nxt_idx // 7, nxt_idx % 7)]
    X, _, _ = o.build_set('99', seq=seq, last_only=True); side = np.array([0, 1])
    p_lr = mdl['lr'].decision_function(oc44.long_X((X - mdl['mu']) / mdl['sd'], side)).reshape(2, 10)
    Xl = X.reshape(-1, X.shape[2]); p_gb = mdl['gb'].predict_proba(np.hstack([Xl, np.repeat(side, 10)[:, None], np.tile(np.arange(10), 2)[:, None]]))[:, 1].reshape(2, 10)
    rk = lambda S: np.argsort(np.argsort(S, 1), 1); sc = rk(p_lr) + rk(p_gb) + 1e-3 * p_gb
    od, cd = (sorted(int(x) for x in np.argsort(-sc[k], kind='stable')[:4]) for k in (0, 1))
    return {'open': od, 'close': cd}


def pannas(oc):
    return {'open': [p for x in oc['open'] for p in PF['open'][str(x)]], 'close': [p for x in oc['close'] for p in PF['close'][str(x)]]}


def mark(b): return '✅' if b else '❌'


def build(DAY, dry=False):
    prev = datetime.date.fromisoformat(DAY) - datetime.timedelta(days=1); wd = prev.weekday()
    dn, nx = prev.strftime('%a %d %b %Y'), datetime.date.fromisoformat(DAY).strftime('%a %d %b %Y')
    st = json.load(open(STATE)) if os.path.exists(STATE) else {}
    mdl = oc44mg.load_model(); oc_src = 'Mangal model'
    if mdl is None: mdl = oc44.load_model(); oc_src = '24-set model (Mangal model missing - retrain: python3 tools/oc44mg.py train)'
    idx = get('https://mangalgames.com/')
    res_rows, cards, warn, live_new = [], [], [], []
    if oc_src != 'Mangal model': warn.append(f'OC 4x4 made by the {oc_src}')
    ocm = 'mg' if oc_src == 'Mangal model' else '24'
    for slug, name, h in CH:
        try:
            full, v = fetch(slug, idx)
            try: P = mg_panel.fetch(slug, idx)
            except Exception as e: P = []; warn.append(f'{name}: panel chart not read - {e}')
        except Exception as e:
            warn.append(f'{name}: could not read the site - {e}'); continue
        seq = [int(x) for x in v if x != '**']; last = len(v) - 1
        fresh = len(full) % 7 == 0 and last % 7 == wd
        pl = P[-1] if P else None
        if pl and pl[2] != f'{seq[-1]:02d}': warn.append(f'{name}: panel chart latest {pl[2]} ({pl[0]}) is not the jodi chart latest {seq[-1]:02d} - pannas not scored'); pl = None
        old = st.get(slug); row = None
        if old and 'idx' not in old: old['idx'] = [i for i, x in enumerate(v) if x != '**'][old['n'] - 1]     # old state: by count (once)
        newi = [i for i in range(old['idx'] + 1, len(v)) if v[i] != '**'] if old else []    # by POSITION: a late-filled old ** cell cannot shift it
        if old and sum(1 for x in v[:old['idx'] + 1] if x != '**') != old['n']: warn.append(f'{name}: an older chart cell was filled in late by the site - scored by date, not affected')
        if old and newi:                                                          # score the lists made last time on the first result after them
            r = int(v[newi[0]]); a, b = r // 10, r % 10; ok40 = r in old['list']
            rec = next((x for x in P if old.get('pdate') and x[0] > old['pdate']), None) if P else None
            if rec and rec[2] != f'{r:02d}': rec = None
            oc = old.get('oc'); pn = old.get('pan')
            row = {'name': name, 'r': f'{r:02d}', 'panel': f'{rec[1]}-{rec[2]}-{rec[3]}' if rec else '', 'late': not (fresh and len(newi) == 1),
                   'l40': ok40, 'od': (a in oc['open']) if oc else None, 'cd': (b in oc['close']) if oc else None,
                   'op': (rec[1] in pn['open']) if (rec and pn) else None, 'cp': (rec[3] in pn['close']) if (rec and pn) else None}
            row['oc'] = (row['od'] and row['cd']) if oc else None
            live_new.append([prev.isoformat(), slug, r, int(ok40), row['oc'], row['od'], row['cd'], row['op'], row['cp']])
        if not old or last != old['idx']:
            nidx = last + max(1, (datetime.date.fromisoformat(DAY) - datetime.date.fromisoformat(pl[0])).days) if pl else last + 1
            g = oc_grid(v, nidx, mdl)
            st[slug] = {'n': len(seq), 'idx': last, 'after': seq[-1], 'list': teamA(v), 'oc': g, 'ocm': ocm, 'pan': pannas(g), 'made': DAY, 'pdate': pl[0] if pl else (P[-1][0] if P else None)}
        elif 'oc' not in st[slug]:                                                # first night: lists made before OC / panna were added
            nidx = last + max(1, (datetime.date.fromisoformat(DAY) - datetime.date.fromisoformat(pl[0])).days) if pl else last + 1
            g = oc_grid(v, nidx, mdl); st[slug].update(oc=g, ocm=ocm, pan=pannas(g), pdate=pl[0] if pl else None)
        if not fresh and old and not row: warn.append(f'{name}: no result in the {prev.strftime("%A")} column (closed / not posted)')
        res_rows.append(row or {'name': name, 'none': True, 'fresh': fresh, 'latest': f'{seq[-1]:02d}', 'panel': f'{pl[1]}-{pl[2]}-{pl[3]}' if pl and fresh else ''})
        cards.append((name, h, st[slug], slug))
    if not dry:
        st.setdefault('log2', []).extend(live_new); json.dump(st, open(STATE, 'w'), indent=0)
    L = st.get('log2', []) if not dry else st.get('log2', []) + live_new
    tal = lambda k: (sum(1 for x in L if x[k]), sum(1 for x in L if x[k] is not None))
    t40, toc, top_, tcp = tal(3), tal(4), tal(7), tal(8)
    pct = lambda a, n: f'{a} of {n} ({100*a/n:.1f}%)' if n else 'starts with the next results'
    scored = [r for r in res_rows if not r.get('none')]
    n40 = sum(r['l40'] for r in scored); noc = sum(bool(r['oc']) for r in scored)
    nop = sum(bool(r['op']) for r in scored); ncp = sum(bool(r['cp']) for r in scored)
    # ---------- html ----------
    th = ''.join(f'<th style="background:#1f3b63;color:#fff;padding:5px 6px;font-size:11px">{x}</th>' for x in
                 ('Chart', 'Result', 'Panna (open-jodi-close)', '40', 'OPEN digit', 'CLOSE digit', 'OC 4x4 jodi', 'OPEN panna', 'CLOSE panna'))
    tr = ''
    for i, r in enumerate(res_rows):
        bg = '#ffffff' if i % 2 else '#f4f7fb'
        if r.get('none'):
            tr += (f'<tr style="background:{bg}"><td style="padding:4px 6px"><b>{r["name"]}</b></td>'
                   f'<td colspan="8" style="padding:4px 6px;color:#666">{"🆕 first list – latest result " + r["latest"] + (" (" + r["panel"] + ")" if r["panel"] else "") + " on " + dn if r["fresh"] else "⏳ no new result on " + dn + " (closed / not posted)"}</td></tr>')
            continue
        c = lambda b: f'<td style="text-align:center;padding:4px 6px">{"–" if b is None else mark(b)}</td>'
        tr += (f'<tr style="background:{bg}"><td style="padding:4px 6px"><b>{r["name"]}</b></td><td style="text-align:center;font:bold 14px Consolas,monospace">{r["r"]}{" *" if r["late"] else ""}</td>'
               f'<td style="text-align:center;font:12px Consolas,monospace">{r["panel"] or "–"}</td>' + c(r['l40']) + c(r['od']) + c(r['cd']) + c(r['oc']) + c(r['op']) + c(r['cp']) + '</tr>')
    if scored:
        tr += (f'<tr style="background:#fff4d6;font-weight:bold"><td style="padding:5px 6px">PASSED</td><td></td><td></td>'
               f'<td style="text-align:center">{n40}/{len(scored)}</td><td style="text-align:center">{sum(bool(r["od"]) for r in scored)}</td><td style="text-align:center">{sum(bool(r["cd"]) for r in scored)}</td>'
               f'<td style="text-align:center">{noc}/{len(scored)}</td><td style="text-align:center">{nop}</td><td style="text-align:center">{ncp}</td></tr>')
    table = (f'<div style="margin:12px 0 4px;font:bold 13px Arial;color:#1f3b63">📋 RESULT LIST – {dn} – PASS ✅ / FAIL ❌</div>'
             f'<table cellpadding="0" cellspacing="0" style="{F};font-size:12px;border-collapse:collapse;width:100%;border:1px solid #cdd6e4">'
             f'<tr>{th}</tr>{tr}</table><div style="font-size:11px;color:#777;margin-top:3px">* = an older day the site posted late · – = not scored (no panel line-up / first night)</div>')
    live = (f'<div style="margin:8px 0;padding:8px 10px;background:#fff;border-left:4px solid #ffd166;border-radius:6px;font-size:12px;color:#222">'
            f'<b>LIVE TALLY</b> (from 22 Dec 2026): 40 numbers {pct(*t40)} · OC 4x4 {pct(*toc)} · OPEN panna {pct(*top_)} · CLOSE panna {pct(*tcp)}'
            f'<br><span style="color:#666">Tested on 2,250 held-out results: 40 → 49.7% (chance 40%) · OC 4x4 → 25.2% with the Mangal-trained model from 24 Dec (old 24-set model 19.3%, chance 16%) · OPEN panna 12.0% / CLOSE panna 10.2% (chance 5.45%). Never sure hits.</span></div>')
    def card(name, h, s, slug=''):
        g = '<br>'.join(' '.join(f'{x:02d}' for x in sorted(s['list'])[i:i + 8]) for i in range(0, 40, 8))
        oc = s.get('oc') or {'open': [], 'close': []}; pn = s.get('pan') or {'open': [], 'close': []}
        jod = ' '.join(sorted(f'{a}{b}' for a in oc['open'] for b in oc['close']))
        pr = lambda L: ' '.join(panna.chip(p) for p in sorted(L))
        return (f'<div style="display:inline-block;vertical-align:top;width:370px;margin:8px 8px 2px 0">'
                f'<table cellpadding="0" cellspacing="0" style="{F};width:100%;border:1px solid #cdd6e4;border-radius:8px;border-collapse:separate">'
                f'<tr><td style="background:#eef3fa;padding:7px 12px;border-radius:8px 8px 0 0"><b style="color:#1f3b63;font-size:15px">{name}</b> <span style="color:#777;font-size:11px">· 40 tested {h}/150</span></td></tr>'
                f'<tr><td style="padding:6px 12px 2px"><div style="font-size:11px;color:#777">40 NUMBERS (Team A) – for {nx}</div>'
                f'<div style="font:bold 14px/1.7 Consolas,Menlo,monospace;letter-spacing:2px;background:#f7f9fc;padding:5px 9px;border-radius:6px">{g}</div></td></tr>'
                f'<tr><td style="padding:6px 12px 2px;font-size:12px"><div style="font-size:11px;color:#777">🎯 OC 4x4 · {"Mangal-trained model" if s.get("ocm") == "mg" else "24-set model"}{oc_mark_html(slug)}</div>'
                f'OPEN <b style="font:bold 15px Consolas,monospace;color:#b45309">{" ".join(map(str, sorted(oc["open"])))}</b> × CLOSE <b style="font:bold 15px Consolas,monospace;color:#1d4ed8">{" ".join(map(str, sorted(oc["close"])))}</b>'
                f'<div style="font:12px/1.6 Consolas,monospace;color:#333">{jod}</div></td></tr>'
                f'<tr><td style="padding:6px 12px 10px;font-size:12px"><div style="font-size:11px;color:#777">🎴 PANNA 12 + 12</div>'
                f'<div>OPEN: <span style="font:12px Consolas,monospace">{pr(pn["open"])}</span></div><div>CLOSE: <span style="font:12px Consolas,monospace">{pr(pn["close"])}</span></div></td></tr></table></div>')
    head = (f'<div style="background:#14213d;background-image:linear-gradient(135deg,#14213d 0%,#7a3b10 100%);border-radius:14px;padding:16px">'
            f'<div style="font:bold 10px Arial;color:#ffd166;letter-spacing:2px">15 MANGAL CHARTS · 40 NUMBERS · OC 4x4 · PANNA 12+12</div>'
            f'<div style="font:bold 25px Georgia,serif;color:#fff;margin-top:4px">🌅 SHUBHODAYAM-MANGALAM</div>'
            f'<div style="font:14px Arial;color:#e6dccf;margin-top:2px">results of {dn} · new lists for {nx}</div></div>')
    wtxt = ''.join(f'<div style="font-size:12px;color:#9b1c1c">⚠️ {w}</div>' for w in warn)
    html = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"></head><body style="margin:0;background:#fff">'
            f'<div style="max-width:790px;margin:auto;padding:8px;{F}">{head}{table}{live}{wtxt}'
            f'<div style="margin:10px 0 0;font:bold 13px Arial;color:#1f3b63">NEW LISTS – for {nx} (or the chart\'s next open day) &nbsp; {panna.legend()}</div>'
            + '<div style="font-size:11px;color:#555;margin:3px 0">OC 4x4 mark (150 tested results per chart, jodi pass, chance 16%): '
               '<b style="color:#166534">⭐ STRONG</b> = 25%+ in both halves of the test · <b style="color:#9a3412">⚠️ WEAK</b> = near chance · no mark = in between. A guide, never sure.</div>'
            + ''.join(card(*c) for c in cards) + '</div></body></html>')
    txt = f'SHUBHODAYAM-MANGALAM – results of {dn}, lists for {nx}\n' + '\n'.join(
        f'{n:16s} {(OC_MARK.get(sl, ("",))[0] or ""):10s} 40: {" ".join(f"{x:02d}" for x in sorted(s["list"]))} | OC {"".join(map(str, sorted(s["oc"]["open"])))}x{"".join(map(str, sorted(s["oc"]["close"])))} | '
        f'OP {" ".join(sorted(s["pan"]["open"]))} | CP {" ".join(sorted(s["pan"]["close"]))}' for n, h, s, sl in cards)
    subj = (f'🌅 SHUBHODAYAM-MANGALAM – 15 Mangal charts – 40 + OC 4x4 + PANNA – for {nx}'
            + (f' | {dn[:10]}: 40 {n40}/{len(scored)} · OC {noc} · panna {nop}+{ncp}' if scored else ''))
    return subj, html, txt, warn


if __name__ == '__main__':
    DAY = sys.argv[1]; dry = '--dry' in sys.argv
    subj, html, txt, warn = build(DAY, dry)
    print(subj, len(html.encode()), 'bytes'); print(txt); [print('⚠️', w) for w in warn]
    if dry: open(os.path.expanduser('~/.cache/shubho_preview.html'), 'w').write(html); sys.exit()
    import oma_mail; oma_mail.send(subj, html, txt)
    print('SHUBHODAYAM-MANGALAM email sent')
