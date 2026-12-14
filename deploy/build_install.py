#!/usr/bin/env python3
# สร้าง install.sh ใหม่หลังแก้ไฟล์:  python3 deploy/build_install.py
#  - ฝัง deploy/web/fh_web.py ล่าสุด
#  - ฝังทุกโฟลเดอร์ใน client_overlay/patches/ เป็นแพตช์ Launcher (ส่วน 7c)
#  - ฝัง thshop/03_shop_prices.sql (แก้ราคา t_catalog ทุกครั้งที่รัน)
import os, re, base64, subprocess
H = '/home/user'; P = f'{H}/deploy/install.sh'; s = open(P, encoding='utf8').read()
# 1) fh_web.py
web = open(f'{H}/deploy/web/fh_web.py', encoding='utf8').read().rstrip('\n')
s = re.sub(r"(cat > \"\$R/web/fh_web\.py\" <<'FH_WEB_PY'\n).*?(\nFH_WEB_PY\n)", lambda m: m.group(1) + web + m.group(2), s, count=1, flags=re.S)
# 2) client patches
base = f'{H}/client_overlay/patches'; out = []
for n in sorted(os.listdir(base)):
    z = f'/tmp/_p_{len(out)}.zip'
    if os.path.exists(z): os.remove(z)
    subprocess.check_call(['zip', '-q', '-X', '-r', z, '.'], cwd=f'{base}/{n}')
    out.append(f"emb_patch '{n}' <<'FH_PATCH_B64'\n{base64.encodebytes(open(z,'rb').read()).decode()}FH_PATCH_B64")
sec = open(f'{H}/deploy/client/section_patch.sh', encoding='utf8').read().replace('@@EMBED_PATCHES@@', '\n'.join(out))
block = '# >>> FH_CLIENT_PATCHES\n' + sec + '# <<< FH_CLIENT_PATCHES\n'
if '# >>> FH_CLIENT_PATCHES' in s:
    s = re.sub(r'# >>> FH_CLIENT_PATCHES\n.*?# <<< FH_CLIENT_PATCHES\n', lambda m: block, s, count=1, flags=re.S)
else:
    mark = '# =====================================================================================\nsay "8/9 Firewall'
    assert mark in s; s = s.replace(mark, block + mark, 1)
# 3) shop prices SQL
sql = open(f'{H}/thshop/03_shop_prices.sql', encoding='utf8').read().rstrip('\n')
pblock = ('# >>> FH_SHOP_PRICES\nif mariadb --default-character-set=utf8mb4 famhawaii_data <<\'FH_SQL_PRICES\'\n' + sql +
          '\nFH_SQL_PRICES\nthen echo "  ราคาร้านแคช (แก้ราคาผิด) OK"; else warn "แก้ราคาร้านแคชไม่สำเร็จ"; fi\n# <<< FH_SHOP_PRICES\n')
if '# >>> FH_SHOP_PRICES' in s:
    s = re.sub(r'# >>> FH_SHOP_PRICES\n.*?# <<< FH_SHOP_PRICES\n', lambda m: pblock, s, count=1, flags=re.S)
else:
    mark = 'chmod 600 "$ENV"\n\n# =====================================================================================\nsay "6/9'
    assert mark in s; s = s.replace(mark, pblock + mark, 1)
open(P, 'w', encoding='utf8').write(s)
print('install.sh', len(s.encode()), 'bytes;', len(out), 'client patch(es)')
