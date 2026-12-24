#!/usr/bin/env python3
"""סרטון אנכי קצר (15 שניות, 1080x1920) לדירה – לאינסטגרם ולטיקטוק.

שימוש (משורש הריפו):  python3 tools/make_video.py <id> [out.mp4] [--skip N ...]
  --skip N : לדלג על תמונה מספר N (מ-1), למשל תמונה עם לוגו של משרד אחר.
  --style S : סגנון מוזיקה (pop / house / warm / luxury). ברירת מחדל לפי סוג הדירה.
צריך ffmpeg ו-node + playwright (הטקסט בעברית מצויר ב-Chromium).
מציג רק פרטים שקיימים בנתונים; פרט חסר לא מופיע (אף פעם לא "אין").
סגנון: פתיח "הוק" גדול, חיתוכים מהירים עם החלקה, כיתובים בקופסה לבנה, פס התקדמות, סיום עם מחיר וטלפון.
"""
import json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEAT = dict(renovated="משופצת", elevator="מעלית", mamad="ממ״ד", balcony="מרפסת", parking="חניה",
            view="נוף", ac="מיזוג", storage="מחסן", accessible="נגישות")
ORDER = ["renovated", "elevator", "mamad", "balcony", "parking", "view", "ac", "storage", "accessible"]
TOTAL, XF = 15.0, 0.3

args = sys.argv[1:]
skip = {int(args[i + 1]) for i, a in enumerate(args) if a == "--skip"}
style = next((args[i + 1] for i, a in enumerate(args) if a == "--style"), None)
pos = [a for i, a in enumerate(args) if a not in ("--skip", "--style") and (i == 0 or args[i - 1] not in ("--skip", "--style"))]
aid = int(pos[0]); out = os.path.abspath(pos[1] if len(pos) > 1 else f"tali-{aid}.mp4")

src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
data = json.loads(re.search(r'id="data" data-keep>(.*?)</script>', src, re.S).group(1))
a = next(x for x in data["apts"] if x["id"] == aid)
photos = [os.path.join(ROOT, p) for n, p in enumerate(a.get("photos") or [], 1)
          if n not in skip and p.startswith("assets/") and os.path.exists(os.path.join(ROOT, p))]
if not photos: sys.exit("no photos")
S = data["settings"]; phone = S.get("phone", "054-5980817"); lic = S.get("license", "3251245")
rent = a["deal"] == "rent"
hood, city, street = a.get("hood") or "", a.get("city") or "", a.get("street") or ""
place = f"{hood}, {city}" if hood else city
deal = "להשכרה" if rent else "למכירה"

# --- כרטיסים (רק עובדות שקיימות) ---
cards = [("hook", f"{deal}<br>ב{place}")]
size = f" · {a['size']} מ״ר" if a.get("size") else ""
cards.append(("fact", f"{a['rooms']:g} חדרים{size}"))
feats_all = a.get("features") or []
if a.get("floor"):
    cards.append(("fact", f"קומה {a['floor']}" + (f" מתוך {a['floors']}" if a.get("floors") else "") +
                  (" · מעלית" if "elevator" in feats_all else "")))
feats = [FEAT[f] for f in ORDER if f in feats_all and not (f == "elevator" and a.get("floor"))]
# פרטים נוספים מתוך שורות התבליטים בתיאור (רק מה שכתוב באתר)
desc = a.get("desc") or ""
if not a.get("floor") and a.get("floor") == 0 and "קומת קרקע" in desc:
    cards.append(("fact", "קומת קרקע"))
skipwords = ("חדרים", "מ״ר", "₪", "מחיר", "קומ", "מזגנים", "מיזוג")
extra = [l.strip("•·- \t") for l in desc.splitlines() if l.strip().startswith(("•", "·", "-"))]
extra = [x for x in extra if x and len(x) <= 22 and not any(w in x for w in skipwords)]
pool = ["✔ " + x for x in feats] + ["✔ " + x for x in extra]
while pool and len(cards) < 5:
    cards.append(("fact", "<br>".join(pool[:2]))); pool = pool[2:]
price = (f"{a['price']:,} ₪" + (" לחודש" if rent else "")) if a.get("price") else "מחיר לפי פנייה"

css = ('*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;background:transparent;'
       'font-family:"Open Sans","Noto Color Emoji",sans-serif;direction:rtl}'
       '.box{position:absolute;left:50%;transform:translateX(-50%);top:330px;max-width:940px;text-align:center;'
       'background:#fff;color:#111;font-weight:800;border-radius:26px;padding:26px 44px;box-shadow:0 10px 40px rgba(0,0,0,.35)}'
       '.hook{font-size:96px;line-height:1.15;top:300px;white-space:nowrap}.fact{font-size:84px;line-height:1.2;white-space:nowrap}'
       '.brand{position:absolute;bottom:150px;left:50%;transform:translateX(-50%);color:#fff;font-size:42px;font-weight:700;'
       'background:rgba(0,0,0,.45);padding:12px 30px;border-radius:40px;white-space:nowrap}'
       '.end{position:absolute;inset:0;background:rgba(12,16,30,.72);display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;color:#fff;padding:60px}'
       '.pill{background:#fff;color:#111;font-weight:800;font-size:56px;border-radius:60px;padding:14px 44px;margin-bottom:40px}'
       '.price{font-size:120px;white-space:nowrap;font-weight:800;color:#ffd77a;line-height:1;margin-bottom:24px}'
       '.sub{font-size:58px;font-weight:700;margin-bottom:90px}.ph{font-size:120px;font-weight:800;direction:ltr;margin:20px 0 26px}'
       '.cta{font-size:54px;font-weight:700;background:#25d366;color:#fff;border-radius:60px;padding:16px 50px;margin-bottom:60px}'
       '.lic{font-size:38px;color:#d0d6e6}')
brand = f'<div class="brand">טלי גלנטר נדל״ן · {phone}</div>'
frames = {}
for i, (kind, txt) in enumerate(cards):
    frames[f"c{i}"] = f'<div class="box {kind}">{txt}</div>' + (brand if i else "")
addr = " · ".join(x for x in (street, hood) if x) or city
frames["end"] = (f'<div class="end"><div class="pill">{deal} · {addr}</div>'
                 f'<div class="price">{price}</div><div class="sub">{a["rooms"]:g} חדרים{size} · {city}</div>'
                 f'<div style="font-size:64px;font-weight:800">טלי גלנטר נדל״ן</div><div class="ph">{phone}</div>'
                 f'<div class="cta">התקשרו / וואטסאפ עכשיו</div><div class="lic">טלי גלנטר · מתווכת · רישיון {lic}</div></div>')

W = tempfile.mkdtemp()
js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});"
      f"const F={json.dumps(frames, ensure_ascii=False)};const css={json.dumps(css)};"
      "for(const [k,v] of Object.entries(F)){await p.setContent(`<html><head><style>${css}</style></head><body>${v}</body></html>`);"
      f"await p.screenshot({{path:{json.dumps(W)}+'/'+k+'.png',omitBackground:true}});}}await b.close();}})();")
open(os.path.join(W, "mk.js"), "w").write(js)
subprocess.run(["node", os.path.join(W, "mk.js")], check=True, cwd=W)

n = len(cards)
END = 3.5
L = (TOTAL - END + XF * n) / n          # אורך כל כרטיס, כך שהסך יוצא בדיוק 15 שניות
def ff(*a): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)
segs = []
for i in range(n):
    ph = photos[i % len(photos)]; s = os.path.join(W, f"s{i}.mp4"); fr = int(L * 30) + 1
    zoom = "min(1+0.0022*on,1.25)" if i % 2 == 0 else "max(1.25-0.0022*on,1)"
    ff("-loop", "1", "-t", f"{L}", "-i", ph, "-loop", "1", "-t", f"{L}", "-i", os.path.join(W, f"c{i}.png"),
       "-filter_complex", f"[0]scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,"
       f"zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s=1080x1920:fps=30[b];"
       "[1]format=rgba,fade=in:st=0.15:d=0.25:alpha=1[t];[b][t]overlay=0:0,format=yuv420p",
       "-t", f"{L}", "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", s)
    segs.append(s)
e = os.path.join(W, "end.mp4")
ff("-loop", "1", "-t", f"{END}", "-i", photos[n % len(photos)], "-loop", "1", "-t", f"{END}", "-i", os.path.join(W, "end.png"),
   "-filter_complex", "[0]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=18:2[b];"
   "[1]format=rgba,fade=in:st=0:d=0.3:alpha=1[t];[b][t]overlay=0:0,format=yuv420p,fps=30",
   "-t", f"{END}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", e)
segs.append(e)
inp = sum([["-i", s] for s in segs], [])
fc, last, off = "", "0", 0.0
for i in range(1, len(segs)):
    off += L - XF
    tr = "fade" if i == len(segs) - 1 else ("slideleft" if i % 2 else "slideup")
    fc += f"[{last}][{i}]xfade=transition={tr}:duration={XF}:offset={off:.3f}[x{i}];"; last = f"x{i}"
fc += f"[{last}]drawbox=x=0:y=0:w='iw*t/{TOTAL}':h=12:color=white@0.9:t=fill,format=yuv420p[v]"
# מוזיקה מקורית: יוקרתי לפנטהאוז/דופלקס/בית, רגוע להשכרה, אחרת מתחלף בין pop ל-house
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import music
if not style:
    style = "luxury" if a.get("type") in ("penthouse", "duplex", "house") else ("warm" if rent else ("pop", "house")[aid % 2])
wav = os.path.join(W, "music.wav"); music.write(wav, TOTAL, style, seed=aid)
ff(*inp, "-i", wav, "-filter_complex", fc,
   "-map", "[v]", "-map", f"{len(segs)}:a", "-t", f"{TOTAL}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
   "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out)
print(out, style, os.path.getsize(out))
