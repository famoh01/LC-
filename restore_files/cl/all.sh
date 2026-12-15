#!/bin/bash
# start bots 2..7 sequentially, login+goto, freeze
declare -A X=([2]=532 [3]=535 [4]=538 [5]=544 [6]=547 [7]=550)
for n in ${BOTS:-2 3 4 5 6 7}; do
  echo "=== bot $n $(date +%T)"
  bash /home/user/cl/runb.sh $n > /tmp/bot$n.log 2>&1 &
  sleep 8
  bash /home/user/cl/login.sh 10$n test$n ${X[$n]} 852
  DISPLAY=:10$n import -window root /home/user/cl/b$n.png
  bash /home/user/cl/freeze.sh $n STOP 2>/dev/null
  free -m | sed -n 2,3p
done
echo ALL_DONE
wait
