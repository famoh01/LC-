#!/bin/bash
set -x
PACK="$1"; CLIENTZIP="$2"; GAMEDIR="${3:-/mnt/d/game}"; REP="${4:-/mnt/d/report}"
mkdir -p "$REP" "$GAMEDIR"
export DEBIAN_FRONTEND=noninteractive
exec >> "$REP/wsl-setup.log" 2>&1

apt-get update -qq
apt-get install -y -qq mariadb-server mariadb-client liblog4cxx15 libjsoncpp26 libboost-thread1.90.0 unixodbc unzip xz-utils innoextract curl file > /tmp/apt.log 2>&1
echo "apt rc=$?"
ln -sf /usr/lib/x86_64-linux-gnu/libjsoncpp.so.26 /usr/lib/x86_64-linux-gnu/libjsoncpp.so.25
ln -sf /usr/lib/x86_64-linux-gnu/libboost_thread.so.1.90.0 /usr/lib/x86_64-linux-gnu/libboost_thread.so.1.83.0

echo "== mariadb"
mkdir -p /etc/mysql/mariadb.conf.d
printf '[mysqld]\nlower_case_table_names=1\ninnodb_use_native_aio=0\n' > /etc/mysql/mariadb.conf.d/99-lc.cnf
pkill -f mariadbd 2>/dev/null; sleep 2
rm -rf /var/lib/mysql; mkdir -p /var/lib/mysql /run/mysqld
chown -R mysql:mysql /var/lib/mysql /run/mysqld
mariadb-install-db --user=mysql --datadir=/var/lib/mysql --auth-root-authentication-method=normal > /tmp/idb.log 2>&1
echo "installdb rc=$?"
nohup mysqld_safe --user=mysql > /tmp/mysqld.log 2>&1 &
for i in $(seq 1 60); do mysqladmin ping >/dev/null 2>&1 && break; sleep 2; done
mysqladmin ping; mysql -N -e "select @@lower_case_table_names"

echo "== server pack"
mkdir -p /opt/lc && unzip -q -o "$PACK" -d /opt/lc
P=$(dirname "$(find /opt/lc -maxdepth 3 -name start_all.sh | head -1)")
echo "P=$P"
chmod -R +x "$P" 2>/dev/null
echo "$P" > "$REP/server-path.txt"
ls "$P" >> "$REP/server-path.txt" 2>&1

echo "== import db"
cd "$P/db" && bash import_db.sh > /tmp/import.log 2>&1
echo "import rc=$?"; tail -5 /tmp/import.log
mysql -N -e "show databases"
mysql -N -e "select user_id,passwd from bg_user limit 5" lc_auth 2>&1

echo "== client"
mkdir -p /tmp/cl && cd /tmp/cl && unzip -q -o "$CLIENTZIP"
EXE=$(find /tmp/cl -name '*.exe' | head -1); echo "installer=$EXE"
innoextract -e -s -d "$GAMEDIR" "$EXE" > /tmp/inno.log 2>&1
echo "inno rc=$?"; tail -3 /tmp/inno.log
find "$GAMEDIR" -iname 'Nksp.exe' >> "$REP/server-path.txt"

echo "== log4cxx appender"
cd "$P/ServerRelease"
for d in */; do [ -f "$d/log.xml" ] && sed -i 's/DailyRollingFileAppender/FileAppender/g' "$d/log.xml"; done
cp -f Gameserver/log.xml ./log.xml 2>/dev/null

echo "== start servers"
cd "$P" && bash start_all.sh > /tmp/start.log 2>&1 < /dev/null
sleep 25
bash check.sh > "$REP/check.txt" 2>&1
ss -lntp | grep -E '4001|4101|4006|4112|3000|50401' >> "$REP/check.txt" 2>&1
tail -20 "$P/ServerRelease/Gameserver/LogFiles/GameServer.stdout.log" >> "$REP/check.txt" 2>&1
tail -20 "$P/ServerRelease/Login/LogFiles/LoginServer.log" >> "$REP/check.txt" 2>&1
cat "$REP/check.txt"
echo "SETUP DONE"
