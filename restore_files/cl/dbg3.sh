export DISPLAY=:99 WINEDEBUG=-all WINEARCH=win32 WINEPREFIX=/home/user/.wine32
cd /home/user/cl/FamHawaii_Complete_TH2018/client_game/Bin
(for i in $(seq 1 40); do echo "info reg"; echo "x/4x 0x00dcb2c0"; echo 'x/8x *(int*)0x00dcb2c0'; echo "x/6x 0x00dcb2a0"; echo "cont"; done; echo quit) | timeout 200 winedbg Nksp.exe 'fkzktlfgod!' > /home/user/cl/dbg3.log 2>&1
