#!/usr/bin/env python3
"""Download a user-provided Transfr share on a disposable runner, never execute it."""
import hashlib
import os
import pathlib
import zipfile
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

url = os.environ['TRANSFER_URL']
if not url.startswith('https://www.transfr.me/t/'):
    raise SystemExit('Unexpected transfer URL')
tmp = pathlib.Path(os.environ['RUNNER_TEMP'])
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=['--no-sandbox'])
    page = browser.new_page(accept_downloads=True)
    page.on('response', lambda r: print('RESPONSE:', r.status, urlsplit(r.url).hostname, r.request.resource_type) if r.request.resource_type in ('fetch','xhr','document') else None)
    page.on('requestfailed', lambda r: print('REQUEST_FAILED:', urlsplit(r.url).hostname, r.resource_type, r.failure))
    page.on('pageerror', lambda e: print('PAGE_ERROR:', str(e)[:300]))
    page.goto(url, wait_until='domcontentloaded', timeout=90000)
    page.wait_for_timeout(3000)
    # The link is a capability; do not print page URLs, headers, cookies, or HTML.
    for btn in page.get_by_role('button').all():
        try:
            print('BUTTON:', repr(btn.inner_text(timeout=1000)[:120]), 'visible=', btn.is_visible())
        except Exception:
            pass
    for name in ['Reject All', 'Accept All']:
        button=page.get_by_role('button', name=name, exact=True)
        if button.count() and button.first.is_visible():
            button.first.click(timeout=5000)
            break
    buttons = page.get_by_role('button', name='Download FamHawaii_Complete_TH2018.zip', exact=True)
    print('DOWNLOAD_BUTTONS:', buttons.count())
    button=next((b for b in buttons.all() if b.is_visible()), None)
    if button is None:
        raise RuntimeError('No visible Download button; site may require a different interaction')
    try:
        with page.expect_download(timeout=180000) as event:
            button.click(timeout=30000)
    except Exception as e:
        print('DOWNLOAD_EVENT_ERROR:', type(e).__name__)
        print('PAGE_TEXT_AFTER_CLICK:', ' '.join(page.locator('body').inner_text(timeout=5000).split())[-3000:])
        for item in page.get_by_role('button').all():
            print('BUTTON_AFTER:', repr(item.inner_text(timeout=1000)[:100]), 'aria=', item.get_attribute('aria-label'), 'title=', item.get_attribute('title'))
        raise
    download=event.value
    print('DOWNLOAD_FILENAME:', download.suggested_filename)
    path=tmp/'transfer-download.bin'
    download.save_as(str(path))
    browser.close()
print('BYTES:',path.stat().st_size)
hash_=hashlib.sha256()
with path.open('rb') as f:
    for b in iter(lambda:f.read(8*1024*1024),b''):
        hash_.update(b)
print('SHA256:', hash_.hexdigest())
print('ZIP:', zipfile.is_zipfile(path))
if zipfile.is_zipfile(path):
    with zipfile.ZipFile(path) as z:
        infos=z.infolist()
        print('ZIP_ENTRIES:',len(infos))
        print('ROOTS:', ', '.join(sorted({i.filename.split('/')[0] for i in infos})[:30]))
        for name in ['nksp.exe','standard.fnt','itemall.lod','famlauncher.exe']:
            matches=[i.filename for i in infos if i.filename.replace('\\','/').lower().endswith('/'+name) or i.filename.lower()==name]
            print(name, len(matches), ' | '.join(matches[:5]))
        print('COMPRESSED_ARCHIVES:', ' | '.join(f'{i.filename} ({i.file_size} bytes)' for i in infos if i.filename.lower().endswith(('.zip','.rar','.7z')) and i.filename.count('/')<3)[:2000])
        print('UNSAFE_PATHS:',sum(1 for i in infos if i.filename.startswith(('/', '\\')) or '..' in i.filename.replace('\\','/').split('/') or ':' in i.filename.split('/')[0]))
        from collections import Counter
        client=[i for i in infos if i.filename.replace('\\','/').lower().startswith('famhawaii_complete_th2018/client_game/') and not i.is_dir()]
        print('CLIENT_FILE_COUNT:',len(client), 'UNCOMPRESSED_BYTES:',sum(i.file_size for i in client))
        print('CLIENT_TOP_LEVEL:', ', '.join(f'{k}:{v}' for k,v in Counter(i.filename.replace('\\','/').split('/')[2] for i in client).most_common(35)))
        binfiles=[i.filename for i in client if i.filename.replace('\\','/').lower().startswith('famhawaii_complete_th2018/client_game/bin/') and len(i.filename.replace('\\','/').split('/')) == 4]
        print('CLIENT_BIN_FILES:', ' | '.join(binfiles)[:6500])
        print('CLIENT_CODE_FILES:', ' | '.join(i.filename for i in client if i.filename.lower().endswith(('.exe','.dll','.bat','.cmd','.ps1','.vbs','.js')))[:6500])
        print('ZIP_ENCRYPTED:',sum(bool(i.flag_bits & 1) for i in infos))
