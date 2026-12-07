"""System-time stamp on every DAY-24 / SPL email (user 2026-12-05): subject starts with the laptop time and the
first line of the email body says when it was sent.  Use: s.send_message(__import__('mailtime').stamp(m))"""
import datetime, os, sys


def stamp(m):
    b = os.environ.get('DAY24_BUNDLE')                     # one-email mode (user 2026-12-07): save the part, do not send it
    if b:
        open(b, 'wb').write(m.as_bytes()); print('bundled:', m['Subject']); sys.exit(0)
    now = datetime.datetime.now().astimezone()
    short = f'{now:%H:%M} {now:%d %b}'
    full = f'Sent: {now:%A %d %b %Y, %H:%M:%S} ({now:%Z}, laptop system time)'
    subj = m['Subject'] or ''
    del m['Subject']; m['Subject'] = f'🕒 {short} | {subj}'
    for part in m.walk():
        if part.is_multipart() or part.get_content_disposition() == 'attachment': continue
        ct = part.get_content_type()
        if ct == 'text/plain':
            part.set_content(full + '\n\n' + part.get_content())
        elif ct == 'text/html':
            part.set_content(f'<div style="font-family:Arial,sans-serif;font-size:12px;color:#555;margin-bottom:8px">🕒 {full}</div>'
                             + part.get_content(), subtype='html')
    return m
