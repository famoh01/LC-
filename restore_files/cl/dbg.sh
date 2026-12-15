export DISPLAY=:99 WINEDEBUG=-all WINEARCH=win32 WINEPREFIX=/home/user/.wine32
cd /home/user/cl/FamHawaii_Complete_TH2018/client_game/Bin
(for i in $(seq 1 60); do echo "bt"; echo "cont"; done; echo "info share"; echo quit) | timeout 200 winedbg Nksp.exe 'fkzktlfgod!' > /home/user/cl/dbg2.log 2>&1
