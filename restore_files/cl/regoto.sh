#!/bin/bash
LOG=/home/user/srv/server/ServerRelease/Gameserver/LogFiles/GameServer.stdout.log
declare -A X=([2]=536 [3]=538 [4]=540 [5]=542 [6]=544 [7]=546)
keys(){ for c in "$@"; do xdotool key $c; sleep 0.4; done; }
dig(){ echo "$1" | sed 's/./& /g'; }
for n in ${BOTS:-2 3 4 5 6 7}; do
  export DISPLAY=:10$n
  bash /home/user/cl/freeze.sh $n CONT >/dev/null 2>&1; sleep 12
  for t in 1 2; do
    xdotool key Return; sleep 1; keys slash g o t o space $(dig ${X[$n]}) space 8 5 2 space 0; sleep 2; xdotool key Return; sleep 6
    tail -30 $LOG | grep -a "goto :  ${X[$n]} 852 0" >/dev/null && { echo "$n OK"; break; }
  done
  bash /home/user/cl/freeze.sh $n STOP >/dev/null 2>&1
done
