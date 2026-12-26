"""נכס 121, "עולים לקומה האחרונה?" – 17 שניות, 1080x1920, 120 BPM (מעברים על 3.0, 6.0, 9.0, 12.0).
A 0-3.0    דלתות מעלית סגורות, הצג סופר 1→8, "עולים לקומה האחרונה?"
B 3.0-6.0  דינג, הדלתות נפתחות לפינת האוכל (p1), "4 חדרים · 90 מ״ר" על קיר העץ
C 6.0-9.0  הדלתות נסגרות ונפתחות למטבח (p2), "משופצת מהיסוד" על הרצפה
D 9.0-12.0 חדר השינה (p3, תמונה רחבה, פנורמה), "מעלית · נגישות · מיזוג" על הקיר
E 12.0-13.5 המקלחת (p4), "כולל מחסן" על הרצפה
F 13.5-17  הדלתות נסגרות, שלט על הדלתות: מחיר, פרטים, טלפון ורישיון
תיקיית עבודה: p1..p4.jpg, t_*.png (text.py)
python3 render.py still 0.5 2.6 ...  |  python3 render.py v <from> <to> out.mp4
"""
import cv2,numpy as np,sys,subprocess
W,H,FPS,DUR=1080,1920,30,17.0
NAVY=np.array([67,36,26],np.float32);GOLD=np.array([124,194,227],np.float32)
def out(x): x=np.clip(x,0,1);return 1-(1-x)**4
def smooth(x): x=np.clip(x,0,1);return x*x*x*(x*(6*x-15)+10)
def inq(x): x=np.clip(x,0,1);return x**2.2
P=[cv2.imread(f'p{i}.jpg') for i in(1,2,3,4)]
TX={k:cv2.imread(f't_{k}.png',cv2.IMREAD_UNCHANGED) for k in['hook','sub','wall','floor','room','bath','price','det','cta','arrow']+[f'n{i}' for i in range(1,9)]}
gy,gx=np.mgrid[0:H,0:W].astype(np.float32)
def put(fr,k,cx,cy,a=1.,sc=1.,img=None):
    if a<=0:return
    t=TX[k] if img is None else img
    if sc!=1:t=cv2.resize(t,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
    h,w=t.shape[:2];x=int(cx-w/2);y=int(cy-h/2);x0,y0=max(x,0),max(y,0);x1,y1=min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0:return
    t=t[y0-y:y1-y,x0-x:x1-x];al=t[...,3:].astype(np.float32)/255*a
    fr[y0:y1,x0:x1]=np.clip(fr[y0:y1,x0:x1]*(1-al)+t[...,:3]*al,0,255).astype(np.uint8)
def warp_text(img,k,quad,prog,op=.92,lo=.6):
    """כיתוב 'צבוע' על משטח בתמונה (quad בקואורדינטות המסך), נחשף משמאל לימין כמו מכחול"""
    if prog<=0:return img
    t=TX[k].copy();h,w=t.shape[:2]
    e=w-prog*(w+160);xs=np.arange(w);t[...,3]=(t[...,3]*np.clip((xs-e)/160,0,1)[None]).astype(np.uint8)
    quad=np.float32(quad);Q=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),quad)
    x0,y0=np.floor(quad.min(0)).astype(int);x1,y1=np.ceil(quad.max(0)).astype(int)
    x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,W),min(y1,H)
    if x1<=x0 or y1<=y0:return img
    Q=np.array([[1,0,-x0],[0,1,-y0],[0,0,1]])@Q
    t=cv2.warpPerspective(t,Q,(x1-x0,y1-y0),flags=cv2.INTER_AREA)
    a=t[...,3:].astype(np.float32)/255*op;r=img[y0:y1,x0:x1].astype(np.float32)
    c=t[...,:3].astype(np.float32)*np.clip(r.mean(2,keepdims=True)/215,lo,1.15)
    img[y0:y1,x0:x1]=np.clip(r*(1-a)+c*a,0,255).astype(np.uint8);return img
def cam(img,cx,cy,s):
    A=np.float32([[s,0,W/2-s*cx],[0,s,H/2-s*cy]]);return cv2.warpAffine(img,A,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT),A
def mapq(A,q):q=np.float32(q);return q@A[:,:2].T+A[:,2]
# ---------- elevator doors (brushed steel)
rng=np.random.default_rng(7)
def steel(w,h,seed):
    r=np.random.default_rng(seed);n=r.normal(0,1,(h,w)).astype(np.float32)
    n=cv2.GaussianBlur(n,(1,0),sigmaX=.6,sigmaY=60);n=n/np.abs(n).max()
    x=np.linspace(0,1,w)[None];y=np.linspace(0,1,h)[:,None]
    base=158+22*np.sin(x*np.pi)+10*(1-y)          # soft roll-off to the edges
    band=26*np.exp(-((x*.8+y*.5-.62)/.09)**2)       # diagonal reflection
    g=base+band+n*9
    im=np.stack([g*1.0,g*1.0,g*1.03],-1)
    return np.clip(im,0,255).astype(np.uint8)
DL=steel(W//2,H,1);DR=steel(W//2,H,2)[:, ::-1].copy()
for D,edge in((DL,W//2-1),(DR,0)):
    cv2.line(D,(edge,0),(edge,H),(55,55,58),5);cv2.line(D,(abs(edge-6),0),(abs(edge-6),H),(215,215,218),2)
FRAME=np.zeros((H,W,3),np.uint8);FRAME[:]=(28,26,24)
def panel(fr,n,a=1.,arrow=True):
    """צג קומות מעל הדלתות"""
    x0,x1,y0,y1=360,720,60,250
    roi=fr[y0:y1,x0:x1].astype(np.float32);fr[y0:y1,x0:x1]=(roi*(1-.92*a)+np.array([12,10,10])*.92*a).astype(np.uint8)
    cv2.rectangle(fr,(x0,y0),(x1,y1),(90,90,95),3,cv2.LINE_AA)
    if n:put(fr,f'n{n}',590,158,a)
    if arrow:put(fr,'arrow',455,150,a)
def doors(fr,k):
    """k=0 פתוחות, 1 סגורות"""
    if k<=0:return fr
    off=int(round((1-k)*W/2))
    fr=fr.copy()
    if off<W//2:
        fr[:,0:W//2-off]=DL[:,off:]
        fr[:,W//2+off:]=DR[:,:W//2-off]
        # shadow on the room near the opening edges
        if off>0:
            for xe,dirn in((W//2-off,1),(W//2+off,-1)):
                xs=np.arange(W);s=np.clip(1-(xs-xe)*dirn/80,0,1)*(((xs-xe)*dirn)>0)*.45
                fr[:]=(fr*(1-s[None,:,None])).astype(np.uint8)
    return fr
# door timing: (close_start, close_end=beat, open_end)
CUTS=[(5.72,6.0,6.34),(8.72,9.0,9.34),(11.72,12.0,12.34)]
def doork(t):
    if t<3.0:return 1.
    if t<3.42:return 1-smooth((t-3.0)/.42)
    for a,b,c in CUTS:
        if a<=t<b:return inq((t-a)/(b-a))
        if b<=t<c:return 1-smooth((t-b)/(c-b))
    if t>=13.2:return min(1,inq((t-13.2)/.3)) if t<13.5 else 1.
    return 0.
def room(t):
    if t<6.0:   # dining – slow push toward the wall
        u=(t-3.0)/3;s=1.2*(1.0+.08*u);fr,A=cam(P[0],545,870-40*u,s)
        q=mapq(A,[[300,420],[880,420],[880,600],[300,600]]);warp_text(fr,'wall',q,out((t-3.55)/.9),.97,1.0)
    elif t<9.0:  # kitchen – walk in
        u=(t-6.0)/3;s=1.2*(1.0+.12*u);fr,A=cam(P[1],520,880-30*u,s)
        q=mapq(A,[[310,1110],[640,1110],[790,1420],[230,1420]]);warp_text(fr,'floor',q,out((t-6.5)/.9))
    elif t<12.0: # bedroom – pan across the wide photo
        u=smooth((t-9.0)/3);s=1.8*(1.0+.03*u);fr,A=cam(P[2],1060-300*u,540,s)
        q=mapq(A,[[640,190],[990,190],[990,390],[640,390]]);warp_text(fr,'room',q,out((t-9.5)/1.0),.9)
    else:        # bathroom
        u=(t-12.0)/1.5;s=1.2*(1.0+.07*u);fr,A=cam(P[3],480,900-40*u,s)
        q=mapq(A,[[230,1240],[600,1240],[660,1480],[170,1480]]);warp_text(fr,'bath',q,out((t-12.3)/.7))
    return fr
END=None
def frame(t):
    global END
    k=doork(t)
    if t<3.0 or t>=13.5:
        fr=doors(FRAME,1.)
    else:
        fr=doors(room(t),k)
    if t<3.42:     # elevator ride
        n=0 if t<.35 else min(8,1+int((t-.35)/.3))
        shake=int(2*np.sin(t*53)) if t<2.9 else 0
        if shake:fr=np.roll(fr,shake,0)
        panel(fr,n,1-smooth((t-3.0)/.3) if t>3 else 1,arrow=t<2.85)
        if t<3.0:
            a=out((t-.15)/.4)*(1-smooth((t-2.75)/.25));put(fr,'hook',W/2,860,a)
            put(fr,'sub',W/2,1080,out((t-2.45)/.25)*(1-smooth((t-2.85)/.15)))
        if 2.85<t<3.25:   # ding flash
            g=np.exp(-((t-3.0)/.07)**2)*.25;fr=np.clip(fr*(1+g),0,255).astype(np.uint8)
    if t>=13.2 and t<13.5: pass
    if t>=13.5:    # end: plaque on the closed doors
        a=out((t-13.55)/.35)
        x0,x1,y0,y1=70,1010,560,1500
        roi=fr[y0:y1,x0:x1].astype(np.float32)
        fr[y0:y1,x0:x1]=(roi*(1-.9*a)+NAVY*.9*a).astype(np.uint8)
        if a>0:cv2.rectangle(fr,(x0+14,y0+14),(x1-14,y1-14),tuple(int(c*a+40*(1-a)) for c in GOLD),3,cv2.LINE_AA)
        panel(fr,8,out((t-13.5)/.3),arrow=False)
        put(fr,'price',W/2,720,out((t-13.6)/.35),sc=1+.15*(1-out((t-13.6)/.3)))
        put(fr,'det',W/2,890,out((t-13.9)/.35))
        put(fr,'cta',W/2,1230,out((t-14.25)/.4))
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
