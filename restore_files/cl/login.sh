#!/bin/bash
# usage: login.sh DISPLAY USER X Z
export DISPLAY=:$1; U=$2; X=$3; Z=$4
LOG=/home/user/srv/server/ServerRelease/Gameserver/LogFiles/GameServer.stdout.log
xdotool key Return; sleep 30
xdotool mousemove 680 607 click 1; sleep 0.5; xdotool type --delay 120 $U
xdotool mousemove 680 654 click 1; sleep 0.5; xdotool type --delay 120 1234; xdotool key Return; sleep 12
xdotool mousemove 715 512 click 1; sleep 0.7; xdotool mousemove 585 694 click 1; sleep 14
xdotool mousemove 640 958 click 1; sleep 55
keys(){ for c in "$@"; do xdotool key $c; sleep 0.4; done; }
dig(){ echo "$1" | sed 's/./& /g'; }
for t in 1 2 3; do
 xdotool key Return; sleep 1; keys slash w h o a m i; sleep 1.5; xdotool key Return; sleep 3
 xdotool key Return; sleep 1; keys slash g o t o space $(dig $X) space $(dig $Z) space 0; sleep 2; xdotool key Return; sleep 8
 tail -50 $LOG | grep -a "goto :  $X $Z 0" | grep -q "$U\|fam" && { echo GOTO_OK; break; }
done
