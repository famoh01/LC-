#!/bin/bash
export DISPLAY=:99
OUT=/home/user/shots/raw.mkv; rm -f $OUT
ffmpeg -loglevel error -f x11grab -framerate 20 -video_size 1280x1024 -i :99 -c:v libx264 -preset ultrafast -crf 20 $OUT &
FF=$!
xdotool mousemove 900 700
sleep 4
for i in $(seq 22); do xdotool click 4; sleep 0.35; done      # zoom in
sleep 3
xdotool mousedown 3; for i in $(seq 30); do xdotool mousemove_relative -- 4 0; sleep 0.06; done; xdotool mouseup 3; sleep 1
xdotool mousedown 3; for i in $(seq 60); do xdotool mousemove_relative -- -4 0; sleep 0.06; done; xdotool mouseup 3; sleep 1
xdotool mousedown 3; for i in $(seq 30); do xdotool mousemove_relative -- 4 0; sleep 0.06; done; xdotool mouseup 3
sleep 2
for i in $(seq 22); do xdotool click 5; sleep 0.35; done      # zoom out
sleep 3
xdotool mousedown 3; for i in $(seq 225); do xdotool mousemove_relative -- 4 0; sleep 0.07; done; xdotool mouseup 3  # ~360
sleep 3
for i in $(seq 12); do xdotool click 4; sleep 0.35; done      # medium
sleep 3
kill -INT $FF; wait $FF
ls -l $OUT
