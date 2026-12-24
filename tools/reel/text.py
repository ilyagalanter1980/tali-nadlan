"""מצייר את הכיתובים כתמונות שקופות t_*.png (גופנים: Frank Ruhl Libre, Heebo)."""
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
G='#e3c27c';C='#f2f0ea'
T={
'hook':(1080,520,f'<div style="font:900 148px/1.02 F;color:{C};padding-top:30px">חכו<br><span style="color:{G}">שהאור יידלק</span></div>'),
'hook2':(1080,200,f'<div style="font:700 50px/1.2 H;color:{C};padding-top:50px">שלוש מנורות. דירה אחת.</div>'),
'pill':(1080,220,f'<div style="display:inline-block;margin-top:30px;background:#1a2443;color:{C};font:700 54px/1 H;padding:32px 46px;border-radius:14px">למכירה <span style="color:{G}">|</span> רובע י״א, אשדוד</div>'),
'island':(470,760,'<div style="color:#1a2443;padding-top:36px"><div style="font:900 370px/.84 F">3</div><div style="font:900 150px/.95 F">חדרים</div><div style="font:700 104px/1.35 H">93 מ״ר</div></div>'),
'balcony':(1000,330,'<div style="font:900 330px/1 F;color:#1a2443">מרפסת</div>'),
'ren1':(1060,260,f'<div style="font:900 250px/1 F;color:#1a2443">משופצת</div>'),
'ren2':(1060,260,f'<div style="font:900 250px/1 F;color:#1a2443">מהיסוד</div>'),
'floor':(1060,190,'<div style="font:900 150px/1.15 F;color:#1a2443">קומה 5 עם מעלית</div>'),
'price':(1080,260,f'<div style="font:900 186px/1.2 F;color:{G};direction:ltr"><span style="font-size:120px">₪</span> 1,795,000</div>'),
'det':(1080,230,f'<div style="font:700 58px/1.5 H;color:{C}">3 חדרים, 93 מ״ר, קומה 5 מתוך 7<br><span style="font-weight:400">הר כנען, רובע י״א, אשדוד</span></div>'),
'cta':(1080,470,f'<div style="font:700 62px/1.2 F;color:{C}">טלי גלנטר נדל״ן</div><div style="font:900 128px/1.35 H;color:{C};direction:ltr">054-5980817</div><div style="font:400 40px/1.6 H;color:#aab3cc">טלי גלנטר, מתווכת, רישיון 3251245</div>'),
}
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    for k,(w,h,x) in T.items():
        pg=b.new_page(viewport=dict(width=w,height=h));pg.set_content(f'<style>{css}</style>{x}');pg.evaluate('document.fonts.ready');pg.wait_for_timeout(120)
        pg.screenshot(path=f't_{k}.png',omit_background=True);pg.close()
