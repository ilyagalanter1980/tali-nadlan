"""נכס 124 (השכרה, לדוברי רוסית) – כיתובים ברוסית (t_*.png). גופן Rubik (עברית+קירילית) מ-node_modules/@fontsource/rubik."""
import base64,glob
from playwright.sync_api import sync_playwright
def ff(name,fam,w):
    o=''
    for sub,r in(('cyrillic','U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116'),('hebrew','U+0590-05FF,U+20AA,U+FB1D-FB4F'),('latin','U+0000-00FF,U+2000-206F,U+20AC')):
        p=glob.glob(f'node_modules/@fontsource/{fam}/files/{fam}-{sub}-{w}-normal.woff2')[0]
        o+=f"@font-face{{font-family:{name};font-weight:{w};unicode-range:{r};src:url(data:font/woff2;base64,{base64.b64encode(open(p,'rb').read()).decode()})}}"
    return o
css=''.join(ff('R','rubik',w) for w in(400,500,700,900))
css+='*{margin:0;box-sizing:border-box}body{background:transparent;text-align:center}'
G='#e3c27c';C='#f4efe6';N='#1a2443'
SH='text-shadow:0 4px 18px rgba(0,0,0,.55)'
T={
'hook':(1080,330,f'<div style="font:900 120px/1.25 R;color:{C};{SH}">Ключи уже<br><span style="color:{G}">ждут вас</span></div>'),
'sub':(1080,100,f'<div style="font:500 50px/1.8 R;color:#cfc6b6">Аренда · Ашдод, квартал 13</div>'),
'ac':(1100,220,f'<div style="font:900 118px/1.7 R;color:{N};white-space:nowrap">Кондиционеры</div>'),
'room':(1100,220,f'<div style="font:900 112px/1.8 R;color:{N};white-space:nowrap">4 комнаты · 100 м²</div>'),
'quiet':(1100,360,f'<div style="font:900 100px/1.6 R;color:{N};white-space:nowrap">Тихое<br>прекрасное место</div>'),
'entry':(1100,220,f'<div style="font:900 140px/1.5 R;color:{N};white-space:nowrap">Въезд сразу</div>'),
'price':(1000,200,f'<div style="font:900 130px/1.4 R;color:{G}"><span style="direction:ltr;unicode-bidi:isolate">5 200 ₪</span> <span style="font-size:70px">/ мес.</span></div>'),
'det':(1000,250,f'<div style="font:500 50px/1.6 R;color:{C}">Аренда · 4 комнаты · первый этаж<br>Большие спальни · спальня с санузлом<br><span style="color:#cfc6b6">ул. Шауль а-Мелех, квартал 13, Ашдод</span></div>'),
'cta':(1000,330,f'<div style="font:700 60px/1.5 R;color:{C}">Тали Галантер · недвижимость</div><div style="font:900 118px/1.25 R;color:{G}">054-5980817</div><div style="font:400 38px/1.6 R;color:#b9b3a6">Тали Галантер, маклер, лицензия 3251245</div>'),
}
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    for k,(w,h,x) in T.items():
        pg=b.new_page(viewport=dict(width=w,height=h));pg.set_content(f'<style>{css}</style>{x}');pg.evaluate('document.fonts.ready');pg.wait_for_timeout(100)
        pg.screenshot(path=f't_{k}.png',omit_background=True);pg.close()
