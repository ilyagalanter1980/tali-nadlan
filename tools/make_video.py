#!/usr/bin/env python3
"""Short vertical TikTok video (~17s, 1080x1920) for one property, from the site data.

Usage (repo root):  python3 tools/make_video.py <id> [out.mp4] [--skip N ...]
  --skip N : skip photo number N (1-based), e.g. a flyer of another office.
Needs ffmpeg and node + playwright (Hebrew text is rendered in Chromium).
Only facts that exist in the data are shown; missing details are left out (never "אין").
"""
import json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEAT = dict(parking="חניה", mamad="ממ״ד", balcony="מרפסת", storage="מחסן", ac="מזגנים",
            accessible="נגישות", renovated="משופצת", view="נוף", elevator="מעלית")
TYPES = dict(apartment="דירה", penthouse="פנטהאוז", duplex="דופלקס", house="בית פרטי")

args = sys.argv[1:]
skip = {int(args[i + 1]) for i, a in enumerate(args) if a == "--skip"}
pos = [a for i, a in enumerate(args) if a != "--skip" and (i == 0 or args[i - 1] != "--skip")]
aid = int(pos[0]); out = os.path.abspath(pos[1] if len(pos) > 1 else f"tali-{aid}.mp4")

src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
data = json.loads(re.search(r'id="data" data-keep>(.*?)</script>', src, re.S).group(1))
a = next(x for x in data["apts"] if x["id"] == aid)
photos = [os.path.join(ROOT, p) for n, p in enumerate(a.get("photos") or [], 1)
          if n not in skip and p.startswith("assets/") and os.path.exists(os.path.join(ROOT, p))][:3]
if not photos: sys.exit("no photos")
deal = "להשכרה" if a["deal"] == "rent" else "למכירה"
place = ", ".join(x for x in (a.get("hood"), a.get("city")) if x)
line2 = " · ".join(x for x in ((f"רחוב {a['street']}" if a.get("street") else ""), f"{a['rooms']:g} חדרים") if x)
facts = []
if a.get("size"): facts.append(f"{a['size']} מ״ר")
if a.get("floor") not in (None, ""):
    fl = "קומת קרקע" if a["floor"] == 0 and a.get("type") != "house" else (f"קומה {a['floor']}" + (f" מתוך {a['floors']}" if a.get("floors") else ""))
    if a["floor"] != 0 or "קומת קרקע" in (a.get("desc") or ""): facts.append(fl)
feats = [FEAT[f] for f in a.get("features") or [] if f in FEAT]
bul = ([" · ".join(facts)] if facts else []) + feats
groups = [bul[:3], bul[3:6]] if len(bul) > 3 else [bul, []]
price = f"{a['price']:,} ₪" + (" לחודש" if a["deal"] == "rent" else "") if a.get("price") else "מחיר לפי פנייה"
S = data["settings"]; phone = S.get("phone", "054-5980817"); lic = S.get("license", "3251245")

def band(lines, head=""):
    return '<div class="top">טלי גלנטר נדל״ן</div><div class="band">' + head + "".join(f"<h2>✔ {l}</h2>" for l in lines) + "</div>"
frames = {"o1": '<div class="top">טלי גלנטר נדל״ן</div><div class="band"><div class="tag">' + ("שכירות חדשה" if a["deal"] == "rent" else "חדש למכירה") +
               f'</div><h1>{place}</h1><h2>{line2}</h2></div>'}
if groups[0]: frames["o2"] = band(groups[0])
if groups[1]: frames["o3"] = band(groups[1])
frames["end"] = (f'<div class="end"><div class="tag" style="font-size:52px">{deal} · {place}</div>'
                 f'<h1 style="font-size:120px;color:#e3c27c;margin:30px 0">{price}</h1>'
                 f'<h2 style="font-size:60px;margin-bottom:90px">{" · ".join([f"{a["rooms"]:g} חדרים"] + facts[:1])}</h2>'
                 f'<h1 style="font-size:84px">טלי גלנטר נדל״ן</h1><h1 style="font-size:110px;direction:ltr;margin:30px 0 70px">{phone}</h1>'
                 f'<h2 style="font-size:40px;color:#aab3cc">טלי גלנטר · מתווכת · רישיון {lic}</h2></div>')
css = ('*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;background:transparent;font-family:"Open Sans","DejaVu Sans",sans-serif;direction:rtl;color:#fff}'
       '.band{position:absolute;left:0;right:0;bottom:0;padding:70px 70px 160px;background:linear-gradient(to top,rgba(10,16,35,.92) 0%,rgba(10,16,35,.75) 60%,rgba(10,16,35,0) 100%)}'
       '.tag{display:inline-block;background:#c9a14a;color:#111;font-weight:800;font-size:46px;padding:10px 28px;border-radius:10px;margin-bottom:26px}'
       'h1{font-size:92px;font-weight:800;line-height:1.1;margin-bottom:18px}h2{font-size:60px;font-weight:700;line-height:1.3}'
       '.top{position:absolute;top:110px;right:70px;font-size:40px;font-weight:700;background:rgba(10,16,35,.7);padding:12px 26px;border-radius:40px}'
       '.end{position:absolute;inset:0;background:#141b33;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:80px}')

W = tempfile.mkdtemp()
js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});"
      f"const F={json.dumps(frames, ensure_ascii=False)};const css={json.dumps(css)};"
      "for(const [k,v] of Object.entries(F)){await p.setContent(`<html><head><style>${css}</style></head><body>${v}</body></html>`);"
      f"await p.screenshot({{path:{json.dumps(W)}+'/'+k+'.png',omitBackground:true}});}}await b.close();}})();")
open(os.path.join(W, "mk.js"), "w").write(js)
subprocess.run(["node", os.path.join(W, "mk.js")], check=True, cwd=W)

overl = [k for k in ("o1", "o2", "o3") if k in frames]
D = 4.5 if len(overl) >= 3 else 6.5  # keep the video at 15s or more
segs = []
for i, ov in enumerate(overl):
    ph = photos[i % len(photos)]; s = os.path.join(W, f"s{i}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", str(D), "-i", ph, "-loop", "1", "-t", str(D), "-i", os.path.join(W, ov + ".png"),
                    "-filter_complex", "[0]scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,zoompan=z='min(1+0.0015*on,1.2)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=" + str(int(D * 30)) + ":s=1080x1920:fps=30[b];"
                    "[1]format=rgba,fade=in:st=0.3:d=0.5:alpha=1[t];[b][t]overlay=0:0,format=yuv420p",
                    "-t", str(D), "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", s], check=True)
    segs.append(s)
e = os.path.join(W, "end.mp4")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", "5", "-i", os.path.join(W, "end.png"), "-vf", "format=yuv420p,fps=30",
                "-t", "5", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", e], check=True)
segs.append(e)
inp = sum([["-i", s] for s in segs], [])
total = (D - 0.5) * (len(segs) - 1) + 5
fc, last = "", "0"
for i in range(1, len(segs)):
    lab = f"x{i}"; fc += f"[{last}][{i}]xfade=transition=fade:duration=0.5:offset={(D - 0.5) * i}[{lab}];"; last = lab
fc += f"[{last}]format=yuv420p[v]"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-f", "lavfi", "-t", str(total), "-i", "anullsrc=r=44100:cl=stereo",
                "-filter_complex", fc, "-map", "[v]", "-map", f"{len(segs)}:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                "-c:a", "aac", "-shortest", "-movflags", "+faststart", out], check=True)
print(out, f"{total:.0f}s", os.path.getsize(out))
