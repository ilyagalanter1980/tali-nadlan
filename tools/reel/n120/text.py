"""נכס 120 – "מה מחכה מאחורי הדלת?": מצייר את הכיתובים כתמונות שקופות t_*.png."""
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
G='#e3c27c';C='#f2f0ea';N='#1a2443'
SH='text-shadow:0 4px 18px rgba(10,16,35,.55),0 1px 3px rgba(10,16,35,.6)'
T={
'hook':(1080,440,f'<div style="font:900 132px/1.05 F;color:{C};padding-top:20px">מה מחכה<br><span style="color:{G}">מאחורי הדלת?</span></div>'),
'pill':(1080,200,f'<div style="display:inline-block;margin-top:30px;background:{N};color:{C};font:700 52px/1 H;padding:30px 44px;border-radius:14px">למכירה <span style="color:{G}">|</span> הנביאים, רובע י׳, אשדוד</div>'),
'kitchen':(700,410,f'<div style="font:900 180px/1.08 F;color:{N};padding-top:10px">מטבח<br>משודרג</div>'),
'sky1':(1080,230,f'<div style="font:900 172px/1.2 F;color:{C};{SH}">שקטה ועורפית</div>'),
'sky2':(1080,120,f'<div style="font:700 70px/1.5 H;color:{C};{SH}">קומה 3 מתוך 3</div>'),
'wall':(900,420,f'<div style="font:900 168px/1.0 F;color:{N}">מזגן<br>בכל חדר</div>'),
'floor':(1400,200,f'<div style="font:900 150px/1.25 F;color:{N};white-space:nowrap">3 חדרים · 83 מ״ר</div>'),
'bonus':(1080,250,f'<div style="font:900 220px/1.1 F;color:{G}">בונוס</div>'),
'bonus2':(1080,170,f'<div style="font:700 74px/1.15 H;color:{C}">אפשרות לתוספת בנייה</div>'),
'bonus3':(1080,140,f'<div style="font:400 40px/1.45 H;color:#aab3cc">השכן כבר ביצע תוספת<br>בכפוף לבדיקה תכנונית ואישורים</div>'),
'price':(1080,250,f'<div style="font:900 176px/1.25 F;color:{G};direction:ltr"><span style="font-size:116px">₪</span> 1,560,000</div>'),
'det':(1080,250,f'<div style="font:700 56px/1.5 H;color:{C}">3 חדרים · 83 מ״ר · קומה 3 מתוך 3<br><span style="font-weight:400">הנביאים, רובע י׳, אשדוד</span></div>'),
'inv':(1080,120,f'<div style="display:inline-block;margin-top:14px;border:3px solid {G};color:{G};font:700 46px/1 H;padding:20px 34px;border-radius:60px">מושכרת כעת · מתאימה גם למשקיעים</div>'),
'cta':(1080,430,f'<div style="font:700 62px/1.2 F;color:{C}">טלי גלנטר נדל״ן</div><div style="font:900 128px/1.35 H;color:{C};direction:ltr">054-5980817</div><div style="font:400 40px/1.6 H;color:#aab3cc">טלי גלנטר, מתווכת, רישיון 3251245</div>'),
}
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    for k,(w,h,x) in T.items():
        pg=b.new_page(viewport=dict(width=w,height=h));pg.set_content(f'<style>{css}</style>{x}');pg.evaluate('document.fonts.ready');pg.wait_for_timeout(150)
        pg.screenshot(path=f't_{k}.png',omit_background=True);pg.close()
