"""דוגמה: נכס 115, "חכו שהאור יידלק". מצלמה רציפה שנכנסת מחדר לחדר, כיתוב על משטחים בתוך התמונה.
הקואורדינטות נמדדו ידנית על התמונות של 115. לנכס אחר צריך למדוד מחדש ולבחור רעיון אחר.
python3 render.py still 0.6 2.7 5.3 ...   -> still.jpg לבדיקה
python3 render.py v 0 510 out.mp4         -> וידאו בלי קול
"""
import cv2,numpy as np,sys,subprocess
W,H,FPS,DUR=1080,1920,30,17.0
NAVY=np.array([58,30,18],np.uint8)      # BGR
CREAM=np.array([214,222,232],np.float32);GOLD=np.array([124,194,227],np.float32)
ph={n:cv2.imread(f'p{n}.jpg') for n in(1,2,4,5)}
# photo -> scene frame: scale, x0,y0 in photo
SC={'A':(4,1.3715,130,0),'B':(2,2.0560,655,0),'C':(1,1.3715,146,0),'D':(5,2.0560,607,0)}
def M(sc):
    n,s,x,y=SC[sc];return np.array([[s,0,-s*x],[0,s,-s*y],[0,0,1]],np.float64)
def P(sc,pts):
    n,s,x,y=SC[sc];return (np.array(pts,np.float64)-[x,y])*s
def smooth(x): x=np.clip(x,0,1);return x*x*x*(x*(6*x-15)+10)
def out(x): x=np.clip(x,0,1);return 1-(1-x)**4
def sketch(n,mask):
    g=cv2.cvtColor(ph[n],cv2.COLOR_BGR2GRAY);g=cv2.bilateralFilter(g,9,40,9).astype(np.float32)
    d=cv2.GaussianBlur(g,(0,0),2.6)-cv2.GaussianBlur(g,(0,0),1.0)
    a=np.abs(d);e=np.clip((a-1.6)/7,0,1)**.8
    x0,y0,x1,y1=mask;m=np.ones_like(e);m[y0:y1,x0:x1]=.12;m=cv2.GaussianBlur(m,(0,0),10)
    e=(e*m)[...,None]
    grid=np.zeros(g.shape,np.float32);grid[::50,:]=.07;grid[:,::50]=.07
    base=np.maximum(e*.95,grid[...,None])
    return np.clip(NAVY*(1-base)+CREAM*base,0,255).astype(np.uint8)
SK={'A':sketch(4,(335,595,605,800)),'D':sketch(5,(565,350,840,565))}
def rgba(k): return cv2.imread(f't_{k}.png',cv2.IMREAD_UNCHANGED)
TX={k:rgba(k) for k in('hook','hook2','pill','island','balcony','ren1','ren2','floor','price','det','cta')}
def comp(dst,rgb,a):   # a float HxWx1 on roi
    dst[:]=np.clip(dst*(1-a)+rgb*a,0,255).astype(np.uint8)
def put(fr,k,y,a=1.,dy=0,sc=1.):
    if a<=0:return
    t=TX[k];h,w=t.shape[:2]
    if sc!=1:
        A=np.float32([[sc,0,w/2*(1-sc)],[0,sc,h/2*(1-sc)]]);t=cv2.warpAffine(t,A,(w,h))
    y=int(y+dy);x=(W-w)//2;y0=max(y,0);y1=min(y+h,H)
    if y1<=y0:return
    t=t[y0-y:y1-y];comp(fr[y0:y1,x:x+w],t[...,:3].astype(np.float32),t[...,3:].astype(np.float32)/255*a)
def warp_text(img,k,quad,prog,mult,op=.92,occ=None):
    """paint text on a surface, in photo coordinates"""
    if prog<=0:return img
    t=TX[k].copy();h,w=t.shape[:2]
    e=w-prog*(w+160);xs=np.arange(w);t[...,3]=(t[...,3]*np.clip((xs-e)/160,0,1)[None]).astype(np.uint8)
    Q=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32(quad))
    x0,y0=np.floor(np.min(quad,0)).astype(int);x1,y1=np.ceil(np.max(quad,0)).astype(int)
    x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,img.shape[1]),min(y1,img.shape[0])
    Q=np.array([[1,0,-x0],[0,1,-y0],[0,0,1]])@Q
    t=cv2.warpPerspective(t,Q,(x1-x0,y1-y0),flags=cv2.INTER_AREA)
    a=t[...,3:].astype(np.float32)/255*op
    if occ is not None:a=a*occ[y0:y1,x0:x1,None]
    r=img[y0:y1,x0:x1].astype(np.float32)
    c=t[...,:3].astype(np.float32)
    if mult: lum=r.mean(2,keepdims=True)/235;c=c*np.clip(lum,.5,1.15)
    img[y0:y1,x0:x1]=np.clip(r*(1-a)+c*a,0,255).astype(np.uint8);return img
# --- masks
def poly(n,pts):
    m=np.zeros(ph[n].shape[:2],np.uint8);cv2.fillPoly(m,[np.int32(pts)],255,cv2.LINE_AA);return cv2.GaussianBlur(m,(0,0),.8)
winA=[(612,417),(793,395),(793,466),(612,487)]
opB=[(669,213),(1325,122),(1325,402),(1200,424),(1010,418),(655,405)]
sky=cv2.cvtColor(ph[2],cv2.COLOR_BGR2GRAY).astype(np.float32)
sky=np.clip((cv2.GaussianBlur(sky,(0,0),1.2)-238)/12,0,1)*(poly(2,opB)/255.)
mir=np.zeros(ph[1].shape[:2],np.uint8);cv2.circle(mir,(int(481*16),int(317*16)),int(181*16),255,-1,cv2.LINE_AA,4)
MASK={'A':poly(4,winA),'B':(cv2.GaussianBlur(poly(2,opB),(0,0),1)),'C':mir}
def port(sc,cx,cy,w,h):
    c=P(sc,[(cx,cy)])[0];s=SC[sc][1];return c,min(w*s/W,h*s/H)
PORT={'A':port('A',703,441,176,68),'B':port('B',925,300,480,190),'C':port('C',481,317,177,315)}
BOX={}
for _s in MASK:
    _y,_x=np.where(MASK[_s]>8);_a=P(_s,[(_x.min(),_y.min()),(_x.max(),_y.max())]);BOX[_s]=(*_a[0],*_a[1])
# --- timing: scene start, zoom start, land
TL={'A':(0,5.5,6.5),'B':(6.5,8.5,9.5),'C':(9.5,11.1,12.0),'D':(12.0,99,99)}
NEXT={'A':'B','B':'C','C':'D'}
def zoom(sc,t):
    a,z,l=TL[sc]
    if sc=='D':return 1+.012*(t-a)
    LS=np.log(1/PORT[sc][1]);c=.012;return np.exp(c*(t-a)+(LS-c*(l-a))*smooth((t-z)/(l-z)))
LA=[(289,343,38),(380,312,44),(522,264,54)]
LD=[(640,205,54),(868,207,54),(1102,210,60)]
ON=[2.0,2.5,3.0]
yyA,xxA=np.mgrid[0:1400,0:934].astype(np.float32)
yyD,xxD=np.mgrid[0:934,0:1400].astype(np.float32)
distA=np.min([np.hypot(xxA-x,yyA-y) for x,y,_ in LA],0);distD=np.min([np.hypot(xxD-x,yyD-y) for x,y,_ in LD],0)
def glowmaps(L,xx,yy):
    o=[]
    for x,y,r in L:
        d=np.hypot(xx-x,(yy-y));o.append((np.clip((r*1.08-np.hypot(xx-x,(yy-y)*1.12))/4,0,1),np.exp(-(d/(r*2.3))**2)*.75+np.exp(-(d/(r*6))**2)*.28))
    return o
GA=glowmaps(LA,xxA,yyA);GD=glowmaps(LD,xxD,yyD)
def lamps(img,photo,G,lev,gl=.8):
    f=img.astype(np.float32);tot=np.zeros(f.shape[:2],np.float32)
    for (m,g),l in zip(G,lev):
        if l<=0:continue
        a=(m*min(l,1))[...,None];f=f*(1-a)+photo*a;tot+=g*l
    return np.clip(f+GOLD*tot[...,None]*gl,0,255).astype(np.uint8)
def flick(dt):
    if dt<0:return 0
    if dt<.05:return 1.5
    if dt<.1:return .25
    return 1+.5*np.exp(-(dt-.1)*9)
def srcA(t):
    p=ph[4]
    if t<4.35:
        pr=out(t/1.8)*1.25+.12
        diag=((1-xxA/934)*.45+yyA/1400*.55)
        rv=np.clip((pr-diag)/.12,0,1)[...,None]
        im=(NAVY*(1-rv)+SK['A']*rv).astype(np.uint8)
        dk=1-.72*np.clip((yyA-690)/90,0,1)*np.clip((1130-yyA)/90,0,1);im=np.clip(NAVY+(im.astype(np.float32)-NAVY)*dk[...,None],0,255).astype(np.uint8)
        im=lamps(im,p,GA,[flick(t-o) for o in ON])
        if t>=3.5:
            R=(out((t-3.5)/.8)**1.2)*1500
            m=np.clip((R-distA)/70,0,1)[...,None];edge=np.exp(-((distA-R)/45)**2)[...,None]*(1-(t-3.5)/.85)
            im=np.clip(im*(1-m)+p*m+GOLD*edge,0,255).astype(np.uint8)
    else: im=p.copy()
    if t>4.0:
        # island face, upper part
        a,b,c,d=map(np.array,[(553,832),(838,717),(822,1118),(543,1396)])
        ins=lambda u,v:(a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v
        im=warp_text(im,'island',[ins(.07,.05),ins(.93,.05),ins(.93,.66),ins(.07,.66)],smooth((t-4.0)/.7),True)
    return im
def srcB(t):
    im=ph[2].copy();return warp_text(im,'balcony',[(684,196),(1160,158),(1160,322),(684,338)],out((t-6.35)/.7),False,.95,sky)
def srcC(t):
    im=ph[1].copy();q=smooth((t-9.6)/.6);im=warp_text(im,'ren1',[(195,852),(736,852),(736,985),(195,985)],q,False,.95)
    return warp_text(im,'ren2',[(195,1064),(736,1064),(736,1197),(195,1197)],smooth((t-9.85)/.6),False,.95)
cord=np.ones(ph[5].shape[:2],np.float32)
for x in(640,869,1100):cord[:165,x-4:x+5]=0
def srcD(t):
    im=warp_text(ph[5].copy(),'floor',[(632,46),(1112,46),(1112,132),(632,132)],out((t-11.95)/.5),True,.95,cord)
    if t>13.0:
        k=out((t-13.0)/.55);R=(1-k)*1300
        dark=(.6-.48*np.clip((yyD-255)/60,0,1))[...,None]
        s=np.clip(NAVY+(SK['D'].astype(np.float32)-NAVY)*dark,0,255)
        m=np.clip((R-distD)/60,0,1)[...,None];im=np.clip(im*m+s*(1-m),0,255).astype(np.uint8)
        pul=1+.06*np.sin((t-13)*np.pi*2)
        im=lamps(im,ph[5],GD,[k*pul]*3,.8-.5*k)
    return im
SRC=dict(A=srcA,B=srcB,C=srcC,D=srcD)
def scene_at(t):
    for s in'ABCD':
        if t<TL[s][2]:return s
def draw(t,cache,tc):
    s=scene_at(t)
    def src(k):
        if k not in cache:cache[k]=SRC[k](tc)
        return cache[k]
    z=zoom(s,t)
    if s=='D':
        c=np.array([W/2,360.]);A=np.array([[z,0,c[0]*(1-z)],[0,z,c[1]*(1-z)],[0,0,1]])@M('D')
        return cv2.warpAffine(src('D'),A[:2],(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    c,k=PORT[s];S=1/k;ctr=np.array([W/2,H/2]);g=(z-1)/(S-1);m=c+(ctr-c)*g
    Z=np.array([[z,0,m[0]-z*c[0]],[0,z,m[1]-z*c[1]],[0,0,1]])
    fl=cv2.INTER_CUBIC if z<1.3 else cv2.INTER_LINEAR
    o=cv2.warpAffine(src(s),(Z@M(s))[:2],(W,H),flags=fl,borderMode=cv2.BORDER_REFLECT)
    a=TL[s][1]
    op=np.clip((t-a)/.14,0,1)
    if op>0:
        n=NEXT[s];mk=cv2.warpAffine(MASK[s],(Z@M(s))[:2],(W,H)).astype(np.float32)[...,None]/255*op
        bx=BOX[s];pc=(Z@[c[0],c[1],1])[:2];zk=z*k
        e=[pc[0]-max(0,pc[0]-(c[0]-bx[0])*z),min(W,pc[0]+(bx[2]-c[0])*z)-pc[0],pc[1]-max(0,pc[1]-(c[1]-bx[1])*z),min(H,pc[1]+(bx[3]-c[1])*z)-pc[1]]
        nn,ns,nx,ny=SC[n];ih,iw=ph[nn].shape[:2];av=[W/2+nx*ns,(iw-nx)*ns-W/2,H/2+ny*ns,(ih-ny)*ns-H/2]
        F=max([1]+[q/(zk*v) for q,v in zip(e,av)]);kk=k*F
        I=Z@np.array([[kk,0,c[0]-kk*W/2],[0,kk,c[1]-kk*H/2],[0,0,1]])@M(n)
        inn=cv2.warpAffine(src(n),I[:2],(W,H),flags=cv2.INTER_AREA if z*k<.6 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        o=(o*(1-mk)+inn*mk).astype(np.uint8)
    return o
vy,vx=np.mgrid[0:H,0:W].astype(np.float32);VIG=(1-.22*np.clip(np.hypot((vx-W/2)/W,(vy-H/2)/H)*1.5-.35,0,1))[...,None]
def frame(t):
    s=scene_at(t);a,z,l=TL[s];fast=s!='D' and t>z+.25
    cache={};n=9 if fast else 1
    acc=np.zeros((H,W,3),np.float32)
    for i in range(n):acc+=draw(min(t+i/n/FPS*.6,l-1e-4 if s!='D' else 99),cache,t)
    fr=np.clip(acc/n*VIG,0,255).astype(np.uint8)
    # overlays
    if t<3.75:
        q=1-out((t-3.45)/.25);pop=1+.0*t
        put(fr,'hook',1010,q,(1-q)*60);
    if 4.4<t<5.9:
        q=out((t-4.4)/.35)*(1-out((t-5.55)/.3));put(fr,'pill',1570,q,(1-out((t-4.4)/.35))*50)
    if t>13.2:
        for k,y,d in(('price',680,13.25),('det',950,13.5),('cta',1235,13.75)):
            q=out((t-d)/.45);put(fr,k,y,q,(1-q)*70)
    return fr
if __name__=='__main__':
    if sys.argv[1]=='still':
        L=[float(x) for x in sys.argv[2:]];cv2.imwrite('still.jpg',np.hstack([cv2.resize(frame(t),(432,768),interpolation=cv2.INTER_AREA) for t in L]))
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',o],stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(cv2.cvtColor(frame(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close();p.wait()
