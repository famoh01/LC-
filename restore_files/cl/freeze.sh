#!/bin/bash
# freeze.sh N [STOP|CONT]
S=${2:-STOP}
for p in $(pgrep -u user .); do tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -qx "WINEPREFIX=/home/user/.wine_b$1" && kill -$S $p && echo -n "$p "; done; echo
