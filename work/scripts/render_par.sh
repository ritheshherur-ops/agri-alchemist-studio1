#!/bin/bash
# Render the composited video (no captions/audio) in 4 parallel time chunks, then concat losslessly.
set -e
cd "$(dirname "$0")/.."
T=$(python3 -c "import sys; sys.path.insert(0,'scripts'); import timeline as T; print(T.TOTAL)")
B=(0 18.0 36.0 54.0 $T)
for i in 0 1 2 3; do
  python3 scripts/compose.py --render --from ${B[$i]} --to ${B[$((i+1))]} -o edit/chunks/c$i.mp4 > edit/chunks/c$i.log 2>&1 &
done
wait
printf "file 'c0.mp4'\nfile 'c1.mp4'\nfile 'c2.mp4'\nfile 'c3.mp4'\n" > edit/chunks/list.txt
ffmpeg -v error -y -f concat -safe 0 -i edit/chunks/list.txt -c copy edit/video_nocap.mp4
echo DONE
