export DISPLAY=:99 WINEDEBUG=-all WINEARCH=win32 WINEPREFIX=/home/user/.wine32
cd /home/user/cl/FamHawaii_Complete_TH2018/client_game/Bin
(echo "watch *(int*)0x19c2e2ac"; echo "info break"; echo cont; for i in $(seq 1 40); do echo "bt"; echo "x/4x 0x19c2e2a8"; echo "cont"; done; echo quit) | timeout 200 winedbg Nksp.exe 'fkzktlfgod!' > /home/user/cl/dbg4.log 2>&1
