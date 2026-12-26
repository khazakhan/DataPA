"""Builds day24/DAY24_COMMANDS_GUIDE.pdf - every DAY-24 command with a short description (user 2026-12-03)."""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = 'day24/DAY24_COMMANDS_GUIDE.pdf'
st = getSampleStyleSheet()
H1, H2, N = st['Title'], st['Heading2'], st['BodyText']
code = ParagraphStyle('code', parent=N, fontName='Courier', fontSize=8.5, leading=10.5)
cell = ParagraphStyle('cell', parent=N, fontSize=8.5, leading=10.5)
def table(rows, widths):
    data = [[Paragraph(f'<b>{a}</b>', cell), Paragraph('<b>What it does</b>', cell)]] if False else []
    data = [[Paragraph('<b>Command</b>', cell), Paragraph('<b>What it does</b>', cell)]]
    for c, d in rows: data.append([Paragraph(c, code), Paragraph(d, cell)])
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.4, colors.grey), ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dfe8f5')),
                           ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 4), ('RIGHTPADDING', (0, 0), (-1, -1), 4)]))
    return t
W = [8.2 * 28.35, 9.8 * 28.35]
S = [Paragraph('DAY-24 Commands Guide', H1), Paragraph('<b>Updated 2026-12-15 - CHECK BEFORE EVERY EMAIL (section 15):</b> before the 1 AM emails go out, all 24 sets are re-checked against their sites: each result must equal the site, each next-day "after" number must equal the chart\'s latest result, and a site that redirects is used only if our latest 12 results line up on it. A wrong ** (closed) on an open day is fixed by itself from the site and that set\'s list is remade. If anything still fails, NO email is sent: you get one "HELD" warning and it retries every hour while the laptop is on (until 11 PM), waits for the internet after wake-up, and the Maharani checks catch up after sleep. WEEKLY SCHEDULE (read from the chart columns): 14 sets run every day Mon-Sun, 7 sets Mon-Sat, 3 sets Mon-Fri - so Mon-Fri 24 sets, Saturday 21, Sunday 14. Sets 07, 10, 16 now read from sattamatkaji.bet (madhurresult.live redirects there). Extra charts are now scored every night (no more "waiting"); a closed day shows "no result (closed)". Maharani mid-day checks: 14:40, 15:10, 15:40, 16:10, 16:40 and 19:50, 20:20, 20:50, 21:15, 21:45.', N), Spacer(1, 6), Paragraph('Earlier 2026-12-13 - DEEP SUPREME-40 LIVE from the lists for Mon 14 Dec: the same 4-model team with 23 extra chart features; fair 4-fold test 44.72% -> 45.34% (z +3.16), 18 of 24 sets better (spl/sup40_deep_test.md). The old model\'s list is kept in each day file as listOld for a live side-by-side count (python3 tools/day24.py oldfill DAY). Old model file: tools/supreme40_model_old.pkl. Earlier 2026-12-12 - NEW: bash day24.sh sendnow = all 4 emails at once by hand (section 1). Sites: dpbossss.com now opens its mirror dpbosse.mobi / dpbosss.media - accepted (same page, results must line up). dpbossme.com is NOT used: its numbers differ from ours (checked 12 Dec). ONE VISIT: every dpboss page is read once per email run and kept 2 hours (~/.cache/datascinceanal/dpcache), so all lists of one email use the same single read; the Maharani mid-day check now visits only twice a day, 14:40 and 19:50. TARA DP: when tara567.com is down, Kamal Night + the 3 Andhra charts are read from dpboss. Earlier 2026-12-08 - ONE NIGHTLY CHECK: no hourly emails; the sites are read once at 1:00 AM and ONE email is sent (section 5). MANGALPUSHPA (section 14): Mangal Day, Pushpa Day (mangalgames), Mangal Night - 40 numbers each inside the one daily email. CLEAR DATES: in the email every "Next" list now says the day it is for (e.g. "Next 40 numbers – for Tue 08 Dec 2026"), and a yellow HOW TO READ box above EDRPASS says: LEFT 40 = the checked day, RIGHT = the NEW list to use. ALSO NEW: SPECIAL SET TARA DP (section 12): tara567 + dpboss220patti charts; 40 numbers for 6 charts (TOP 3 + Tara Andhra 3) inside the one daily email. MISS STUDY of Sets 1-24 (section 13): no gap fill passed the fair test, SUPREME-40 unchanged. Earlier 2026-12-08 - HONEST CORRECTION: EDRPASS about 46% per chart (not 50-80%), SPL TOP 5 about 1.7% - fair re-check with the newest 60 results held out; Tara Mumbai Night and 7 charts with copied history removed (sections 10-11). SET 22 FIX: its site shows 964 old results twice; the copy is removed (real history 1,348 results) and every morning all 24 charts are checked for copied blocks (warning email if found). Also 2026-12-07: the day\'s results come in ONE single email (final + EDRPASS + SPL + review + 4 PDF sheets) the moment all 24 sets are over or closed - no more waiting for 3 AM (section 5); EVERY email shows the laptop system time (subject starts with e.g. "08:39 05 Dec |" and the first line says "Sent: Saturday 05 Dec 2026, 08:39:35 (IST, laptop system time)"); EDRPASS + SPL OWN email, plus EDRPASS + SPL ENTRY SHEET and RESULT SHEET (email + PDF) every day (section 11); also: section 10 SPL (one number for every chart, *** TOP 5, STRONG 40) and section 11 EDRPASS 20 (charts that pass most often with 40 numbers).', N),
     Paragraph('Daily SUPREME-40 lists for the 24 sets, results, passes per day, Team A, email and WhatsApp. '
               'Open a terminal and first go to the project folder: <font face="Courier">cd ~/DataScinceAnal</font>. '
               'DAY is a date like <font face="Courier">2026-12-03</font>; when it is left out, today is used.', N), Spacer(1, 8),
     Paragraph('1. Daily use (the ones you need)', H2),
     table([('bash day24.sh site', 'MAIN DAILY COMMAND. Reads today\'s new results of all 24 sets from the 4 sites, shows the table '
                                   '(Set, Name, After, Result PASS/miss with rank, 40 numbers) and "Passes today: N of 24", emails it, '
                                   'opens WhatsApp with it ready, then asks "Switch to Team A? (y/n)". Run it as often as you like - '
                                   'each run only adds results that are new. When all 24 are in, the next day\'s lists are made by itself.'),
            ('bash day24.sh sendnow', 'NEW 12 Dec 2026 - ALL EMAILS NOW, by hand. Sends the 4 nightly emails at once, in the usual order: '
                                   'ONE MEN ARMY, main (all results + lists), 4 GUN BULLETS, ALL LISTS - for the finished day (yesterday). '
                                   'If the 1 AM run has not mailed that day yet (laptop was off), it runs the full nightly job now (reads the sites, closes the day, all emails). '
                                   'Add a date for another finished day: bash day24.sh sendnow 2026-12-11. Safe to repeat - nothing is scored twice. Takes about 5-10 minutes.'),
            ('bash day24.sh', 'Shows today\'s table on screen (lists and the results so far). Sends nothing.'),
            ('bash day24.sh 2026-12-03', 'Shows that day\'s table on screen.'),
            ('bash day24.sh score 2026-12-03 "set 22: 45"', 'Record result(s) yourself - one set ("set 22: 45"), several ("07=12 10=34") or '
                                   'all 24 in order (Set 01 first, ** = no result). Your result is used if a site differs. Then shows, '
                                   'sends and asks the Team A question, like "site".'),
            ('bash day24.sh teamA', 'Shows Team A\'s table for today (its own 40 numbers, PASS/miss, Team A passes) and sends it too.'),
            ('bash day24.sh tally', 'Passes per day so far - live and Team A side by side.'),
            ('bash day24.sh send', 'Sends today\'s table again (email + WhatsApp). Add a date to send another day.')], W),
     Spacer(1, 8), Paragraph('2. Where the 24 sets come from (read automatically)', H2),
     table([('dpbossss.com', '02 Sridevi, 04 Maharani, 05 Time Bazar, 06 Madhur Day, 08 Milan Day, 09 Rajdhani Day, 11 Supreme Day, '
                             '12 Kalyan, 13 Maharani Day, 14 Sridevi Night, 15 Madhur Night, 18 Night Time Bazar, 19 Milan Night, '
                             '20 Rajdhani Night, 21 Kalyan Night, 23 Main Bazar, 24 Maharani Night'),
            ('sattamatkajodi.com', '01 Raja Rani Morning, 03 Star Morning, 17 Supreme Night'),
            ('sattamatkaji.bet (was madhurresult.live)', '07 Raja Rani Day, 10 Star Day, 16 Star Night'),
            ('sattamatka.email', '22 Raja Rani Night'),
            ('Safety', 'A site result is taken only where our latest 12 results are found exactly once on the page. Otherwise nothing is '
                       'added. A result already in the chart is never added twice.'),
            ('Gentle reading', 'A game is read only after its close time, at most once every 15 minutes while its result is waiting; the 7 '
                               'extra charts at most every 30 minutes (hourly run only). Very few requests per site.'),
            ('Backups', 'For 14 sets the BACKUP site is read first, the main site only if it fails (02 04 05 06 08 09 11 12 14 15 19 20 21 23); '
                        'a page that serves a different chart is re-read before giving up. Sets 13, 18, 24 have no backup: if their '
                        'site keeps failing you get one warning email - send that result with: bash day24.sh score DAY "set 18: RR".')], W),
     Spacer(1, 8), Paragraph('3. Extra charts (Team A main list; not part of the university 24)', H2),
     Paragraph('Mahadevi Night, Super King Night, Super King, Milan Bazar Morning, Meena Bazar, Milan Bazar Day, Gama Morning - read '
               'from dpbossss.com and shown under the 24 in the table, email and WhatsApp, with "Extra charts, Team A: N of 7 passed".', N),
     PageBreak(), Paragraph('4. Advanced commands (python3 tools/day24.py ...)', H2),
     table([('python3 tools/day24.py site [DAY]', 'Read the 24 sets from the sites and show the table (no sending, no question).'),
            ('python3 tools/day24.py show [DAY]', 'Show the live table (with the extra charts).'),
            ('python3 tools/day24.py showA [DAY]', 'Show the Team A table (makes Team A lists for that day if missing).'),
            ('python3 tools/day24.py score DAY "..."', 'Record results (same forms as day24.sh score), no sending.'),
            ('python3 tools/day24.py make DAY', 'Make the 40-number lists (live + Team A + extra charts) for DAY from the charts as they are now. '
                                                'Normally automatic once all 24 results of the previous day are in.'),
            ('python3 tools/day24.py extra [DAY]', 'Re-read the 7 extra charts from the site and remake their lists for DAY.'),
            ('python3 tools/day24.py tally', 'Rebuild and print the passes-per-day tracker (day24/tracker.md). From 26 Dec 2026 it also shows live % of sets scored and the 7-day live % - read those, not the raw count (Sundays have only 14 sets; day-to-day swings are normal luck, tested on 846 days).'),
            ('python3 tools/day24.py status', 'Each set: number of results and its last 3 results; which days have lists.'),
            ('python3 tools/day24.py sync 05 "rows"', 'Catch-up: paste a set\'s last rows; adds only the new results (needs 3+ matching cells).'),
            ('python3 tools/day24.py add 05 12 34', 'Append results to set 05 directly, no checks (rarely needed).'),
            ('python3 tools/day24_send.py [DAY] [--teamA] [--dry]', 'Send a day\'s table by email + WhatsApp; --teamA sends Team A\'s table; '
                                                                   '--dry only shows what would be sent.'),
            ('python3 tools/day24_guide.py', 'Rebuild this PDF guide.')], W),
     Spacer(1, 8), Paragraph('5. ONE nightly check at 1:00 AM and ONE email (automatic, on this laptop)', H2),
     Paragraph('Time stamp: every email from this laptop starts its subject with the laptop system time (HH:MM DD Mon) and its first line says the full send time (tools/mailtime.py).', N),
     table([('(automatic, 1:00 AM)', 'UPDATED 08 Dec 2026 (your choice): NO hourly emails and NO reading the sites all day. Once a night at 1:00 AM '
                                   '(all 24 sets close by 11:59 PM) the laptop reads the sites ONCE, closes the finished day (a set with no result = ** / closed; '
                                   'a site that cannot be read is tried 4 times, 3 minutes apart, then a short warning email), checks every chart for copied blocks, '
                                   'makes the next day\'s lists and sends ONE email "DAY-24 ALL RESULTS – <date>: N of M passed | EDRPASS | SPL | TARA DP | MANGALPUSHPA": '
                                   'final results (live + Team A, extra charts, next day\'s 40-number lists), EDRPASS + SPL, SPECIAL SET TARA DP, MANGALPUSHPA, the daily review '
                                   'and 4 PDF sheets. If the laptop is asleep or off at 1 AM, it runs right after the laptop wakes or starts (up to 3 missed days are sent, oldest first). '
                                   'EDRPASS/SPL charts that close after 1 AM (e.g. Kaali 01:35) show "waiting" and are scored in the next night\'s email. '
                                   'BEFORE SENDING a COMPLETENESS CHECK runs (a part not made is tried 3 times): the email starts with a green box "✅ everything is included" listing 10 items '
                                   '(24 results, 24 new lists, 7 extra lists, final, EDRPASS, SPL, TARA DP 6, MANGALPUSHPA 3, review, 4 PDFs); if anything is missing the box is red with ❌ and the subject starts "⚠️ INCOMPLETE".'),
            ('(inside the one daily email)', 'ENTRY SHEET (PDF) "DAY-24 ENTRY SHEET – <date>": the 24 games in the MS app order, each with its '
                                                'close time and 40 numbers on one line, an explanation box (what it is, JODI rule, PASS/MISS, chance, '
                                                'time the numbers were fixed + fingerprint) and empty Result JODI / PASS-MISS columns; one-page PDF '
                                                'attached - ready to forward to the university. Once a day.'),
            ('(inside the one daily email)', 'RESULT SHEET (PDF) "DAY-24 RESULT SHEET – <date>: N of 24 passed": the same sheet filled in - '
                                                         'each result, PASS (green) / MISS (red), the result highlighted inside its 40 numbers, TOTAL.'),
            ('(inside the one daily email)', 'DAILY REVIEW "🔎 DAY-24 DAILY REVIEW – <date>": every set\'s rank 1-100 (live and Team A), '
                                                          'near misses, why the misses happened, the running record of all days, and the boost '
                                                          'checks R1-R4 (fixed in advance): Team A only after 30+ days with z >= +2; a set under 25% '
                                                          'over 20+ days -> check its data; near misses reported only (40 cap); a pattern the model '
                                                          'misses -> tested on the full history first. Saved in day24/reviews/.'),
            ('python3 tools/day24_review.py DAY [--dry]', 'Write (or preview) the daily review of DAY by hand.'),
            ('python3 tools/day24_entry.py DAY [--results] [--dry]', 'Send (or preview) the entry sheet of DAY by hand; --results = the filled result sheet.'),
            ('(automatic, warning)', 'WARNING EMAIL "⚠️ DAY-24 CHECK NEEDED": if a site cannot be read or a set\'s results do not line up '
                                    'in two checks in a row, one short email names the set and the command to send its result yourself. '
                                    'Sites are read gently: only games already closed, a pause between pages, one retry.'),
            ('systemctl --user list-timers \'day24*\'', 'Shows when the next 1 AM check runs.'),
            ('systemctl --user start day24-final3.service', 'Run the 1 AM check now (only days that are finished and not yet mailed).'),
            ('tail -30 ~/DataScinceAnal/day24/watch.log', 'What the 1 AM checks did (log).'),
            ('python3 tools/day24_final.py DAY [--dry]', 'Send (or preview) the final email of DAY by hand.'),
            ('systemctl --user enable --now day24.timer day24-watch.timer', 'OLD hourly emails + 5-minute watcher - switched OFF 08 Dec 2026; this turns them back on.'),
            ('python3 tools/day24_send.py DAY --mail-only', 'Email only (no WhatsApp) the table of DAY.')], W),
     Spacer(1, 8), Paragraph('6. Sending settings (private, on this laptop only)', H2),
     table([('nano ~/.config/day24/send.env', 'WHATSAPP_NUMBER, MAIL_TO, MAIL_USER, MAIL_APP_PASSWORD (16-letter Gmail app password), '
                                               'CALLMEBOT_APIKEY (optional: fills = WhatsApp sent automatically; empty = WhatsApp opens with the '
                                               'message ready and you press Send). Never paste the password in chat.')], W),
     Spacer(1, 8), Paragraph('7. Laptop and long jobs', H2),
     table([('bash ~/.cache/datascinceanal/new/status.sh', 'Shows the state of long background tests (build, results). Read only.'),
            ('bash ~/.cache/datascinceanal/travel.sh', 'Before carrying the laptop while a long test runs: removes the sleep blocks and puts '
                                                       'the laptop to sleep safely (work pauses, nothing lost).'),
            ('bash ~/.cache/datascinceanal/home.sh', 'After opening it again: puts the sleep blocks back for tests still running, shows status.'),
            ('git pull', 'Before using the commands locally, if work was done in another session.')], W),
     Spacer(1, 8), Paragraph('9. New laptop (if this one fails)', H2),
     table([('git clone https://github.com/khazakhan/DataPA.git DataScinceAnal', 'Get the whole project (code, models, 24 charts, lists, results).'),
            ('cd DataScinceAnal && bash setup/day24_setup.sh', 'One command: installs the Python packages (scikit-learn 1.7.2 for the saved models), '
                                                              'creates the private settings file, installs + starts the hourly and 5-minute timers, '
                                                              'and optionally the claude "continue" shortcut.'),
            ('nano ~/.config/day24/send.env', 'Fill in WhatsApp number, email, Gmail app password (a NEW app password for the new laptop).'),
            ('bash day24.sh send', 'Test: the table should arrive by email.')], W),
     Spacer(1, 8), Paragraph('8. What the numbers mean', H2),
     Paragraph('A set PASSES when its result is one of its 40 numbers. Target: 18+ of 24 a day. With 40 numbers chance alone gives about '
               '9.6 a day; SUPREME-40 averaged about 10.7 in fair tests (Sets 1-24, hide-and-test). Team A is shown side by side; live '
               'SUPREME-40 stays the main model for the 24 sets. No result is ever promised.', N),
     Spacer(1, 8), Paragraph('10. SPL - Single Prediction Logic (automatic)', H2),
     Paragraph('ONE number for the next result of every chart: about 172 dpbossss charts + 136 lottoluck markets (about 308). Chance for one '
               'number is 1%. Tested on 72,663 dpbossss results it never trained on: 1.28% (a second time split gave 1.09%), so about 3-5 '
               'passes a day out of about 308 (chance about 3). lottoluck shows the site\'s own draws (29 days only): SPL is at chance there.', N),
     table([('(automatic, night)', 'Before the DAY-24 final email, all charts are read once (gently, 1.2 s apart), the day\'s SPL picks are scored '
                                   'and a new pick is made for every chart. The final email then shows, under Live and Team A: '
                                   '*** SPL TOP 5, SPL STRONG 40 (N of M passed), all charts (PASS first) and every chart\'s next SPL.'),
            ('(automatic, first hourly run after 06:00)', 'Reads all charts again: late-night results are scored, missing picks are made.'),
            ('*** SPL TOP 5', 'The *** charts: Milan Day, Star Tara Night, Kamal Night, Kaali, Night Janta. Fair re-check 08 Dec 2026: about 1.7% per pick '
                                '(chance 1%) - a hit is still rare. Tara Mumbai Night removed: its old pattern died (0 of its newest 60).'),
            ('SPL STRONG 40', 'Charts where SPL beat chance in BOTH halves of unseen results (ranked by the weaker half). '
                                 'Fair group expectation about 1.5% per pick. List: spl/strong.json.'),
            ('python3 tools/spl_daily.py run', 'Do an SPL run by hand (read all charts, score, new picks). Takes about 10 minutes.'),
            ('python3 tools/spl_daily.py show DAY', 'Print DAY\'s SPL results (passes first).'),
            ('cat spl/tracker.md', 'SPL passes per day: all charts, STRONG 40, dpboss, lottoluck, and what chance expects.'),
            ('python3 tools/spl_test.py', 'Re-run the rule test (each rule\'s hit rate, older 70% v newer 30%).'),
            ('python3 tools/spl_bychart.py', 'Re-check which charts suit SPL (choose on one period, confirm on a later one).'),
            ('python3 tools/spl_model.py --final', 'Retrain the live SPL model on all downloaded history (spl/spl_final.pkl).')], W),
     Spacer(1, 8), Paragraph('11. EDRPASS 20 - charts that pass most often with 40 numbers (automatic)', H2),
     Paragraph('The 20 dpbossss charts where a 40-number list passed most often, chosen fairly: beat chance (40%) in BOTH halves of results '
               'the model never trained on. HONEST LEVEL (fair re-check 08 Dec 2026, last 60 results held out): about 46% per chart, all charts 42.6%, chance 40%; about 9 of 20 a day. Charts with copied site history and Tara Mumbai Night (pattern died) are left out. No chart passes '
               'every day. In the email: LEFT 40 numbers = the day being checked (PASS / MISS); RIGHT "Next 40 numbers – for <date>" = the NEW list for the next day (a chart still waiting keeps its left 40). '
               'Same-kind pools were tested and were worse (42.5%) than one pool for all charts (43.4%), so one pool is used. '
               'These are dpbossss charts, not the 24 university sets (those stay on SUPREME-40).', N),
     table([('(automatic, night)', 'In the same SPL run: each EDRPASS chart\'s 40 numbers are scored and the next 40 made. The EDRPASS + SPL email shows '
                                   '"EDRPASS 20: N of M passed" first, before SPL: Chart, Tested pass rate, After, 40 numbers for the day '
                                   '(result green), Result, PASS/miss, Next after, Next 40 numbers.'),
            ('(inside the one daily email)', 'EDRPASS + SPL section (counts also in the email title "EDRPASS N of M | SPL N of M"): '
                                                         'EDRPASS 20, *** SPL TOP 5, SPL STRONG 40, all charts and the next picks.'),
            ('(inside the one daily email, PDFs)', 'EDRPASS + SPL RESULT SHEET – <date> (filled: result, PASS/MISS, TOTAL) and EDRPASS + SPL ENTRY SHEET – <next date> '
                                              '(the new numbers), each as email + printable PDF like the DAY-24 sheets: explanation box, After, the 40 numbers / SPL '
                                              'number, fingerprint. Page 1 EDRPASS 20, page 2 SPL for all charts (*** TOP 5, S STRONG 40, LL lottoluck). PDFs in spl/sheets/.'),
            ('python3 tools/spl_entry.py DAY [--results] [--dry]', 'Send the EDRPASS + SPL entry sheet (or with --results the result sheet) of DAY by hand.'),
            ('python3 tools/day24_allmail.py DAY [--dry]', 'Send (or preview) the ONE daily email of DAY by hand.'),
            ('python3 tools/spl_mail.py DAY [--dry]', 'Send (or preview the title of) only the EDRPASS + SPL part of DAY as its own email.'),
            ('python3 tools/edrpass_test.py', 'Re-run the EDRPASS test (one pool v same-kind pools, choose charts on one period, confirm on a later one). '
                                              'Writes spl/edrpass.json and the list spl/edrpass_list.json. About 20 minutes.'),
            ('cat spl/tracker.md', 'Daily counts, including the column "EDRPASS 20 (40 numbers)".')], W),
     Spacer(1, 8), Paragraph('12. SPECIAL SET TARA DP - tara567 + dpboss220patti charts (automatic, inside the one daily email)', H2),
     Paragraph('Charts read from tara567.com (24 charts) and dpboss220patti.com (39 charts; India Day and IPL Baazar Night left out - copied blocks). '
               'Fair test 08 Dec 2026 (last 150 results of each chart held out): the learned model passes 42.1% with 40 numbers (chance 40%) and 4.46% with 4 '
               '(chance 4%). Sizes 8 / 12 / 16 / 20: 8.5 / 14.0 / 19.2 / 22.9% on the 6 email charts. The OCJP script was worse on these charts '
               '(FINAL 4 2.68%, below chance), so it is not used. "Best of best" chart picks fell back to about 40% on unseen rounds - no chart is sure. '
               'In the email: DP220 Main Matka Day, Tara567 Kamal Night, DP220 Big Bazar (most model hits in the test, 50-53%) + Tara567 Andhra Morning / Day / Night '
               '(your choice, 42-45%). Each night: charts read fresh, last list marked PASS / miss, next 40 made, live tally; title shows "TARA DP N of M". '
               'Honest level about 41-43% per chart.', N),
     table([('python3 tools/sptd_mail.py DAY', 'Print the SPECIAL SET TARA DP section by hand (reads the 6 charts, scores, next 40).'),
            ('python3 tools/sptd_fetch.py [tr|p2|all]', 'Download all tara567 (tr_) and dpboss220patti (p2_) charts into spl/charts/.'),
            ('python3 tools/sptd_daily.py [--fetch] [--train]', '4 numbers for every one of the 59 charts (spl/sptd/DAY.json); --train retrains spl/sptd_model.pkl.'),
            ('python3 tools/sptd_test.py 150 40', 'Re-run the fair test (last 150 held out) at any size, e.g. 4 or 40. Result spl/sptd_test40.md.'),
            ('python3 tools/sptd_ocjp_compare.py', 'OCJP script v model at sizes 4-40 on the 6 email charts (spl/sptd_ocjp_compare.md).'),
            ('cat spl/sptd_top3.json', 'The 6 charts\' current 40 numbers and the live PASS / miss log.')], W),
     Spacer(1, 8), Paragraph('13. Miss study - Sets 1-24 (08 Dec 2026, nothing changed)', H2),
     Paragraph('All 54,709 rounds, each set predicted by a model that never saw it: SUPREME-40 44.41% = 10.66 sets a day. The result lands about 1% at every '
               'place outside the 40 (places 41-50 1.03%, 31-40 1.05%) - no near-miss group to fill. Pass after a miss 44.7%, after a pass 44.1% (no streaks). '
               'Ten one-number fills (EP repeat, reverse, cut, follower, OPS-4, most frequent, longest absent, place 41 ...) all LOST on Sets 1-12; '
               'group re-weighting gave +0.16 on Sets 13-24 (noise). Only a bigger list raises passes: about 85 numbers for 18+ a day.', N),
     table([('python3 tools/sup40_miss_study.py ...', 'Fair 4-fold SUPREME-40 scores of every round (cache sup40_oof.pkl).'),
            ('python3 tools/sup40_miss_analyse.py', 'Where misses sit, result types, gaps, per set, streaks, fill tests (holdout_sets/sup40_miss_study.md).'),
            ('python3 tools/sup40_calib_test.py', 'Group re-weight test learned on Sets 1-12, proved on 13-24 (holdout_sets/sup40_calib_test.md).')], W),
     Spacer(1, 8), Paragraph('14. MANGALPUSHPA - Mangal Day, Pushpa Day, Mangal Night (automatic, inside the one daily email)', H2),
     Paragraph('08 Dec 2026: mangalgames.com (29 charts; its Mangal charts are the same as dpboss) and jodichart.online (all 49 markets are dpboss copies - not read) were checked. '
               'Fair test (newest 150 results of each chart held out) on the 9 mangalgames-only markets + all 4 Mangal + all 3 Mahadevi charts: group 44.3% with 40 numbers (chance 40%). '
               'Best 3 = Mangal Day 52.0%, Pushpa Day 50.0%, Mangal Night 48.7%; chosen on the older 75 they held 45.8% on the newer 75. '
               'All Mahadevi charts were weak (38.7-42%). Honest level: about 45-48% per chart; no chart passes every day. '
               'In the email: each chart read fresh, last list marked PASS / miss, "Next 40 numbers - for <date>", live tally; title shows "MANGALPUSHPA N of M".', N),
     table([('python3 tools/sptd_mail.py DAY mp', 'Print the MANGALPUSHPA section by hand (reads the 3 charts, scores, next 40).'),
            ('python3 tools/mg_fetch.py', 'Download all mangalgames.com jodi charts into spl/charts/mg_*.txt.'),
            ('python3 tools/chart_pick_test.py 150 CHART ...', 'Fair best-of-best test for any charts (e.g. dp_mangal-day mg_pushpa-day); result spl/chart_pick_test.md.'),
            ('cat spl/mangalpushpa.json', 'The 3 charts\' current 40 numbers and the live PASS / miss log.')], W)]
S += [Spacer(1, 8), Paragraph('16. SHUBHODAYAM-MANGALAM - 15 Mangal charts, 40 numbers each (22 Dec 2026, own email nightly)', H2),
     Paragraph('15 mangalgames.com charts: Mangal Morning, Mangal Day, Mangal Night, Milan Morning, Madhyana, Subhodaya, Pushpa, Pushpa Day, Pushpa Night, Mangal Bazar, Bahubali, '
               'Triveni Morning, Triveni Day, Mahalaxmi, Sitara Bazar. Fair test with the newest 150 results of every chart held out (2,250 rounds, history cut before each): '
               'Team A 49.73% (1119 of 2250, z +9.4) v DEEP SUPREME-40 46.27%, MANGALPUSHPA model 44.93%, plain frequency 42.05%, chance 40%. So the list is Team A. '
               'Every night after the ALL LISTS email (and in bash day24.sh allmail) it reads the 15 charts once, checks that the newest result sits in the day\'s column, '
               'scores last time\'s list on the first result after it, and makes the next 40. Lucky Ank Starline is a single-digit chart, so no 40 list. Honest: about half the charts pass on an average day, never sure.', N),
     Paragraph('Added 22 Dec (later): every chart also gets OC 4x4 (OPEN 4 x CLOSE 4; fair test 19.29% v 16% chance, frequency grid 16.93%) and PANNA 12+12 '
               '(3 most common Mangal pannas for each OC digit, spl/mg_panna_freq.json frozen; open 9.83% / close 9.12% v 5.45%). The mail starts with the RESULT LIST of the '
               'day before: PASS / FAIL for the 40, OPEN digit, CLOSE digit, OC 4x4 jodi, OPEN panna and CLOSE panna, plus a live tally of each.', N),
     Paragraph('Added 23 Dec: STRONG OC 4x4 - the OPEN 4 x CLOSE 4 now comes from a model trained on the 15 Mangal charts themselves (tools/oc44mg.py), '
               'chosen on a validation window, then tested once on the newest 150 results of every chart: 25.20% v 19.38% for the 24-set model, plain digit grids 16.6-17.1%, chance 16%; '
               'charts the model never saw 24.13%; pannas with the new digits open 12.0% / close 10.2%. Live from the 24 Dec mail; refreshed monthly with the KK-OC4x4RGUN retrain. '
               'The result list now finds each result by its date position on the chart, so a late-filled or rewritten old cell cannot shift the scoring.', N),
     Paragraph('Booster search 23 Dec: same-day earlier charts, smaller / bigger boosting, tuning, recent-only and bagging all failed to hold up, so the model is unchanged. '
               'Each chart card carries a mark: STRONG (Madhyana, Mangal Day, Triveni Day, Subhodaya, Triveni Morning - 25%+ in both test halves), WEAK (Milan Morning, Mangal Bazar - near chance).', N),
     table([('python3 tools/shubho_mail.py LISTDAY [--dry]', 'Make + send the mail by hand (--dry = preview ~/.cache/shubho_preview.html, nothing saved).'),
            ('python3 tools/mg_panel.py SLUG ...', 'Read mangalgames panel charts (pannas) into spl/charts/mgp_SLUG.json.'),
            ('python3 tools/oc44mg.py train | check', 'Retrain the Mangal OC 4x4 model (tools/oc44mg_model.pkl) / show the next OPEN 4 x CLOSE 4 per chart.'),
            ('cat spl/shubho.json', 'Current 40s of the 15 charts + live PASS / miss log.'),
            ('spl/shubho_test.md', 'The fair test report (per chart, all methods).'),
            ("MAILS_OFF = {'g3', 'shubho'}", 'In tools/day24.py: switches this mail off.')], W)]
S += [Spacer(1, 8), Paragraph('17. STRONG / WEAK set marks (23 Dec 2026)', H2),
     Paragraph('Every set card in the MAIN, KK-OC4x4RGUN, KK-PANNA and ALL LISTS emails carries a mark from a fair test where the set was predicted by a model that never saw it, '
               'judged on its whole history and on each half. STRONG = both halves at or above the strong line (40: 47%, OC: 21%, panna: 9.5% a side); WEAK = near chance. '
               'DEEP 40 STRONG 02, 07, 10, WEAK 21; OC 4x4 STRONG 04, 10, 24, WEAK 05, 12, 19, 21, 23; PANNA STRONG 10, 16, 24; MANGALPUSHPA STRONG Mangal Day. '
               'Display only - the lists do not change. OC marks are the steadiest (older-half v newer-half rank +0.76), DEEP next (+0.53), PANNA weakest (+0.37).', N),
     table([('python3 tools/set_marks_study.py', 'Re-make the marks (spl/set_marks.json + spl/set_marks.md); the emails read them through tools/set_marks.py.')], W)]
S += [Spacer(1, 8), Paragraph('15. Check before every email + weekly schedule (15 Dec 2026)', H2),
     Paragraph('Every night before the emails: (1) each set\'s result = the chart cell after its history; (2) each next-day list\'s "after" = the chart\'s latest result and its length matches; '
               '(3) every site is read again - our latest 12 results must appear exactly once and the next cell must be the result; (4) ** is allowed only on the set\'s closed weekday or when the site shows **; '
               '(5) the last 3 days are re-checked for wrong ** too. A redirected site is used only if its data lines up. The report is saved in day24/verify/DAY.md. '
               'If a check fails and cannot be fixed from the site: no email, one HELD warning, retry hourly (02:00-23:00) while the laptop is on, one warning only.', N),
     table([('python3 -c "import sys;sys.path.insert(0,\'tools\');import day24 as D;print(*D.verify(\'DAY\',\'NEXT\')[1],sep=chr(10))"', 'Run the check by hand for DAY and the next day (read only; nothing is sent).'),
            ('cat day24/verify/DAY.md', 'The saved check report of DAY (✅ / ❌ per set).'),
            ('DAY24_FORCE=1 bash day24.sh sendnow DAY', 'Send even though the check failed - ONLY after you checked the sites yourself.'),
            ('7 days Mon-Sun (14)', '01 02 03 04 06 07 10 11 13 14 16 17 22 24'),
            ('6 days Mon-Sat (7)', '05 08 09 12 15 18 19'),
            ('5 days Mon-Fri (3)', '20 21 23'),
            ('Extra charts', 'Scored every night with Team A; a closed day = "no result (closed)"; record since 3 Dec in the final email.'),
            ('Maharani mid-day', 'Timer day24-maharani: 14:40-16:40 and 19:50-21:45 about every 30 min; the site is not read again once that set\'s email has gone. NEW 24 Dec 2026: if the jodi chart page is late, the check reads TODAY\'s row on the dpboss panel chart (same jodi as the jodi chart) - used only when both pannas + jodi are posted and the 12 results before it line up with ours.')], W)]

S += [Spacer(1, 8), Paragraph('18. 🪔 KUBER-INDRA-MAYA (26 Dec 2026)', H2),
     Paragraph('9 khatri555.com charts (Kuber, Indra, Maya - Morning, Day, Night), read from the site\'s own result API (the feed khatri555.com/charts shows). '
               'Fair test (spl/kim_test.md): newest 150 results of each Indra / Maya chart and 45 of each young Kuber chart held out, 1,035 rounds, page run before every round in isolated copies. '
               '40 numbers = SUPREME-40 from the page: 51.35% v chance 40% (Team A 47.2%, frequency 44.2%); won both halves and 7 of 9 charts. '
               'OC 4x4 = KK-OC4x4RGUN 24-set model 19.1% v 16% (the Mangal-trained model was only 15.3% here, so not used); PANNA 12+12 = KK-PANNA table, open 7.5% / close 7.1% v 5.45%. '
               'The mail starts with the PASS / FAIL result list of the day before and a live tally; it goes nightly right after SHUBHODAYAM-MANGALAM. Never sure hits.', N),
     table([('python3 tools/kim_mail.py LISTDAY [--dry]', 'Make + send the mail by hand (--dry = preview ~/.cache/kim_preview.html, nothing saved).'),
            ('cat spl/kim.json', 'Current lists of the 9 charts + live PASS / miss log.'),
            ('spl/kim_test.md', 'The fair test report (per chart, all methods); tools/kim/ = the test scripts.'),
            ("MAILS_OFF = {'g3', 'kim'}", 'In tools/day24.py: switches this mail off.')], W)]
SimpleDocTemplate(OUT, pagesize=A4, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36, title='DAY-24 Commands Guide').build(S)
print(OUT)
