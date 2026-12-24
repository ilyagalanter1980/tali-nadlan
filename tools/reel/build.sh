#!/bin/bash
# בונה את סרטון הדוגמה: bash tools/reel/build.sh <תיקיית עבודה ריקה> <out.mp4>
set -e
T="$(cd "$(dirname "$0")" && pwd)"; R="$T/../.."; OUT="$(realpath -m "$2")"; mkdir -p "$1"; cd "$1"
python3 - "$R" <<'P'
import json,re,shutil,sys
R=sys.argv[1];s=open(R+'/index.html',encoding='utf-8').read()
a=next(x for x in json.loads(re.search(r'id="data" data-keep>(.*?)</script>',s,re.S).group(1))['apts'] if x['id']==115)
for i,p in enumerate(a['photos'],1):shutil.copy(R+'/'+p,f'p{i}.jpg')
P
[ -d node_modules/@fontsource ] || { npm init -y >/dev/null; npm i --silent @fontsource/heebo @fontsource/frank-ruhl-libre; }
python3 "$T/text.py"; python3 "$T/sound.py"
python3 "$T/render.py" v 0 255 a.mp4 & python3 "$T/render.py" v 255 510 b.mp4 & wait
printf "file a.mp4\nfile b.mp4\n" > l.txt
ffmpeg -y -loglevel error -f concat -i l.txt -i m.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart "$OUT"
