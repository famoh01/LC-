#!/bin/bash
# กู้สภาพแวดล้อมทดสอบทั้งหมดหลัง sandbox รีเซ็ต
# ใช้: bash restore_env.sh > restore.log 2>&1
set -x
cd /home/user
[ -x /usr/bin/wine ] || bash setup_apt.sh
which ffmpeg >/dev/null || sudo apt-get install -y -qq ffmpeg
# download (parallel)
J=$(curl -s https://www.transfr.me/api/transfers/mYDn3TcSqgr8)
url() { echo "$J" | python3 -c "import json,sys;d=json.load(sys.stdin);t=d.get('transfer',d);print([f['url'] for f in t['files'] if '$1' in f['name']][0])"; }
[ -s srv/P.zip ] && unzip -tq srv/P.zip >/dev/null 2>&1 || curl -s -L -o srv/P.zip "$(url Playable)" &
[ -s cl/C.zip ] || curl -s -L -o cl/C.zip "$(url Complete)" &
wait
# server
if [ ! -d srv/server/ServerRelease ]; then
  rm -rf /tmp/px; mkdir /tmp/px; (cd /tmp/px && unzip -q /home/user/srv/P.zip 'LastChaos_TH2018_FULL/02_SERVER*')
  D=$(ls -d /tmp/px/LastChaos_TH2018_FULL/02_SERVER*); cp -rn "$D"/. srv/server/; rm -rf /tmp/px
  chmod +x srv/server/*.sh
fi
# GameServer patch 0x13322e
python3 - <<'E'
f='/home/user/srv/server/ServerRelease/Gameserver/GameServer'; b=bytearray(open(f,'rb').read()); o=0x13322e
import os,shutil
if not os.path.exists(f+'.orig'): shutil.copy(f,f+'.orig')
if b[o:o+5]==bytes.fromhex('b946000000'): b[o:o+5]=bytes.fromhex('b900001000'); open(f,'wb').write(b); print('patched')
E
# DB
sudo service mariadb restart; sleep 3
if ! mysql -ulc -plc1234 -e "select 1 from lc_db.t_characters limit 1" >/dev/null 2>&1; then
  (cd srv/server/db && bash import_db.sh)
fi
# client
if [ ! -f cl/FamHawaii_Complete_TH2018/client_game/Bin/Nksp.exe ]; then
  (cd cl && rm -rf FamHawaii_Complete_TH2018 && unzip -q -o C.zip)
  (cd cl && unzip -q -o /home/user/LastChaos_EP4_Workspace/Export/FamHawaii_PLAYABLE_overlay_BinData.zip)
  (cd cl/FamHawaii_Complete_TH2018/client_game && unzip -q -o /home/user/cl/FamHawaii_TH2018_ClientFix.zip
   cd Data; mv etc/GfxAPI.txt Etc/ 2>/dev/null; rmdir etc 2>/dev/null; rm -f option_th.lod rareoption_th.lod)
fi
# wine prefix + vcredist
if [ ! -d .wine_b5 ]; then
  Xvfb :98 -screen 0 1024x768x24 >/dev/null 2>&1 & XP=$!
  sleep 1
  export DISPLAY=:98 WINEDEBUG=-all WINEARCH=win32 WINEPREFIX=/home/user/.wine_b5
  timeout 120 wineboot -i
  [ -f /tmp/vc_redist.x86.exe ] || wget -q -O /tmp/vc_redist.x86.exe https://aka.ms/vs/17/release/vc_redist.x86.exe
  timeout 300 wine /tmp/vc_redist.x86.exe /install /quiet /norestart
  wineserver -k; kill $XP
fi
echo RESTORE_DONE
