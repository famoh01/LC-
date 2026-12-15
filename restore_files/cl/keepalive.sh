#!/bin/bash
# round-robin: keep bots listed in /tmp/bots alive, each CONT for T sec then STOP
T=${1:-5}
while true; do
  for n in $(cat /tmp/bots 2>/dev/null); do
    bash /home/user/cl/freeze.sh $n CONT >/dev/null; sleep $T; bash /home/user/cl/freeze.sh $n STOP >/dev/null
  done
  sleep 1
done
