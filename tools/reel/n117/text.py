"""נכס 117 – כיתובים (t_*.png). גופנים מ-node_modules/@fontsource (heebo, frank-ruhl-libre)."""
import base64,glob
from playwright.sync_api import sync_playwright
def ff(name,fam,w):
    o=''
    for sub,r in(('hebrew','U+0590-05FF,U+20AA,U+FB1D-FB4F'),('latin','U+0000-00FF,U+2000-206F,U+20AC,U+25B2')):
        p=glob.glob(f'node_modules/@fontsource/{fam}/files/{fam}-{sub}-{w}-normal.woff2')[0]
        o+=f"@font-face{{font-family:{name};font-weight:{w};unicode-range:{r};src:url(data:font/woff2;base64,{base64.b64encode(open(p,'rb').read()).decode()})}}"
    return o
css=''.join(ff('H','heebo',w) for w in(400,700,900))+''.join(ff('F','frank-ruhl-libre',w) for w in(500,700,900))
css+='*{margin:0;box-sizing:border-box}body{direction:rtl;background:transparent;text-align:center}'
G='#e3c27c';C='#f4efe6';N='#1a2443'
SH='text-shadow:0 4px 18px rgba(0,0,0,.55)'
T={
'hook':(1100,420,f'<div style="font:900 150px/1.3 F;color:{N};white-space:nowrap">איפה שותים<br>קפה של בוקר?</div>'),
'sky1':(1100,240,f'<div style="font:900 150px/1.5 F;color:{N};white-space:nowrap">מרפסת 14 מ״ר</div>'),
'sky2':(1100,380,f'<div style="font:900 118px/1.4 F;color:{N};white-space:nowrap">נוף לפינה<br>ירוקה ושקטה</div>'),
'wall':(1000,380,f'<div style="font:900 140px/1.35 F;color:{N};white-space:nowrap">4 חדרים<br>114 מ״ר</div>'),
'sky3':(1100,400,f'<div style="font:900 120px/1.4 F;color:{N};white-space:nowrap">ממ״ד מקורי<br>מהקבלן</div>'),
'sky4':(1100,240,f'<div style="font:900 130px/1.5 F;color:{N};white-space:nowrap">בניין עם מעלית</div>'),
'price':(1000,190,f'<div style="font:900 136px/1.35 F;color:{G};direction:ltr">₪1,940,000</div>'),
'det':(1000,180,f'<div style="font:700 52px/1.6 H;color:{C}">4 חדרים · רובע י״ג<br>המלך יהויכין, אשדוד</div>'),
'cta':(1000,330,f'<div style="font:700 62px/1.5 F;color:{C}">טלי גלנטר נדל״ן</div><div style="font:900 118px/1.25 H;color:{G};direction:ltr">054-5980817</div><div style="font:400 38px/1.6 H;color:#b9b3a6">טלי גלנטר, מתווכת, רישיון 3251245</div>'),
}
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    for k,(w,h,x) in T.items():
        pg=b.new_page(viewport=dict(width=w,height=h));pg.set_content(f'<style>{css}</style>{x}');pg.evaluate('document.fonts.ready');pg.wait_for_timeout(100)
        pg.screenshot(path=f't_{k}.png',omit_background=True);pg.close()
