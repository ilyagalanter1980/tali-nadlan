#!/bin/bash
# סרטון הצלחות "כבר לא פנויות": bash tools/reel/success/build.sh <תיקיית עבודה עם d01..d16.jpg ו-cfg.json> <שיר.mp3> <out.mp4>
# התמונות: תמונות הקרוסלה מ-assets/ (ראו cfg.json). השיר מבנק המוזיקה במחשב, לא מהריפו.
set -e
T="$(cd "$(dirname "$0")" && pwd)"; SONG="$(realpath "$2")"; OUT="$(realpath -m "$3")"; cd "$1"
[ -d node_modules/@fontsource ] || { npm init -y >/dev/null; npm i --silent @fontsource/heebo @fontsource/frank-ruhl-libre; }
python3 "$T/text.py"; python3 "$T/sound.py" "$SONG"
python3 "$T/render.py" v 0 165 a.mp4 & python3 "$T/render.py" v 165 330 b.mp4 & python3 "$T/render.py" v 330 495 c.mp4 & wait
printf "file a.mp4\nfile b.mp4\nfile c.mp4\n" > l.txt
ffmpeg -y -loglevel error -f concat -i l.txt -i m.wav -map 0:v -map 1:a -c:v libx264 -b:v 4200k -maxrate 5500k -bufsize 8000k -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart "$OUT"
