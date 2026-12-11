#!/usr/bin/env python3
"""Download ONE named item from a user-provided Transfr share on a disposable runner.

Usage: TRANSFER_URL=... TRANSFER_ITEM=Name.zip OUT_PATH=/tmp/x.zip python3 tools/download_transfr_item.py
Never executes the downloaded content.
"""
import hashlib
import os
import pathlib
import zipfile
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

url = os.environ['TRANSFER_URL']
item = os.environ['TRANSFER_ITEM']
out = pathlib.Path(os.environ['OUT_PATH'])

if not url.startswith('https://www.transfr.me/t/'):
    raise SystemExit('Unexpected transfer URL')

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=['--no-sandbox'])
    page = browser.new_page(accept_downloads=True)
    page.goto(url, wait_until='domcontentloaded', timeout=90000)
    page.wait_for_timeout(3000)
    for name in ['Reject All', 'Accept All']:
        button = page.get_by_role('button', name=name, exact=True)
        if button.count() and button.first.is_visible():
            button.first.click(timeout=5000)
            break
    buttons = page.get_by_role('button', name=f'Download {item}', exact=True)
    print('DOWNLOAD_BUTTONS:', buttons.count())
    button = next((b for b in buttons.all() if b.is_visible()), None)
    if button is None:
        print('BUTTONS:',
              ' | '.join(repr(b.inner_text(timeout=1000)[:60]) for b in page.get_by_role('button').all()))
        raise RuntimeError(f'No visible download button for {item!r}')
    with page.expect_download(timeout=900000) as event:
        button.click(timeout=30000)
    download = event.value
    print('DOWNLOAD_FILENAME:', download.suggested_filename)
    download.save_as(str(out))
    browser.close()

print('BYTES:', out.stat().st_size)
digest = hashlib.sha256()
with out.open('rb') as handle:
    for chunk in iter(lambda: handle.read(8 * 1024 * 1024), b''):
        digest.update(chunk)
print('SHA256:', digest.hexdigest())
print('ZIP:', zipfile.is_zipfile(out))
if zipfile.is_zipfile(out):
    with zipfile.ZipFile(out) as archive:
        infos = archive.infolist()
        print('ZIP_ENTRIES:', len(infos))
        roots = {}
        for info in infos:
            roots.setdefault(info.filename.replace('\\', '/').split('/')[0], 0)
            roots[info.filename.replace('\\', '/').split('/')[0]] += 1
        print('ROOTS:', ', '.join(f'{k}:{v}' for k, v in sorted(roots.items())[:40]))
        wanted = ('nksp.exe', 'engine.dll', 'cwebpage.dll', 'ps.dat')
        for name in wanted:
            matches = [i.filename for i in infos
                       if i.filename.replace('\\', '/').lower().endswith('/' + name)
                       or i.filename.lower() == name]
            print(name, len(matches), ' | '.join(matches[:5]))
        print('ALL_FILES:',
              ' | '.join(i.filename for i in infos if not i.is_dir())[:8000])
