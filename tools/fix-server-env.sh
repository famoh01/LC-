#!/bin/bash
# แก้ปัญหาเซิร์ฟเวอร์ TH2018 บน Ubuntu 22.04/24.04 ให้ขึ้นครบ 6 ตัว (รวม GameServer)
# ใช้: sudo bash fix-server-env.sh /opt/lc/LastChaos_TH2018_SERVER
set -u
P="${1:-$(cd "$(dirname "$0")" && pwd)}"
[ -d "$P/ServerRelease" ] || { echo "ไม่พบ ServerRelease ใน $P"; exit 1; }

echo "== 1) ไลบรารีที่ไบนารีขอ (soname เก่า)"
for pair in "libjsoncpp.so.26:libjsoncpp.so.25" "libboost_thread.so.1.90.0:libboost_thread.so.1.83.0" "libboost_system.so.1.90.0:libboost_system.so.1.83.0"; do
  src="/usr/lib/x86_64-linux-gnu/${pair%%:*}"; dst="/usr/lib/x86_64-linux-gnu/${pair##*:}"
  [ -f "$src" ] && ln -sf "$src" "$dst" && echo "  $dst -> $src"
done

echo "== 2) MariaDB ต้องเป็น lower_case_table_names=1 (โค้ดขอ t_cashItemdate แต่ตารางเป็น t_cashitemdate)"
if [ "$(mysql -N -e 'select @@lower_case_table_names' 2>/dev/null)" != "1" ]; then
  echo "  ยังไม่ใช่ 1 — ต้อง re-init ฐานข้อมูล (สคริปต์จะทำให้)"
  printf '[mysqld]\nlower_case_table_names=1\n' > /etc/mysql/mariadb.conf.d/99-lc.cnf
  systemctl stop mariadb 2>/dev/null || service mariadb stop 2>/dev/null
  pkill -f mariadbd 2>/dev/null; sleep 3
  ln -sf /etc/apparmor.d/usr.sbin.mariadbd /etc/apparmor.d/disable/ 2>/dev/null
  apparmor_parser -R /etc/apparmor.d/usr.sbin.mariadbd 2>/dev/null
  find /var/lib/mysql -mindepth 1 -delete 2>/dev/null
  mkdir -p /var/lib/mysql /run/mysqld; chown -R mysql:mysql /var/lib/mysql /run/mysqld
  mariadb-install-db --user=mysql --datadir=/var/lib/mysql --auth-root-authentication-method=normal >/tmp/lc-installdb.log 2>&1
  service mariadb start 2>/dev/null || systemctl start mariadb
  for i in $(seq 1 45); do mysqladmin ping >/dev/null 2>&1 && break; sleep 2; done
fi
mysql -e "select @@lower_case_table_names" 2>/dev/null

echo "== 3) log4cxx 1.2 ไม่มี DailyRollingFileAppender → เปลี่ยนเป็น FileAppender"
for d in "$P"/ServerRelease/*/; do
  [ -f "$d/log.xml" ] && sed -i 's/DailyRollingFileAppender/FileAppender/g' "$d/log.xml" && echo "  แก้ $d/log.xml"
done
cp -f "$P/ServerRelease/Gameserver/log.xml" "$P/ServerRelease/log.xml" 2>/dev/null

echo "== 4) ตรวจว่าไบนารีไม่ขาดไลบรารี"
for b in Login/LoginServer Gameserver/GameServer Connector/Connector Messenger/Messenger Helper/Helper SubHelper/SubHelper; do
  miss=$(ldd "$P/ServerRelease/$b" 2>/dev/null | grep -c 'not found')
  echo "  $b missing=$miss"
done
echo "เสร็จ — รัน: cd $P && sudo bash start_all.sh && bash check.sh"
echo "ต้องเห็น LISTEN 4001 (LoginServer) และ 4101 (GameServer)"
