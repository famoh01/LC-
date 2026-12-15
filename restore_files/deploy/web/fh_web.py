#!/usr/bin/env python3
# =====================================================================================
#  Fam Hawaii — หน้าเว็บสมัครไอดี + หน้าแอดมิน (ใช้ผ่านมือถือได้)
#    /            สมัครไอดี (กันบอทด้วยโจทย์บวกเลข + ช่องดักบอท + จำกัดจำนวนต่อ IP)
#    /admin       แอดมิน: ดูคนออนไลน์, ค้นหาไอดี, เติมแคช, แบน/ปลดแบน, เปลี่ยนรหัส, ประวัติแคช
#  ใช้แค่ Python มาตรฐาน + คำสั่ง mysql (เหมือน Billing/fh_billing.py) ไม่ต้องติดตั้งอะไรเพิ่ม
#  ค่าตั้งอ่านจาก config/famhawaii.env:
#    FH_WEB_PORT (8090, ฟังเฉพาะ 127.0.0.1 — nginx พอร์ต 80 ส่งต่อมา)
#    FH_WEB_SECRET (สุ่มให้ตอนติดตั้ง), FH_WEB_ADMIN_PASS (รหัสแอดมิน), FH_WEB_REG_PER_IP (3)
#  แบนไอดี = ตั้ง bg_user.a_gametype='BN' (LoginServer รับเฉพาะ 'LC' จึงล็อกอินไม่ได้) ปลดแบน = 'LC'
# =====================================================================================
import os, re, sys, hmac, hashlib, html, time, secrets, subprocess, threading, ipaddress, base64, datetime
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse, quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENVF = os.environ.get('FH_ENV', os.path.join(ROOT, 'config', 'famhawaii.env'))
ENV = {}
for line in open(ENVF, encoding='utf-8'):
    line = line.strip()
    if line and not line.startswith('#') and '=' in line:
        k, v = line.split('=', 1); ENV[k.strip()] = v.strip().strip('"')
DBH = ENV.get('FH_DB_HOST', '127.0.0.1'); DBU = ENV['FH_DB_USER']; DBP = ENV['FH_DB_PASSWORD']
AUTH = ENV.get('FH_DB_AUTH', 'famhawaii_auth'); CHAR = ENV.get('FH_DB_CHAR', 'famhawaii_db')
PORT = int(ENV.get('FH_WEB_PORT', '8090')); BIND = ENV.get('FH_WEB_BIND', '127.0.0.1')
SECRET = (ENV.get('FH_WEB_SECRET') or '').encode()
ADMIN_PASS = ENV.get('FH_WEB_ADMIN_PASS', '')
PER_IP = int(ENV.get('FH_WEB_REG_PER_IP', '3'))
NCH = int(re.sub(r'\D', '', ENV.get('FH_CHANNELS', '4')) or 4)
GPORT = int(ENV.get('FH_GAME_PORT', '4101'))
START_CASH = int(ENV.get('FH_START_CASH', '0') or 0)
NAME = ENV.get('FH_SERVER_NAME', 'Fam Hawaii')
if len(SECRET) < 16 or len(ADMIN_PASS) < 8:
    sys.exit('ต้องตั้ง FH_WEB_SECRET (>=16 ตัว) และ FH_WEB_ADMIN_PASS (>=8 ตัว) ใน config/famhawaii.env')

RE_ID = re.compile(r'^[A-Za-z0-9_]{4,16}$')
RE_PW = re.compile(r'^[A-Za-z0-9_.!@#$%^&*+=-]{6,16}$')     # ไม่มี ' " \ และช่องว่าง
RE_CID = re.compile(r'^[0-9]{7}$')
BANNED_WORDS = ('gm', 'admin', 'test', 'system')
DBLOCK = threading.Lock()

# ----------------------------------------------------------------------------- DB
def sql(q, db=AUTH):
    with DBLOCK:
        r = subprocess.run(['mysql', '-h', DBH, '-u', DBU, '-N', '-B', '--default-character-set=utf8mb4', db],
                           input=q.encode('utf-8'), env=dict(os.environ, MYSQL_PWD=DBP), capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode('utf-8', 'replace').strip()[:300])
    out = r.stdout.decode('utf-8', 'replace')
    return [l.split('\t') for l in out.splitlines() if l]

def init_db():
    sql("CREATE TABLE IF NOT EXISTS fh_cash (a_user_index INT UNSIGNED NOT NULL PRIMARY KEY,"
        " a_idname VARCHAR(64) NOT NULL DEFAULT '', a_cash INT NOT NULL DEFAULT 0,"
        " a_updated TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP, KEY(a_idname))")
    sql("CREATE TABLE IF NOT EXISTS fh_cash_log (a_index INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,"
        " a_user_index INT UNSIGNED NOT NULL, a_change INT NOT NULL, a_balance INT NOT NULL,"
        " a_reason VARCHAR(255) NOT NULL DEFAULT '', a_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP)")
    sql("CREATE TABLE IF NOT EXISTS fh_web_reg (a_index INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,"
        " a_ip VARCHAR(45) NOT NULL, a_idname VARCHAR(64) NOT NULL, a_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,"
        " KEY(a_ip, a_date))")
    sql("CREATE TABLE IF NOT EXISTS fh_admin_log (a_index INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,"
        " a_ip VARCHAR(45) NOT NULL, a_action VARCHAR(255) NOT NULL, a_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP)")

def user_index(idn):
    r = sql(f"SELECT a_index FROM bg_user WHERE a_idname='{idn}'")
    return int(r[0][0]) if r else None

def admin_log(ip, action):
    a = re.sub(r"[^A-Za-z0-9_ .:=+\-]", '', action)[:250]
    sql(f"INSERT INTO fh_admin_log (a_ip,a_action) VALUES ('{ip}','{a}')")

# ----------------------------------------------------------------------------- online
def online():
    res = []
    for k in range(1, NCH + 1):
        port = GPORT + (k - 1) * 10
        pidf = os.path.join(ROOT, 'run', 'GameServer.pid' if k == 1 else 'GameServer_ch%d.pid' % k)
        alive = False
        try:
            os.kill(int(open(pidf).read().strip()), 0); alive = True
        except Exception:
            pass
        n = 0
        if alive:
            try:
                o = subprocess.run(['ss', '-Htn', 'state', 'established', '( sport = :%d )' % port],
                                   capture_output=True, text=True, timeout=5).stdout
                n = sum(1 for l in o.splitlines() if l.split() and not re.search(r'(^|\s)(\[::ffff:)?127\.', l.split()[-1]))
            except Exception:
                pass
        res.append((k, port, alive, n))
    return res

# ----------------------------------------------------------------------------- security helpers
def sign(s): return hmac.new(SECRET, s.encode(), hashlib.sha256).hexdigest()[:32]
USED = {}; USED_LOCK = threading.Lock()
def captcha_new():
    a, b = secrets.randbelow(9) + 1, secrets.randbelow(9) + 1
    exp = int(time.time()) + 600; nonce = secrets.token_hex(6)
    raw = f'{a+b}|{exp}|{nonce}'
    return a, b, base64.urlsafe_b64encode(raw.encode()).decode() + '.' + sign('cap' + raw)
def captcha_ok(tok, ans):
    try:
        b64, sig = tok.split('.', 1); raw = base64.urlsafe_b64decode(b64.encode()).decode()
        if not hmac.compare_digest(sig, sign('cap' + raw)): return False
        val, exp, nonce = raw.split('|'); now = time.time()
        if int(exp) < now or ans.strip() != val: return False
        with USED_LOCK:
            for k in [k for k, v in USED.items() if v < now]: del USED[k]
            if nonce in USED: return False
            USED[nonce] = int(exp)
        return True
    except Exception:
        return False

SESS_H = 8 * 3600
def sess_new():
    exp = str(int(time.time()) + SESS_H); sid = secrets.token_hex(8)
    return f'{exp}.{sid}.' + sign('adm' + exp + sid)
def sess_ok(c):
    try:
        exp, sid, sig = c.split('.')
        return int(exp) > time.time() and hmac.compare_digest(sig, sign('adm' + exp + sid))
    except Exception:
        return False
def csrf(c): return sign('csrf' + c)

FAILS = {}; FAIL_LOCK = threading.Lock()
def login_blocked(ip):
    with FAIL_LOCK:
        t = [x for x in FAILS.get(ip, []) if x > time.time() - 900]; FAILS[ip] = t
        return len(t) >= 5
def login_fail(ip):
    with FAIL_LOCK: FAILS.setdefault(ip, []).append(time.time())

E = html.escape
CSS = """
*{box-sizing:border-box}body{margin:0;font-family:'Noto Sans Thai',Tahoma,sans-serif;background:#16141d;color:#eee}
.w{max-width:760px;margin:0 auto;padding:16px}h1{color:#ffd65a;font-size:24px;margin:8px 0 16px}h2{color:#ffd65a;font-size:18px;margin:18px 0 8px}
.c{background:#221f2c;border:1px solid #3a3550;border-radius:12px;padding:16px;margin-bottom:14px}
label{display:block;margin:10px 0 4px;color:#cfc8e8}input,select{width:100%;padding:12px;border-radius:8px;border:1px solid #4a4466;background:#15131c;color:#fff;font-size:16px}
button,.b{display:inline-block;margin-top:14px;padding:12px 18px;border:0;border-radius:8px;background:#ffb52e;color:#222;font-weight:bold;font-size:16px;text-decoration:none;cursor:pointer}
.b2{background:#4a4466;color:#fff}.bad{background:#e0554f;color:#fff}.ok{color:#7ee08a}.er{color:#ff7a7a}.mu{color:#9a94b4;font-size:14px}
table{width:100%;border-collapse:collapse;font-size:15px}td,th{padding:8px;border-bottom:1px solid #3a3550;text-align:left}
.g{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}.s{background:#15131c;border-radius:10px;padding:12px}.s b{font-size:22px;color:#ffd65a;display:block}
.hp{position:absolute;left:-9999px}nav a{color:#ffd65a;margin-right:14px}form.in{display:inline}form.in button{margin-top:4px;padding:8px 12px;font-size:14px}
"""
def page(title, body, admin=False):
    nav = ('<nav><a href="/admin">หน้าหลัก</a><a href="/admin/accounts">ไอดี</a><a href="/admin/log">ประวัติแคช</a>'
           '<a href="/admin/logout">ออก</a></nav>') if admin else ''
    return (f'<!doctype html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{E(title)} - {E(NAME)}</title><style>{CSS}</style></head><body><div class="w">{nav}<h1>{E(title)}</h1>{body}'
            f'<p class="mu">{E(NAME)} • LastChaos</p></div></body></html>')

# ----------------------------------------------------------------------------- pages
def reg_form(msg='', ok=False, vals=None):
    vals = vals or {}
    a, b, tok = captcha_new()
    m = f'<p class="{"ok" if ok else "er"}">{msg}</p>' if msg else ''
    return page('สมัครไอดี', f'''{m}<div class="c"><form method="post" action="/register" autocomplete="off">
<label>ไอดี (ภาษาอังกฤษ/ตัวเลข/_ 4-16 ตัว)</label><input name="id" maxlength="16" required value="{E(vals.get('id',''))}">
<label>รหัสผ่าน (6-16 ตัว)</label><input name="pw" type="password" maxlength="16" required>
<label>ยืนยันรหัสผ่าน</label><input name="pw2" type="password" maxlength="16" required>
<label>รหัสลับ 7 หลัก (ใช้ตอนลบตัวละคร / ลืมรหัสคลัง — จดไว้ให้ดี)</label><input name="cid" inputmode="numeric" maxlength="7" required value="{E(vals.get('cid',''))}">
<label>กันบอท: {a} + {b} เท่ากับเท่าไร</label><input name="cap" inputmode="numeric" maxlength="3" required>
<input type="hidden" name="tok" value="{E(tok)}"><input class="hp" name="website" tabindex="-1" autocomplete="off">
<button>สมัครไอดี</button></form></div>
<div class="c mu">ห้ามใช้รหัสเดียวกับเฟซบุ๊ก/อีเมล • 1 เครื่องสมัครได้ {PER_IP} ไอดีต่อวัน • ไอดีห้ามมีคำว่า GM/admin</div>''')

def do_register(f, ip):
    idn, pw, pw2, cid = f.get('id', ''), f.get('pw', ''), f.get('pw2', ''), f.get('cid', '')
    vals = {'id': idn, 'cid': cid}
    if f.get('website'): return reg_form('สมัครไม่สำเร็จ', vals=vals)
    if not captcha_ok(f.get('tok', ''), f.get('cap', '')): return reg_form('ตอบโจทย์กันบอทผิด หรือหมดเวลา ลองใหม่', vals=vals)
    if not RE_ID.match(idn): return reg_form('ไอดีต้องเป็นภาษาอังกฤษ ตัวเลข หรือ _ ยาว 4-16 ตัว', vals=vals)
    if any(w in idn.lower() for w in BANNED_WORDS): return reg_form('ไอดีนี้ใช้ไม่ได้ (ห้ามมีคำว่า GM / admin / test)', vals=vals)
    if not RE_PW.match(pw): return reg_form('รหัสผ่านต้องยาว 6-16 ตัว ใช้ A-Z a-z 0-9 และ _ . ! @ # $ % ^ & * + = - ได้', vals=vals)
    if pw != pw2: return reg_form('รหัสผ่านทั้งสองช่องไม่ตรงกัน', vals=vals)
    if pw.lower() == idn.lower(): return reg_form('รหัสผ่านห้ามเหมือนไอดี', vals=vals)
    if not RE_CID.match(cid): return reg_form('รหัสลับต้องเป็นตัวเลข 7 หลัก', vals=vals)
    try:
        n = int(sql(f"SELECT COUNT(*) FROM fh_web_reg WHERE a_ip='{ip}' AND a_date > NOW() - INTERVAL 1 DAY")[0][0])
        if n >= PER_IP: return reg_form(f'วันนี้เครื่องนี้สมัครครบ {PER_IP} ไอดีแล้ว พรุ่งนี้ค่อยสมัครใหม่', vals=vals)
        if user_index(idn) is not None or sql(f"SELECT 1 FROM bg_user WHERE LOWER(a_idname)=LOWER('{idn}')"):
            return reg_form('ไอดีนี้มีคนใช้แล้ว', vals=vals)
        sql("INSERT INTO bg_user (a_idname,a_passwd,a_gametype,a_specialsw,a_special,a_stash_password,a_cid)"
            f" VALUES ('{idn}','{pw}','LC',0,0,'{cid}','{cid}')")
        sql(f"INSERT INTO fh_web_reg (a_ip,a_idname) VALUES ('{ip}','{idn}')")
    except Exception as e:
        print('register error', e, flush=True)
        if 'Duplicate' in str(e): return reg_form('ไอดีนี้มีคนใช้แล้ว', vals=vals)
        return reg_form('ระบบขัดข้อง ลองใหม่อีกครั้ง', vals=vals)
    gift = f' รับแคชเริ่มต้น {START_CASH:,} แคช เมื่อเปิดร้านแคชครั้งแรก' if START_CASH > 0 else ''
    return reg_form(f'✅ สมัครสำเร็จ! ไอดี <b>{E(idn)}</b> เข้าเกมได้เลย{gift}', ok=True)

def admin_login(msg=''):
    m = f'<p class="er">{msg}</p>' if msg else ''
    return page('แอดมิน', f'''{m}<div class="c"><form method="post" action="/admin/login">
<label>รหัสแอดมิน</label><input name="pw" type="password" required autofocus><button>เข้าสู่ระบบ</button></form></div>''')

def admin_home(tok, msg=''):
    on = online(); tot = sum(x[3] for x in on)
    rows = ''.join(f'<tr><td>คริส-{k}</td><td>{p}</td><td>{"<span class=ok>เปิด</span>" if a else "<span class=er>ปิด</span>"}</td><td><b>{n}</b> คน</td></tr>' for k, p, a, n in on)
    try:
        acc = sql("SELECT COUNT(*), SUM(a_regdate >= CURDATE()), SUM(a_gametype<>'LC') FROM bg_user")[0]
        cash = sql("SELECT IFNULL(SUM(a_cash),0) FROM fh_cash")[0][0]
        spent = sql("SELECT IFNULL(-SUM(a_change),0), COUNT(*) FROM fh_cash_log WHERE a_change<0 AND a_date > NOW() - INTERVAL 1 DAY")[0]
    except Exception as e:
        acc, cash, spent = ['?', '?', '?'], '?', ['?', '?']; msg = msg or f'อ่านฐานข้อมูลไม่ได้: {E(str(e))}'
    m = f'<p class="ok">{msg}</p>' if msg else ''
    return page('แอดมิน', f'''{m}<div class="g">
<div class="s">ออนไลน์ตอนนี้<b>{tot} คน</b></div><div class="s">ไอดีทั้งหมด<b>{E(str(acc[0]))}</b></div>
<div class="s">สมัครวันนี้<b>{E(str(acc[1] or 0))}</b></div><div class="s">ถูกแบน<b>{E(str(acc[2] or 0))}</b></div>
<div class="s">แคชคงเหลือรวม<b>{E(str(cash))}</b></div><div class="s">ซื้อของ 24 ชม.<b>{E(str(spent[1]))} ครั้ง</b><span class="mu">{E(str(spent[0]))} แคช</span></div></div>
<h2>ห้อง</h2><div class="c"><table><tr><th>ห้อง</th><th>พอร์ต</th><th>สถานะ</th><th>คน</th></tr>{rows}</table></div>
<h2>ค้นหาไอดี</h2><div class="c"><form action="/admin/accounts"><input name="q" placeholder="พิมพ์ไอดี"><button>ค้นหา</button></form></div>''', admin=True)

def admin_accounts(tok, q='', msg='', err=False):
    qq = q if re.match(r'^[A-Za-z0-9_]{0,16}$', q) else ''
    where = f"WHERE u.a_idname LIKE '%{qq}%'" if qq else ''
    try:
        rows = sql("SELECT u.a_idname, u.a_gametype, DATE_FORMAT(u.a_regdate,'%Y-%m-%d %H:%i'), IFNULL(c.a_cash,0) FROM bg_user u"
                   f" LEFT JOIN fh_cash c ON c.a_user_index=u.a_index {where} ORDER BY u.a_index DESC LIMIT 50")
    except Exception as e:
        rows = []; msg = f'อ่านฐานข้อมูลไม่ได้: {E(str(e))}'; err = True
    cs = csrf(tok)
    def acts(idn, gt):
        b = (f'<form class="in" method="post" action="/admin/unban"><input type="hidden" name="csrf" value="{cs}"><input type="hidden" name="id" value="{E(idn)}"><button class="b2">ปลดแบน</button></form>'
             if gt != 'LC' else
             f'<form class="in" method="post" action="/admin/ban" onsubmit="return confirm(\'แบน {E(idn)} ?\')"><input type="hidden" name="csrf" value="{cs}"><input type="hidden" name="id" value="{E(idn)}"><button class="bad">แบน</button></form>')
        return b
    tr = ''.join(f'<tr><td><b>{E(r[0])}</b><br><span class="mu">{E(r[2])}</span></td><td>{E(r[3])}</td>'
                 f'<td>{"<span class=ok>ปกติ</span>" if r[1]=="LC" else "<span class=er>แบน</span>"}</td><td>{acts(r[0], r[1])}</td></tr>' for r in rows)
    m = f'<p class="{"er" if err else "ok"}">{msg}</p>' if msg else ''
    return page('ไอดี', f'''{m}<div class="c"><form action="/admin/accounts"><input name="q" value="{E(qq)}" placeholder="พิมพ์ไอดี (เว้นว่าง = 50 ไอดีล่าสุด)"><button>ค้นหา</button></form></div>
<div class="c"><table><tr><th>ไอดี</th><th>แคช</th><th>สถานะ</th><th></th></tr>{tr or '<tr><td colspan=4 class=mu>ไม่พบ</td></tr>'}</table></div>
<h2>เติม/หักแคช</h2><div class="c"><form method="post" action="/admin/cash"><input type="hidden" name="csrf" value="{cs}">
<label>ไอดี</label><input name="id" value="{E(qq)}" required><label>จำนวน (ใส่ติดลบเพื่อหัก)</label><input name="amt" inputmode="numeric" required>
<label>หมายเหตุ (เช่น โอนเงิน 100 บาท)</label><input name="note" maxlength="60"><button>บันทึก</button></form></div>
<h2>เปลี่ยนรหัสผ่านให้ผู้เล่น</h2><div class="c"><form method="post" action="/admin/passwd"><input type="hidden" name="csrf" value="{cs}">
<label>ไอดี</label><input name="id" required><label>รหัสใหม่ (6-16 ตัว)</label><input name="pw" required><button class="b2">เปลี่ยนรหัส</button></form></div>''', admin=True)

def admin_cashlog(tok):
    try:
        rows = sql("SELECT DATE_FORMAT(l.a_date,'%m-%d %H:%i'), IFNULL(u.a_idname, l.a_user_index), l.a_change, l.a_balance, l.a_reason"
                   " FROM fh_cash_log l LEFT JOIN bg_user u ON u.a_index=l.a_user_index ORDER BY l.a_index DESC LIMIT 100")
    except Exception as e:
        rows = []
    tr = ''.join(f'<tr><td class="mu">{E(r[0])}</td><td>{E(r[1])}</td><td class="{"ok" if int(r[2])>0 else "er"}">{int(r[2]):+,}</td><td>{int(r[3]):,}</td><td class="mu">{E(r[4][:40])}</td></tr>' for r in rows)
    return page('ประวัติแคช (100 รายการล่าสุด)', f'<div class="c"><table><tr><th>เวลา</th><th>ไอดี</th><th>เปลี่ยน</th><th>คงเหลือ</th><th>รายการ</th></tr>{tr or "<tr><td colspan=5 class=mu>ยังไม่มี</td></tr>"}</table></div>', admin=True)

def do_cash(f, ip):
    idn, amt = f.get('id', ''), f.get('amt', '').replace(',', '').strip()
    note = re.sub(r"[^0-9A-Za-z\u0e00-\u0e7f _.:\-]", '', f.get('note', ''))[:60]
    if not RE_ID.match(idn) and not re.match(r'^[A-Za-z0-9_]{3,20}$', idn): return False, 'ไอดีไม่ถูกต้อง'
    if not re.match(r'^-?[0-9]{1,9}$', amt) or int(amt) == 0: return False, 'จำนวนต้องเป็นตัวเลข (ไม่ใช่ 0)'
    u = user_index(idn)
    if u is None: return False, f'ไม่พบไอดี {E(idn)}'
    a = int(amt); reason = ('admin web ' + note).replace("'", '')
    sql(f"INSERT INTO fh_cash (a_user_index,a_idname,a_cash) VALUES ({u},'{idn}',GREATEST({START_CASH}+({a}),0))"
        f" ON DUPLICATE KEY UPDATE a_cash=GREATEST(a_cash+({a}),0);"
        f" INSERT INTO fh_cash_log (a_user_index,a_change,a_balance,a_reason) SELECT {u},{a},a_cash,'{reason}' FROM fh_cash WHERE a_user_index={u}")
    bal = sql(f"SELECT a_cash FROM fh_cash WHERE a_user_index={u}")[0][0]
    admin_log(ip, f'cash {idn} {a:+d}')
    return True, f'{E(idn)} {a:+,} แคช → คงเหลือ {int(bal):,} (ในเกมให้ปิด-เปิดร้านใหม่)'

def do_ban(f, ip, ban):
    idn = f.get('id', '')
    if not re.match(r'^[A-Za-z0-9_]{3,20}$', idn): return False, 'ไอดีไม่ถูกต้อง'
    if user_index(idn) is None: return False, f'ไม่พบไอดี {E(idn)}'
    sql(f"UPDATE bg_user SET a_gametype='{'BN' if ban else 'LC'}' WHERE a_idname='{idn}'")
    admin_log(ip, f'{"ban" if ban else "unban"} {idn}')
    return True, (f'แบน {E(idn)} แล้ว (ล็อกอินไม่ได้ ถ้าออนไลน์อยู่จะเล่นได้จนกว่าจะออก)' if ban else f'ปลดแบน {E(idn)} แล้ว')

def do_passwd(f, ip):
    idn, pw = f.get('id', ''), f.get('pw', '')
    if not re.match(r'^[A-Za-z0-9_]{3,20}$', idn): return False, 'ไอดีไม่ถูกต้อง'
    if not RE_PW.match(pw): return False, 'รหัสใหม่ต้องยาว 6-16 ตัว (ไม่มีช่องว่าง/เครื่องหมายคำพูด)'
    if user_index(idn) is None: return False, f'ไม่พบไอดี {E(idn)}'
    sql(f"UPDATE bg_user SET a_passwd='{pw}' WHERE a_idname='{idn}'")
    admin_log(ip, f'passwd {idn}')
    return True, f'เปลี่ยนรหัสของ {E(idn)} แล้ว'

# ----------------------------------------------------------------------------- HTTP
class H(BaseHTTPRequestHandler):
    server_version = 'FH'; sys_version = ''
    def log_message(self, fmt, *a): print('%s %s' % (self.ip(), fmt % a), flush=True)
    def ip(self):
        ip = self.client_address[0]
        if ip in ('127.0.0.1', '::1'):
            ip = (self.headers.get('X-Real-IP') or ip).strip()
        try: return str(ipaddress.ip_address(ip))
        except ValueError: return '0.0.0.0'
    def cookie(self):
        for part in (self.headers.get('Cookie') or '').split(';'):
            k, _, v = part.strip().partition('=')
            if k == 'fhs': return v
        return ''
    def send(self, body, code=200, headers=None):
        b = body.encode('utf-8'); self.send_response(code)
        self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(b)))
        self.send_header('X-Frame-Options', 'DENY'); self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer'); self.send_header('Cache-Control', 'no-store')
        for k, v in (headers or {}).items(): self.send_header(k, v)
        self.end_headers(); self.wfile.write(b)
    def redirect(self, to, headers=None):
        self.send_response(303); self.send_header('Location', to); self.send_header('Content-Length', '0')
        for k, v in (headers or {}).items(): self.send_header(k, v)
        self.end_headers()
    def form(self):
        n = int(self.headers.get('Content-Length') or 0)
        if n > 4096: return {}
        d = parse_qs(self.rfile.read(n).decode('utf-8', 'replace'))
        return {k: v[0] for k, v in d.items()}
    def do_GET(self):
        u = urlparse(self.path); p = u.path; qs = {k: v[0] for k, v in parse_qs(u.query).items()}
        try:
            if p in ('/', '/register'): return self.send(reg_form())
            if p == '/healthz': return self.send('ok')
            if p.startswith('/admin'):
                c = self.cookie()
                if p == '/admin/logout': return self.redirect('/admin', {'Set-Cookie': 'fhs=; Max-Age=0; Path=/admin; HttpOnly; SameSite=Strict'})
                if not sess_ok(c): return self.send(admin_login())
                if p == '/admin': return self.send(admin_home(c, E(qs.get('m', '')[:200])))
                if p == '/admin/accounts': return self.send(admin_accounts(c, qs.get('q', ''), E(qs.get('m', '')[:200]), qs.get('e') == '1'))
                if p == '/admin/log': return self.send(admin_cashlog(c))
            self.send(page('ไม่พบหน้านี้', '<a class="b" href="/">กลับหน้าสมัคร</a>'), 404)
        except Exception as e:
            print('GET error', e, flush=True); self.send(page('ระบบขัดข้อง', '<p class="er">ลองใหม่อีกครั้ง</p>'), 500)
    def do_POST(self):
        p = urlparse(self.path).path; f = self.form(); ip = self.ip()
        try:
            if p == '/register': return self.send(do_register(f, ip))
            if p == '/admin/login':
                if login_blocked(ip): return self.send(admin_login('ใส่รหัสผิดหลายครั้ง รอ 15 นาที'))
                if hmac.compare_digest(f.get('pw', '').encode(), ADMIN_PASS.encode()):
                    s = sess_new(); admin_log(ip, 'login')
                    return self.redirect('/admin', {'Set-Cookie': f'fhs={s}; Max-Age={SESS_H}; Path=/admin; HttpOnly; SameSite=Strict'})
                login_fail(ip); return self.send(admin_login('รหัสไม่ถูกต้อง'))
            c = self.cookie()
            if not sess_ok(c): return self.redirect('/admin')
            if not hmac.compare_digest(f.get('csrf', ''), csrf(c)): return self.send(page('หมดเวลา', '<a class="b" href="/admin">กลับ</a>'), 403)
            fn = {'/admin/cash': lambda: do_cash(f, ip), '/admin/ban': lambda: do_ban(f, ip, True),
                  '/admin/unban': lambda: do_ban(f, ip, False), '/admin/passwd': lambda: do_passwd(f, ip)}.get(p)
            if not fn: return self.send(page('ไม่พบหน้านี้', ''), 404)
            ok, msg = fn()
            q = f.get('id', '') if re.match(r'^[A-Za-z0-9_]{1,20}$', f.get('id', '')) else ''
            return self.redirect(f'/admin/accounts?q={quote(q)}&m={quote(re.sub("<[^>]+>", "", html.unescape(msg)))}' + ('' if ok else '&e=1'))
        except Exception as e:
            print('POST error', e, flush=True); self.send(page('ระบบขัดข้อง', f'<p class="er">{E(str(e))[:200]}</p>'), 500)

if __name__ == '__main__':
    for _ in range(30):
        try: init_db(); break
        except Exception as e: print('waiting for MariaDB:', e, flush=True); time.sleep(2)
    srv = ThreadingHTTPServer((BIND, PORT), H)
    print(f'Fam Hawaii web on {BIND}:{PORT}', flush=True)
    srv.serve_forever()
