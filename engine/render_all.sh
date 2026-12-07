#!/bin/bash
cd "F:/Instagram/stickfight"
for n in 01 02 03 04 05 06 07 08 09 10; do
  python ep$n.py video > out/ep${n}_render.log 2>&1 && echo "ep$n ok" || echo "ep$n FAILED"
done
for f in out/final/*.mp4; do
  b=$(basename "$f")
  cp -f "$f" "seasons/Season 1/$b" 2>/dev/null && echo "placed $b" || echo "LOCKED $b (kept in out/final)"
done
