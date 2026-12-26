"""נכס 124 (השכרה, ברוסית), "Ключи уже ждут вас" – 17 שניות, 1080x1920. שיר vocal-7 (110 BPM): מעברים על הפעימות.
A 0-T1     חור מנעול זהוב על רקע כהה, בפנים המטבח; השאלה מעליו; החור גדל וממלא את המסך
B T1-T2    החדר הריק עם החלון (p2): "Кондиционеры" על הקיר, "4 комнаты · 100 м²" על הרצפה
C T2-T3    המטבח (p1): "Тихое прекрасное место" על הקיר מעל הארונות
D T3-T4    המסדרון עם הדלת (p3): "Въезд сразу" על הרצפה, טיסה אל זכוכית הדלת
E T4-17    סיום: מחיר לחודש, פרטים, טלפון ורישיון
תיקיית עבודה: p1..p3.jpg, t_*.png (text.py)
python3 render.py still 0.5 2.6 ...  |  python3 render.py v <from> <to> out.mp4
"""
import cv2,numpy as np,sys,subprocess
W,H,FPS,DUR=1080,1920,30,17.0
BEAT=60/110.0;T1=3.0;T2=T1+7*BEAT;T3=T2+6*BEAT;T4=T3+5*BEAT
NAVY=np.array([67,36,26],np.float32);GOLD=(124,194,227)
def out(x): x=np.clip(x,0,1);return 1-(1-x)**4
def smooth(x): x=np.clip(x,0,1);return x*x*x*(x*(6*x-15)+10)
def inq(x): x=np.clip(x,0,1);return x**2.4
P1,P2,P3=[cv2.imread(f'p{i}.jpg') for i in(1,2,3)]   # 900x1600
TX={k:cv2.imread(f't_{k}.png',cv2.IMREAD_UNCHANGED) for k in['hook','sub','ac','room','quiet','entry','price','det','cta']}
gy,gx=np.mgrid[0:H,0:W].astype(np.float32)
S0=H/1600
def put(fr,k,cx,cy,a=1.,sc=1.):
    if a<=0:return
    t=TX[k]
    if sc!=1:t=cv2.resize(t,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
    h,w=t.shape[:2];x=int(cx-w/2);y=int(cy-h/2);x0,y0=max(x,0),max(y,0);x1,y1=min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0:return
    t=t[y0-y:y1-y,x0-x:x1-x];al=t[...,3:].astype(np.float32)/255*a
    fr[y0:y1,x0:x1]=np.clip(fr[y0:y1,x0:x1]*(1-al)+t[...,:3]*al,0,255).astype(np.uint8)
def warp_text(img,k,quad,prog,op=.92,lo=.75,fade=1.):
    """כיתוב 'צבוע' על משטח, נחשף משמאל לימין (כתב רוסי)"""
    if prog<=0 or fade<=0:return img
    t=TX[k].copy();h,w=t.shape[:2]
    e=prog*(w+160)-160;xs=np.arange(w);t[...,3]=(t[...,3]*np.clip((e-xs)/160+1,0,1)[None]).astype(np.uint8)
    quad=np.float32(quad);Q=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),quad)
    x0,y0=np.floor(quad.min(0)).astype(int);x1,y1=np.ceil(quad.max(0)).astype(int)
    x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,W),min(y1,H)
    if x1<=x0 or y1<=y0:return img
    Q=np.array([[1,0,-x0],[0,1,-y0],[0,0,1]])@Q
    t=cv2.warpPerspective(t,Q,(x1-x0,y1-y0),flags=cv2.INTER_AREA)
    a=t[...,3:].astype(np.float32)/255*op*fade;r=img[y0:y1,x0:x1].astype(np.float32)
    c=t[...,:3].astype(np.float32)*np.clip(r.mean(2,keepdims=True)/215,lo,1.15)
    img[y0:y1,x0:x1]=np.clip(r*(1-a)+c*a,0,255).astype(np.uint8);return img
def cam(img,cx,cy,s):
    s=max(s,S0);cx=np.clip(cx,W/2/s,900-W/2/s);cy=np.clip(cy,H/2/s,1600-H/2/s)
    A=np.float32([[s,0,W/2-s*cx],[0,s,H/2-s*cy]]);return cv2.warpAffine(img,A,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT),A
def mapq(A,q):q=np.float32(q);return q@A[:,:2].T+A[:,2]
def keyhole_mask(sc):
    m=np.zeros((H,W),np.uint8);cx,cy=540,900
    r=int(150*sc);cv2.circle(m,(cx,cy),r,255,-1,cv2.LINE_AA)
    pts=np.int32([[cx-60*sc,cy+60*sc],[cx+60*sc,cy+60*sc],[cx+120*sc,cy+420*sc],[cx-120*sc,cy+420*sc]])
    cv2.fillConvexPoly(m,pts,255,cv2.LINE_AA);return m
BG=None
def frame(t):
    global BG
    if t<T1:    # A: keyhole
        if BG is None:
            BG=np.zeros((H,W,3),np.uint8);BG[:]=NAVY.astype(np.uint8)
            n=np.random.default_rng(3).normal(0,1,(H,W)).astype(np.float32);n=cv2.GaussianBlur(n,(0,0),1.2)
            BG=np.clip(BG+n[...,None]*4,0,255).astype(np.uint8)
        z=inq((t-2.35)/(T1-2.35));sc=1+14*z
        inside,_=cam(P1,450,700,S0*(1.15-.1*t/T1))
        m=keyhole_mask(sc).astype(np.float32)[...,None]/255
        glow=cv2.GaussianBlur(keyhole_mask(sc*1.04),(0,0),18).astype(np.float32)[...,None]/255*.6
        fr=(BG*(1-m)+inside*m).astype(np.float32)
        fr=fr+np.array(GOLD,np.float32)*glow*(1-m)*.8
        if z<.2:
            edge=cv2.Canny(keyhole_mask(sc),50,150);edge=cv2.dilate(edge,np.ones((3,3)))[...,None]/255.
            fr=fr*(1-edge)+np.array(GOLD,np.float32)*edge
        fr=np.clip(fr,0,255).astype(np.uint8)
        a=out((t-.15)/.45)*(1-smooth((t-2.3)/.3));put(fr,'hook',W/2,380,a,sc=1+.08*(1-out((t-.15)/.4)))
        put(fr,'sub',W/2,1500,out((t-.6)/.4)*(1-smooth((t-2.3)/.3)))
    elif t<T2:  # B: empty room
        u=(t-T1)/(T2-T1);fr,A=cam(P2,460,860-60*u,S0*(1.12+.1*u))
        warp_text(fr,'ac',mapq(A,[[440,385],[850,385],[850,555],[440,555]]),out((t-T1-.35)/.7),.92,.85)
        warp_text(fr,'room',mapq(A,[[190,1130],[720,1130],[800,1390],[110,1390]]),out((t-T1-1.4)/.8),.9,.8)
        if t<T1+.25:g=1-smooth((t-T1)/.25);fr=np.clip(fr*(1-g)+255*g,0,255).astype(np.uint8)
    elif t<T3:  # C: kitchen
        u=(t-T2)/(T3-T2);fr,A=cam(P1,450,760+40*u,S0*(1.25-.08*u))
        warp_text(fr,'quiet',mapq(A,[[90,215],[850,215],[850,440],[90,440]]),out((t-T2-.3)/.9),.92,.85)
    elif t<T4:  # D: corridor + door, fly into the door glass
        z=inq((t-(T4-.75))/.75);u=(t-T3)/(T4-T3)
        s=S0*(1.1+.1*u)*(1+9*z);cx=450+(462-450)*z;cy=820+(770-820)*z
        fr,A=cam(P3,cx,cy,s)
        warp_text(fr,'entry',mapq(A,[[170,1200],[690,1200],[750,1420],[110,1420]]),out((t-T3-.25)/.7),.92,.8,1-smooth((t-(T4-.7))/.25))
        if t>T4-.2:g=smooth((t-(T4-.2))/.2);fr=(fr*(1-g)+NAVY*g).astype(np.uint8)
    else:       # E: end card
        fr=np.zeros((H,W,3),np.uint8);fr[:]=NAVY.astype(np.uint8)
        b,_=cam(P2,460,800,S0*1.1);b=cv2.GaussianBlur(b,(0,0),20);fr=(b*.22+fr*.78).astype(np.uint8)
        m=keyhole_mask(.55).astype(np.float32)[...,None]/255;fr=(fr*(1-m*.35)+np.array(GOLD,np.float32)*m*.35*out((t-T4)/.4)).astype(np.uint8)
        put(fr,'price',W/2,640,out((t-T4-.1)/.35),sc=1+.15*(1-out((t-T4-.1)/.3)))
        put(fr,'det',W/2,850,out((t-T4-.4)/.35))
        put(fr,'cta',W/2,1230,out((t-T4-.8)/.4))
    vig=(1-.2*np.clip(np.hypot((gx-W/2)/W,(gy-H/2)/H)*1.5-.35,0,1))[...,None]
    fr=np.clip(fr*vig,0,255).astype(np.uint8)
    if t>DUR-.3:fr=(fr*np.clip((DUR-t)/.3,0,1)).astype(np.uint8)
    return fr
if __name__=='__main__':
    if sys.argv[1]=='still':
        L=[float(x) for x in sys.argv[2:]];cv2.imwrite('still.jpg',np.hstack([cv2.resize(frame(t),(360,640),interpolation=cv2.INTER_AREA) for t in L]))
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(cv2.cvtColor(frame(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close();p.wait()
