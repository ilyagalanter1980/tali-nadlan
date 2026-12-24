#!/bin/bash
# נכס 120 – "מה מחכה מאחורי הדלת?": bash tools/reel/n120/build.sh <תיקיית עבודה> <out.mp4>
set -e
T="$(cd "$(dirname "$0")" && pwd)"; R="$T/../../.."; OUT="$(realpath -m "$2")"; mkdir -p "$1"; cd "$1"
cp "$R/assets/7a434d1e00b6189cd6dd373793413f8f.jpg" p1.jpg; cp "$R/assets/2e427dc9cc82f44227fe5f263fe95efa.jpg" p2.jpg
cp "$R/assets/9794b398d65bfc83b88a83e99d00f8de.mp4" v.mp4
[ -d node_modules/@fontsource ] || { npm init -y >/dev/null; npm i --silent @fontsource/heebo @fontsource/frank-ruhl-libre; }
python3 "$T/text.py"; python3 "$T/sound.py"
python3 "$T/render.py" v 0 170 a.mp4 & python3 "$T/render.py" v 170 340 b.mp4 & python3 "$T/render.py" v 340 510 c.mp4 & wait
printf "file a.mp4\nfile b.mp4\nfile c.mp4\n" > l.txt
ffmpeg -y -loglevel error -f concat -i l.txt -i m.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
