#!/bin/bash
# usage: runb.sh N   -> display :(100+N), prefix .wine_bN
N=$1
export DISPLAY=:$((100+N)) WINEDEBUG=-all WINEARCH=win32 WINEPREFIX=/home/user/.wine_b$N
cd /home/user/cl/FamHawaii_Complete_TH2018/client_game/Bin
exec wine Nksp.exe 'fkzktlfgod!'
