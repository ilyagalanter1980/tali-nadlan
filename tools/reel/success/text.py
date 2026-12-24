"""סרטון הצלחות – כיתובים (t_*.png, t_n0..t_n12.png). גופנים מ-node_modules/@fontsource (heebo, frank-ruhl-libre)."""
import base64,glob
from playwright.sync_api import sync_playwright
def ff(name,fam,w):
    o=''
    for sub,r in(('hebrew','U+0590-05FF,U+20AA,U+FB1D-FB4F'),('latin','U+0000-00FF,U+2000-206F,U+20AC')):
        p=glob.glob(f'node_modules/@fontsource/{fam}/files/{fam}-{sub}-{w}-normal.woff2')[0]
        o+=f"@font-face{{font-family:{name};font-weight:{w};unicode-range:{r};src:url(data:font/woff2;base64,{base64.b64encode(open(p,'rb').read()).decode()})}}"
    return o
css=''.join(ff('H','heebo',w) for w in(400,700,900))+''.join(ff('F','frank-ruhl-libre',w) for w in(500,700,900))
css+='*{margin:0;box-sizing:border-box}body{direction:rtl;background:transparent;text-align:center}'
G='#e3c27c';C='#f4efe6'
SH='text-shadow:0 6px 24px rgba(0,0,0,.6)'
T={
'hook1':(1080,180,f'<div style="font:700 86px/1.6 H;color:{C};{SH}">כל הדירות בסרטון הזה</div>'),
'hook2':(1080,230,f'<div style="font:900 150px/1.45 F;color:{G};{SH}">כבר לא פנויות.</div>'),
'cnt_lbl':(1080,110,f'<div style="font:700 52px/2 H;color:{C}">עסקאות שכבר סגרנו</div>'),
'total':(1080,150,f'<div style="font:900 104px/1.4 F;color:{C};{SH}">עסקאות שנסגרו</div>'),
'more':(1080,110,f'<div style="font:400 56px/1.9 H;color:{G};{SH}">ועכשיו – התור שלכם</div>'),
'next':(1080,260,f'<div style="font:900 128px/1.1 F;color:{C};{SH}">החתימה הבאה<br><span style="color:{G}">– שלכם?</span></div>'),
'stamp':(700,260,f'<div style="display:inline-block;margin-top:30px;border:9px solid {G};color:{G};font:900 120px/1 F;padding:22px 50px;border-radius:24px;transform:rotate(-6deg)">נמכר!</div>'),
'end1':(1080,300,f'<div style="font:700 74px/1.35 F;color:{C}">רק הצצה קטנה<br>מהחלומות שכבר הגשמנו</div>'),
'cta':(1080,520,f'<div style="font:400 50px/1.5 H;color:#cfc6b6">רוצים למכור או להשכיר?</div><div style="font:700 66px/1.5 F;color:{C};margin-top:16px">טלי גלנטר נדל״ן</div><div style="font:900 128px/1.3 H;color:{G};direction:ltr">054-5980817</div><div style="font:400 40px/1.6 H;color:#a9a294">טלי גלנטר, מתווכת, רישיון 3251245</div>'),
}
for n in range(0,13):
    T[f'n{n}']=(600,250,f'<div style="font:900 220px/1.1 F;color:{G};{SH}">{n}</div>')
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    for k,(w,h,x) in T.items():
        pg=b.new_page(viewport=dict(width=w,height=h));pg.set_content(f'<style>{css}</style>{x}');pg.evaluate('document.fonts.ready');pg.wait_for_timeout(100)
        pg.screenshot(path=f't_{k}.png',omit_background=True);pg.close()
