"""סרטון הצלחות – "כבר לא פנויות". 16.5 שניות, 1080x1920.
תמונות: קרוסלת העסקאות מדף הבית (d01..d16.jpg בתיקיית העבודה). מוזיקה: m.wav (שיר מבנק השירים, חתוך לקצב).
0.0–2.0   פתיחה: "כל הדירות בסרטון הזה" / "כבר לא פנויות."
2.0–9.7   הכרטיסים נוחתים על הפעימות לערימה על שולחן, מונה עסקאות למעלה
9.7–11.2  הערימה מתרחקת, "12 עסקאות" + "ועוד הרבה"
11.2–13.6 החתימה על החוזה במסך מלא: "החתימה הבאה – שלכם?"
13.6–16.5 סיום: "רק הצצה קטנה מהחלומות שכבר הגשמנו", טלפון ורישיון
python3 render.py still 1 3 6 ... | python3 render.py v <from> <to> out.mp4
"""
import cv2,numpy as np,sys,subprocess,json
W,H,FPS,DUR=1080,1920,30,16.5
GOLD=np.array([124,194,227],np.float32);INK=np.array([25,27,28],np.float32)
CFG=json.load(open('cfg.json'))            # {"beats":[...], "order":[["d01",1],...]}  1 = deal card, 0 = people photo
TX={k:cv2.imread(f't_{k}.png',cv2.IMREAD_UNCHANGED) for k in('hook1','hook2','cnt_lbl','total','more','next','end1','cta','stamp')}
NUM={n:cv2.imread(f't_n{n}.png',cv2.IMREAD_UNCHANGED) for n in range(0,13)}
def out(x): x=np.clip(x,0,1);return 1-(1-x)**4
def smooth(x): x=np.clip(x,0,1);return x*x*x*(x*(6*x-15)+10)
def back(x,s=1.7): x=np.clip(x,0,1);x-=1;return x*x*((s+1)*x+s)+1
gy,gx=np.mgrid[0:H,0:W].astype(np.float32)
# table: warm dark wood-ish gradient with soft spotlight
TABLE=np.clip(INK+np.array([10,16,22],np.float32)*np.exp(-(((gx-540)/700)**2+((gy-900)/900)**2))[...,None]*3.2,0,255).astype(np.uint8)
noise=(np.random.default_rng(1).standard_normal((H,W)).astype(np.float32)*4)[...,None]
TABLE=np.clip(TABLE+noise,0,255).astype(np.uint8)
def card(name,people):
    im=cv2.imread(name+'.jpg');h,w=im.shape[:2];s=800/max(h,w)*(1.08 if people else 1);im=cv2.resize(im,(int(w*s),int(h*s)),interpolation=cv2.INTER_CUBIC)
    b=26 if people else 8;bb=70 if people else 8          # polaroid border for people photos
    c=np.full((im.shape[0]+b+bb,im.shape[1]+2*b,3),246,np.uint8);c[b:b+im.shape[0],b:b+im.shape[1]]=im
    return c
rng=np.random.default_rng(7)
ITEMS=[]
for k,(nm,deal) in enumerate(CFG['order']):
    c=card(nm,not deal);ang=rng.uniform(-9,9);cx=540+rng.uniform(-150,150);cy=1010+rng.uniform(-170,170)
    ITEMS.append(dict(img=c,ang=ang,cx=cx,cy=cy,deal=deal,t=CFG['beats'][k]))
def place(fr,it,sc,alpha=1.,shadow=True):
    c=it['img'];h,w=c.shape[:2]
    M=cv2.getRotationMatrix2D((w/2,h/2),it['ang'],sc);M[0,2]+=it['cx']-w/2;M[1,2]+=it['cy']-h/2
    if shadow:
        Ms=M.copy();Ms[0,2]+=18*sc;Ms[1,2]+=26*sc
        sm=cv2.warpAffine(np.full((h,w),255,np.uint8),Ms,(W,H));sm=cv2.GaussianBlur(sm,(0,0),18).astype(np.float32)[...,None]/255*.55*alpha
        fr[:]=(fr*(1-sm)).astype(np.uint8)
    im=cv2.warpAffine(c,M,(W,H),flags=cv2.INTER_LINEAR);m=cv2.warpAffine(np.full((h,w),255,np.uint8),M,(W,H)).astype(np.float32)[...,None]/255*alpha
    fr[:]=(fr*(1-m)+im*m).astype(np.uint8)
def put(fr,k,y,a=1.,dy=0,img=None,sc=1.):
    if a<=0:return
    t=TX[k] if img is None else img
    if sc!=1:t=cv2.resize(t,None,fx=sc,fy=sc,interpolation=cv2.INTER_LINEAR)
    h,w=t.shape[:2];y=int(y+dy-h/2);x=(W-w)//2;y0=max(y,0);y1=min(y+h,H);x0=max(x,0);x1=min(x+w,W)
    if y1<=y0 or x1<=x0:return
    t=t[y0-y:y1-y,x0-x:x1-x];al=t[...,3:].astype(np.float32)/255*a
    fr[y0:y1,x0:x1]=np.clip(fr[y0:y1,x0:x1]*(1-al)+t[...,:3]*al,0,255).astype(np.uint8)
SIGN=cv2.imread(CFG['sign']+'.jpg')
def pile(t,cam=1.):
    fr=TABLE.copy()
    for it in ITEMS:
        dt=t-it['t']
        if dt<-.12:break
        p=np.clip((dt+.12)/.2,0,1)              # falls for 0.2s, lands on the beat
        sc=(1.9-0.9*out(p))*cam;a=min(1,p*3)
        if dt>0 and dt<.12:sc*=1+.03*np.sin(dt/.12*np.pi)    # bounce on landing
        it2=dict(it);it2['cx']=540+(it['cx']-540)*cam;it2['cy']=960+(it['cy']-960)*cam
        place(fr,it2,sc,a)
        if it['deal'] and 0<dt<.35:   # gold flash on landing
            fl=np.exp(-((gx-it2['cx'])**2+(gy-it2['cy'])**2)/(2*(300*cam)**2))*(1-dt/.35)*.35
            fr[:]=np.clip(fr+GOLD*fl[...,None],0,255).astype(np.uint8)
    return fr
def deals_landed(t):return sum(1 for it in ITEMS if it['deal'] and t>=it['t'])
def frame(t):
    if t<11.2:
        cam=1. if t<9.7 else 1-.42*smooth((t-9.7)/1.1)
        fr=pile(t,cam)
        if t>9.7:   # darken a bit for the total
            k=smooth((t-9.7)/.6)*.6;fr=(fr*(1-k)).astype(np.uint8)
        if t<2.0:
            fr=(fr*.55).astype(np.uint8)
            put(fr,'hook1',820,out(t/.4),(1-out(t/.4))*40)
            put(fr,'hook2',1010,out((t-.6)/.35),0,sc=1+.25*(1-out((t-.6)/.25)))
            if t>1.75:   # fade the hook away
                pass
        elif t<9.9:
            n=deals_landed(t);last=max([it['t'] for it in ITEMS if it['deal'] and t>=it['t']]+[0])
            pop=1+.18*np.exp(-(t-last)*9) if n else 1
            sh=np.clip(1-gy[:380]/380,0,1)[...,None]*.55;fr[:380]=(fr[:380]*(1-sh)).astype(np.uint8)
            put(fr,'cnt_lbl',105,1);put(fr,None,215,1,img=NUM[n],sc=pop)
        else:
            put(fr,None,820,out((t-9.85)/.3),img=NUM[12],sc=1.6+.2*(1-out((t-9.85)/.3)))
            put(fr,'total',1040,out((t-10.0)/.3),(1-out((t-10.0)/.3))*40)
            put(fr,'more',1200,out((t-10.3)/.3))
        if 10.95<t<11.2:
            k=smooth((t-10.95)/.25);fr=(fr*(1-k)+255*k).astype(np.uint8)
    elif t<13.6:
        h,w=SIGN.shape[:2];z=1+.07*(t-11.2);s=max(W/w,H/h)*z
        A=np.float32([[s,0,W/2-s*w/2],[0,s,H/2-s*h*.45]]);fr=cv2.warpAffine(SIGN,A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
        k=1-smooth((t-11.2)/.3);fr=np.clip(fr*(1-k)+255*k,0,255).astype(np.uint8)
        sh=np.clip((gy-1250)/300,0,1)[...,None]*.85;fr=(fr*(1-sh)+INK*sh).astype(np.uint8)
        put(fr,'next',1560,out((t-11.55)/.4),(1-out((t-11.55)/.4))*50)
    else:
        fr=TABLE.copy();k=smooth((t-13.6)/.35)
        if k<1:
            prev=frame(13.599);fr=(prev*(1-k)+fr*k).astype(np.uint8)
        put(fr,'stamp',560,out((t-13.75)/.3),0,sc=1+.6*(1-out((t-13.75)/.22)))
        put(fr,'end1',880,out((t-14.1)/.4),(1-out((t-14.1)/.4))*40)
        put(fr,'cta',1260,out((t-14.45)/.4),(1-out((t-14.45)/.4))*50)
    vig=(1-.25*np.clip(np.hypot((gx-W/2)/W,(gy-H/2)/H)*1.5-.35,0,1))[...,None]
    fr=np.clip(fr*vig,0,255).astype(np.uint8)
    if t>DUR-.35:fr=(fr*np.clip((DUR-t)/.35,0,1)).astype(np.uint8)
    return fr
if __name__=='__main__':
    if sys.argv[1]=='still':
        L=[float(x) for x in sys.argv[2:]];cv2.imwrite('still.jpg',np.hstack([cv2.resize(frame(t),(360,640),interpolation=cv2.INTER_AREA) for t in L]))
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(cv2.cvtColor(frame(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close();p.wait()
