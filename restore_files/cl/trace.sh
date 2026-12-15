export DISPLAY=:99 WINEARCH=win32 WINEPREFIX=/home/user/.wine32
cd /home/user/cl/FamHawaii_Complete_TH2018/client_game/Bin
WINEDEBUG=+file timeout 110 wine Nksp.exe 'fkzktlfgod!' 2>&1 | grep -a -iE "client_game" > /home/user/cl/file.log
