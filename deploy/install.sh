#!/usr/bin/env bash
# =====================================================================================
#  Fam Hawaii (LastChaos TH2018 "คริส") — ติดตั้งเซิร์ฟเวอร์ครบในคำสั่งเดียว
#  ใช้กับ Ubuntu 24.04 (VPS 4 คอร์ / แรม 8GB / SSD 80GB)
#
#  วิธีใช้ (บนเครื่องเช่า):
#     sudo bash install.sh                      # IP = auto, 4 ห้อง, แคชเริ่มต้น 0
#     sudo bash install.sh --ip 103.1.2.3 --channels 4 --start-cash 1000
#
#  สิ่งที่ทำให้อัตโนมัติ:
#   1) ติดตั้งโปรแกรมที่ต้องใช้ + แก้ libjsoncpp.so.26 (symlink จาก .so.25 ถ้าจำเป็น)
#   2) โหลดไฟล์จาก Google Drive (โฟลเดอร์ LC2018) แล้วประกอบเซิร์ฟตามลำดับที่ถูกต้อง
#   3) ตั้ง MariaDB (bind 127.0.0.1) + สร้างฐานข้อมูล (ครั้งแรกเท่านั้น ไม่ลบข้อมูลซ้ำ)
#   4) ตั้ง IP / จำนวนห้อง / แคชเริ่มต้น + ใส่แสง GM (ฉายา 95 = Item_support_YEL)
#   5) เซิร์ฟแพตช์ของ Launcher (nginx port 8080)
#   6) firewall เปิดเฉพาะพอร์ตที่จำเป็น
#   7) systemd: เซิร์ฟเปิดเองเมื่อเครื่องรีสตาร์ต
#   8) สำรองฐานข้อมูลทุกวันตี 4 เก็บ 7 วัน (+ คำสั่งกู้คืน)
#
#  ถ้าโหลดจาก Drive ไม่ได้ (ไฟล์ไม่ได้เปิดแชร์): อัปโหลด zip ทั้งหมดไปไว้ที่ /opt/famhawaii/dl/
#  โดยใช้ชื่อเดียวกับใน Drive (1_..., 2_..., 3_..., 4b_..., 5_..., 7_...) แล้วรันสคริปต์นี้ใหม่
# =====================================================================================
set -euo pipefail

# ----------------------------- ค่าตั้งต้น -----------------------------
BASE=/opt/famhawaii            # ที่ติดตั้ง
R=$BASE/server                 # โฟลเดอร์เซิร์ฟ (server_ready)
DL=$BASE/dl                    # ที่เก็บ zip
BK=/var/backups/famhawaii      # ที่เก็บ backup
SVC_USER=famhawaii
IP=auto; CHANNELS=4; START_CASH=0; SKIP_DL=0

while [ $# -gt 0 ]; do
  case "$1" in
    --ip) IP=$2; shift 2 ;;
    --channels) CHANNELS=$2; shift 2 ;;
    --start-cash) START_CASH=$2; shift 2 ;;
    --skip-download) SKIP_DL=1; shift ;;
    -h|--help) sed -n 2,26p "$0"; exit 0 ;;
    *) echo "ไม่รู้จักตัวเลือก: $1"; exit 2 ;;
  esac
done
[[ "$CHANNELS" =~ ^[1-8]$ ]] || { echo "--channels ต้องเป็น 1-8"; exit 2; }
[[ "$START_CASH" =~ ^[0-9]{1,9}$ ]] || { echo "--start-cash ต้องเป็นตัวเลข"; exit 2; }
[ "$(id -u)" = 0 ] || { echo "ต้องรันด้วย sudo:  sudo bash $0"; exit 1; }

say()  { printf '\n\033[1;32m==> %s\033[0m\n' "$*"; }
warn() { printf '\033[1;33m[!] %s\033[0m\n' "$*"; }
die()  { printf '\033[1;31m[X] %s\033[0m\n' "$*"; exit 1; }

# ----------------------------- ไฟล์ใน Drive (LC2018) -----------------------------
# ชื่อไฟล์|Drive ID
FILES=(
  "1_FamHawaii_Complete_TH2018.zip|1LBeuq8ZDy_rZ8ciVnHapAao6gvS_ClNS"
  "2_FamHawaii_Update_CashShop_IP.zip|1x-k_p9ehI6biO3hn1OsqBA1_0FO5fY8Q"
  "3_FamHawaii_Update_Kris_4CH_v2.zip|1ITPbs0aGViCZNYRgfzH5MrudS6VA0szh"
  "4b_FamHawaii_Launcher_v2.zip|10oFLMEdBk9NjQSxzbZRVkLr9cxgMNMqU"
  "5_FamHawaii_Update_Launcher_TH.zip|14JfQRLd71IwynD3pgYm6S9MpAFQDvJsS"
  "7_FamHawaii_Handoff.zip|1e6Cmus1OH4B0jQKeZFJBerYFI3DEAZPk"
)
# สำรอง: ไฟล์ PLAYABLE (เปิดสาธารณะ) มี server_ready อยู่ข้างในด้วย ใช้แทนไฟล์ 1 ได้
PLAYABLE="4_FamHawaii_Complete_TH2018_PLAYABLE.zip|1O-8f9nxsFSYHYNf97Su6H9x0w5-c5zfB"

is_zip() { [ -s "$1" ] && [ "$(head -c 2 "$1")" = "PK" ]; }

fetch() { # name id
  local f="$DL/$1"
  if is_zip "$f"; then echo "  มีแล้ว: $1"; return 0; fi
  [ "$SKIP_DL" = 1 ] && return 1
  echo "  กำลังโหลด: $1"
  curl -fL --retry 3 -o "$f.part" \
    "https://drive.usercontent.google.com/download?id=$2&export=download&confirm=t" || { rm -f "$f.part"; return 1; }
  if is_zip "$f.part"; then mv "$f.part" "$f"; return 0; fi
  rm -f "$f.part"; return 1
}

# =====================================================================================
say "1/9 ติดตั้งโปรแกรมพื้นฐาน"
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq curl unzip zip xz-utils python3 iproute2 ufw cron nginx ca-certificates >/dev/null
mkdir -p "$DL" "$BK"

# =====================================================================================
say "2/9 โหลดไฟล์จาก Google Drive"
missing=()
for e in "${FILES[@]}"; do
  n=${e%%|*}; id=${e##*|}
  fetch "$n" "$id" || missing+=("$n")
done
SERVER_ZIP="$DL/1_FamHawaii_Complete_TH2018.zip"
if ! is_zip "$SERVER_ZIP"; then
  warn "โหลดไฟล์ 1 (Complete) ไม่ได้ -> ลองใช้ไฟล์ PLAYABLE (เปิดสาธารณะ) แทน"
  if fetch "${PLAYABLE%%|*}" "${PLAYABLE##*|}"; then
    SERVER_ZIP="$DL/${PLAYABLE%%|*}"
    missing=("${missing[@]/1_FamHawaii_Complete_TH2018.zip}")
  fi
fi
real_missing=(); for m in "${missing[@]}"; do [ -n "$m" ] && real_missing+=("$m"); done
if [ ${#real_missing[@]} -gt 0 ]; then
  echo; warn "โหลดไฟล์เหล่านี้ไม่ได้ (Drive ยังไม่เปิดแชร์):"
  printf '     - %s\n' "${real_missing[@]}"
  die "วิธีแก้: (ก) เปิดแชร์โฟลเดอร์ LC2018 เป็น 'ทุกคนที่มีลิงก์' หรือ (ข) อัปโหลดไฟล์ไปไว้ที่ $DL/ แล้วรันใหม่"
fi

# =====================================================================================
say "3/9 ประกอบเซิร์ฟเวอร์ ($R)"
if [ -x "$R/GameServer/GameServer" ]; then
  warn "มีเซิร์ฟอยู่แล้ว -> อัปเดตเฉพาะสคริปต์/ไฟล์แก้ (ไม่ลบข้อมูล)"
  systemctl stop famhawaii.service 2>/dev/null || true
fi
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
overlay_server_ready() { # zip : แตกเฉพาะ */server_ready/* แล้วทับลง R
  unzip -q -o "$1" "*/server_ready/*" -d "$T/a" 2>/dev/null || true
  local d; d=$(find "$T/a" -maxdepth 2 -type d -name server_ready | head -1)
  [ -n "$d" ] && { mkdir -p "$R"; cp -a "$d/." "$R/"; }
  rm -rf "$T/a"
}
overlay_update() { # zip : ทับโฟลเดอร์ 1_* (ฝั่งเซิร์ฟ) ลง R
  unzip -q -o "$1" -d "$T/u"
  local d; for d in "$T"/u/*/1_*/; do [ -d "$d" ] && cp -a "$d." "$R/"; done
  rm -rf "$T/u"
}
if [ ! -x "$R/GameServer/GameServer" ]; then
  echo "  แตกตัวเซิร์ฟ (ใช้เวลาสักพัก)"; overlay_server_ready "$SERVER_ZIP"
fi
[ -x "$R/GameServer/GameServer" ] || die "ไม่พบ GameServer หลังแตกไฟล์ ($SERVER_ZIP)"
echo "  + Launcher v2 (เซิร์ฟแพตช์)";        overlay_server_ready "$DL/4b_FamHawaii_Launcher_v2.zip"
echo "  + CashShop_IP (ร้านแคชไทย/billing)"; overlay_update "$DL/2_FamHawaii_Update_CashShop_IP.zip"
echo "  + Launcher_TH (หน้าข่าว launcher)";   overlay_update "$DL/5_FamHawaii_Update_Launcher_TH.zip"
echo "  + Kris 4CH v2 (4 ห้อง + online)";    overlay_update "$DL/3_FamHawaii_Update_Kris_4CH_v2.zip"
echo "  + Handoff (fix_expiry v2 + SQL)"
unzip -q -o "$DL/7_FamHawaii_Handoff.zip" -d "$T/h"
cp -a "$T"/h/FamHawaii_Handoff/server_update/. "$R/"
mkdir -p "$R/sql_handoff"; cp -a "$T"/h/FamHawaii_Handoff/sql/. "$R/sql_handoff/"
rm -rf "$T/h"
chmod +x "$R"/scripts/*.sh 2>/dev/null || true
chmod +x "$R"/Messenger/Messenger "$R"/Helper/Helper "$R"/SubHelper/SubHelper \
         "$R"/Connector/Connector "$R"/Login/LoginServer "$R"/GameServer/GameServer "$R"/Billing/fh_billing.py 2>/dev/null || true

# =====================================================================================
say "4/9 ไลบรารี + MariaDB"
# แก้ปัญหาที่เคยเจอ: GameServer ต้องการ libjsoncpp.so.26 แต่บางเครื่องมีแค่ .so.25
apt-get install -y -qq libjsoncpp26 >/dev/null 2>&1 || apt-get install -y -qq libjsoncpp25 >/dev/null 2>&1 || true
LIBD=/usr/lib/x86_64-linux-gnu
if [ ! -e "$LIBD/libjsoncpp.so.26" ]; then
  so25=$(ls "$LIBD"/libjsoncpp.so.25* 2>/dev/null | head -1 || true)
  [ -n "$so25" ] && { ln -sf "$so25" "$LIBD/libjsoncpp.so.26"; ldconfig; echo "  สร้าง symlink libjsoncpp.so.26 -> $(basename "$so25")"; }
fi
bash "$R/scripts/install_deps.sh"     # ติดตั้งไลบรารี + MariaDB + 60-famhawaii.cnf (bind 127.0.0.1)

# =====================================================================================
say "5/9 ตั้งค่า + ฐานข้อมูล"
ENV="$R/config/famhawaii.env"
[ -f "$ENV" ] || cp "$R/config/famhawaii.env.example" "$ENV"
setenv() { if grep -q "^$1=" "$ENV"; then sed -i "s|^$1=.*|$1=$2|" "$ENV"; else echo "$1=$2" >> "$ENV"; fi; }
setenv FH_CHANNELS "$CHANNELS"
setenv FH_START_CASH "$START_CASH"
if [ ! -f "$BASE/.db_done" ]; then
  bash "$R/scripts/setup_database.sh" --yes
  mariadb --default-character-set=utf8mb4 famhawaii_data < "$R/sql_handoff/01_title95_gm_light.sql" && echo "  แสง GM (ฉายา 95) OK"
  date > "$BASE/.db_done"
else
  warn "ฐานข้อมูลสร้างไว้แล้ว -> ข้าม (ไม่ลบข้อมูลผู้เล่น)"
fi
chmod 600 "$ENV"

# =====================================================================================
say "6/9 ผู้ใช้สำหรับรันเซิร์ฟ + IP"
id "$SVC_USER" >/dev/null 2>&1 || useradd --system --home "$BASE" --shell /usr/sbin/nologin "$SVC_USER"
chown -R "$SVC_USER:$SVC_USER" "$R"
sudo -u "$SVC_USER" bash -c "cd '$R' && bash scripts/set_ip.sh '$IP' </dev/null" || \
  { setenv FH_PUBLIC_IP "$IP"; sudo -u "$SVC_USER" python3 "$R/scripts/configure.py" | tail -n 3; }

# =====================================================================================
say "7/9 เซิร์ฟแพตช์ Launcher (port 8080)"
if [ -f "$R/patch_server_ng/patch_server.sh" ]; then
  bash "$R/patch_server_ng/patch_server.sh" setup || warn "ตั้งเซิร์ฟแพตช์ไม่สำเร็จ (เกมยังเล่นได้ แต่ launcher จะไม่โหลดแพตช์)"
else
  warn "ไม่พบ patch_server_ng (ไฟล์ 4b)"
fi

# =====================================================================================
say "8/9 Firewall + เปิดเองตอนรีสตาร์ต"
ufw allow OpenSSH >/dev/null
for p in $(ss -ltnp 2>/dev/null | awk '/sshd/{n=split($4,a,":"); print a[n]}' | sort -u); do ufw allow "$p/tcp" >/dev/null; done   # กันล็อกตัวเองถ้า SSH ไม่ได้ใช้พอร์ต 22
ufw allow 4001/tcp >/dev/null
for ((k=1;k<=CHANNELS;k++)); do ufw allow $((4101+(k-1)*10))/tcp >/dev/null; done
ufw allow 8080/tcp >/dev/null
ufw --force enable >/dev/null
echo "  เปิดพอร์ต: SSH, 4001, $(for ((k=1;k<=CHANNELS;k++)); do printf '%s ' $((4101+(k-1)*10)); done)8080"
echo "  (อย่าลืมเปิดพอร์ตเดียวกันในหน้าเว็บผู้ให้เช่า ถ้ามี firewall ของเขาเอง)"

cat > /etc/systemd/system/famhawaii.service <<UNIT
[Unit]
Description=Fam Hawaii LastChaos server
After=network-online.target mariadb.service
Wants=network-online.target
Requires=mariadb.service

[Service]
Type=oneshot
RemainAfterExit=yes
User=$SVC_USER
WorkingDirectory=$R
LimitNOFILE=65535
ExecStart=/bin/bash $R/scripts/famhawaii.sh start
ExecStop=/bin/bash $R/scripts/famhawaii.sh stop
TimeoutStartSec=1200
TimeoutStopSec=300

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable famhawaii.service >/dev/null 2>&1

# =====================================================================================
say "9/9 สำรองข้อมูลอัตโนมัติ (ทุกวัน 04:00 เก็บ 7 วัน)"
cat > /usr/local/sbin/famhawaii-backup <<'BK'
#!/usr/bin/env bash
# สำรองฐานข้อมูล Fam Hawaii -> /var/backups/famhawaii/famhawaii_YYYYmmdd_HHMM.sql.gz (เก็บ 7 วัน)
set -euo pipefail
D=/var/backups/famhawaii; mkdir -p "$D"; chmod 700 "$D"
f="$D/famhawaii_$(date +%Y%m%d_%H%M).sql.gz"
mariadb-dump --default-character-set=utf8mb4 --single-transaction --routines --events \
  --databases famhawaii_data famhawaii_db famhawaii_auth famhawaii_post | gzip -6 > "$f.part"
mv "$f.part" "$f"; chmod 600 "$f"
find "$D" -name 'famhawaii_*.sql.gz' -mtime +7 -delete
echo "backup OK: $f ($(du -h "$f" | cut -f1))"
BK
cat > /usr/local/sbin/famhawaii-restore <<'RS'
#!/usr/bin/env bash
# กู้คืนฐานข้อมูล:  sudo famhawaii-restore /var/backups/famhawaii/famhawaii_XXXX.sql.gz
set -euo pipefail
f=${1:-}; [ -f "$f" ] || { echo "ใช้: sudo famhawaii-restore <ไฟล์ .sql.gz>"; ls -1t /var/backups/famhawaii/ 2>/dev/null | head; exit 1; }
read -r -p "จะปิดเซิร์ฟและเขียนทับข้อมูลทั้งหมดด้วย $(basename "$f") พิมพ์ YES เพื่อยืนยัน: " ok
[ "$ok" = YES ] || exit 1
systemctl stop famhawaii || true
/usr/local/sbin/famhawaii-backup || true          # สำรองของปัจจุบันไว้ก่อน
gunzip -c "$f" | mariadb --default-character-set=utf8mb4
systemctl start famhawaii
echo "กู้คืนเสร็จ"
RS
chmod 700 /usr/local/sbin/famhawaii-backup /usr/local/sbin/famhawaii-restore
echo "0 4 * * * root /usr/local/sbin/famhawaii-backup >> /var/log/famhawaii-backup.log 2>&1" > /etc/cron.d/famhawaii-backup
chmod 644 /etc/cron.d/famhawaii-backup
systemctl enable --now cron >/dev/null 2>&1 || true

# =====================================================================================
say "เปิดเซิร์ฟเวอร์ (GameServer ใช้เวลาโหลดแผนที่ 1-10 นาที)"
systemctl restart famhawaii.service || { warn "เปิดไม่สำเร็จ ดู: journalctl -u famhawaii -n 80"; exit 1; }
/usr/local/sbin/famhawaii-backup >/dev/null 2>&1 || true

PUB=$(awk -F= '$1=="FH_PUBLIC_IP"{print $2}' "$ENV")
cat <<DONE

=====================================================================
  ✅ ติดตั้งเสร็จ  เซิร์ฟ "คริส" $CHANNELS ห้อง  (IP: $PUB)
=====================================================================
  สร้างไอดี:        sudo -u $SVC_USER bash $R/scripts/create_account.sh <ไอดี> <รหัส>
  เติมแคช:          sudo -u $SVC_USER bash $R/scripts/add_cash.sh <ไอดี> <จำนวน>
  ดูสถานะ/คนออนไลน์: sudo -u $SVC_USER bash $R/scripts/famhawaii.sh status
  เปิด/ปิด/รีสตาร์ต:  sudo systemctl start|stop|restart famhawaii
  เปลี่ยน IP:        sudo -u $SVC_USER bash $R/scripts/set_ip.sh <IP>  แล้ว  sudo systemctl restart famhawaii
  สำรองข้อมูลทันที:   sudo famhawaii-backup
  กู้คืน:            sudo famhawaii-restore <ไฟล์>
  ดู log:           sudo journalctl -u famhawaii -n 80   /  $R/LogFiles/
  ทดสอบ launcher:   http://$PUB:8080/lc_updater/patches/version.txt
---------------------------------------------------------------------
  ⚠️ ทำต่อเอง: ส่งสำเนา backup ออกนอกเครื่อง, ตั้ง SSH ใช้คีย์, สร้างตัว GM (README หัวข้อ 5)
=====================================================================
DONE
