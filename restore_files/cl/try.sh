# one test run: returns crash/alive + screenshot
export DISPLAY=:99 WINEPREFIX=/home/user/.wine32 WINEDEBUG=-all WINEARCH=win32 LANG=th_TH.UTF-8 LC_ALL=th_TH.UTF-8
wineserver -k 2>/dev/null; sleep 1
cd /home/user/fh/FamHawaii_Complete_TH2018/client_game/Bin
nohup wine Nksp.exe 'fkzktlfgod!' > /tmp/try.log 2>&1 &
sleep 10; xdotool key Return; sleep ${1:-55}
grep -a 'Unhandled' /tmp/try.log | tail -1
import -window root /home/user/shots/try.png; echo shot
