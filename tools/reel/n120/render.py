"""נכס 120, "מה מחכה מאחורי הדלת?" – 17 שניות, 1080x1920.
A 0-2.6   דלת משורטטת נפתחת, בפנים המטבח, המצלמה נכנסת דרך הפתח
B 2.6-5.6 המטבח (תמונה 1), "מטבח משודרג" על דלתות הארונות, כניסה לאור של החלון
C 5.6-8.6 הסרטון המקורי: החלון נפתח אל העיר, "שקטה ועורפית" בשמיים
D 8.6-11.6 החדר (תמונה 2): "מזגן בכל חדר" על הקיר, "3 חדרים · 83 מ״ר" על הרצפה, המזגן נדלק ונושב
E 11.6-13.6 החדר הופך לשרטוט, תוספת בנייה מקווקוות + הסתייגות
F 13.6-17 סיום: הדלת נסגרת ברקע, מחיר, פרטים, טלפון ורישיון
תיקיית עבודה: p1.jpg p2.jpg v.mp4 t_*.png (text.py)
python3 render.py still 0.5 1.8 ...  |  python3 render.py v <from> <to> out.mp4
"""
import cv2,numpy as np,sys,subprocess
W,H,FPS,DUR=1080,1920,30,17.0
NAVY=np.array([58,30,18],np.float32);CREAM=np.array([214,222,232],np.float32);GOLD=np.array([124,194,227],np.float32)
P1=cv2.imread('p1.jpg');P2=cv2.imread('p2.jpg')
def out(x): x=np.clip(x,0,1);return 1-(1-x)**4
def smooth(x): x=np.clip(x,0,1);return x*x*x*(x*(6*x-15)+10)
def inq(x): x=np.clip(x,0,1);return x**3
TX={k:cv2.imread(f't_{k}.png',cv2.IMREAD_UNCHANGED) for k in('hook','pill','kitchen','sky1','sky2','wall','floor','bonus','bonus2','bonus3','price','det','inv','cta')}
def put(fr,k,y,a=1.,dy=0):
    if a<=0:return
    t=TX[k];h,w=t.shape[:2];y=int(y+dy);x=(W-w)//2;y0=max(y,0);y1=min(y+h,H)
    if y1<=y0:return
    t=t[y0-y:y1-y];al=t[...,3:].astype(np.float32)/255*a
    fr[y0:y1,x:x+w]=np.clip(fr[y0:y1,x:x+w]*(1-al)+t[...,:3]*al,0,255).astype(np.uint8)
def warp_text(img,k,quad,prog,op=.9):
    if prog<=0:return img
    t=TX[k].copy();h,w=t.shape[:2]
    e=w-prog*(w+160);xs=np.arange(w);t[...,3]=(t[...,3]*np.clip((xs-e)/160,0,1)[None]).astype(np.uint8)
    Q=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32(quad))
    x0,y0=np.floor(np.min(quad,0)).astype(int);x1,y1=np.ceil(np.max(quad,0)).astype(int)
    Q=np.array([[1,0,-x0],[0,1,-y0],[0,0,1]])@Q
    t=cv2.warpPerspective(t,Q,(x1-x0,y1-y0),flags=cv2.INTER_AREA)
    a=t[...,3:].astype(np.float32)/255*op;r=img[y0:y1,x0:x1].astype(np.float32)
    c=t[...,:3].astype(np.float32)*np.clip(r.mean(2,keepdims=True)/235,.55,1.1)   # "painted": takes the wall's light
    img[y0:y1,x0:x1]=np.clip(r*(1-a)+c*a,0,255).astype(np.uint8);return img
def sketch(img):
    g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY);g=cv2.bilateralFilter(g,9,40,9).astype(np.float32)
    d=cv2.GaussianBlur(g,(0,0),2.6)-cv2.GaussianBlur(g,(0,0),1.0);e=np.clip((np.abs(d)-1.4)/6,0,1)**.8
    grid=np.zeros(g.shape,np.float32);grid[::50,:]=.07;grid[:,::50]=.07
    b=np.maximum(e*.95,grid)[...,None];return np.clip(NAVY*(1-b)+CREAM*b,0,255).astype(np.uint8)
SK2=sketch(P2)
gy,gx=np.mgrid[0:H,0:W].astype(np.float32)
GRID=np.zeros((H,W),np.float32);GRID[::60,:]=.06;GRID[:,::60]=.06
BP=np.clip(NAVY*(1-GRID[...,None])+CREAM*GRID[...,None],0,255).astype(np.uint8)   # blueprint paper
VIG=(1-.22*np.clip(np.hypot((gx-W/2)/W,(gy-H/2)/H)*1.5-.35,0,1))[...,None]
S=1920/1067   # photo -> screen scale (photos are 1600x1067)
def cam(img,cx,cy,z,flags=cv2.INTER_CUBIC):
    s=S*z;A=np.float32([[s,0,W/2-s*cx],[0,s,H/2-s*cy]]);return cv2.warpAffine(img,A,(W,H),flags=flags,borderMode=cv2.BORDER_REFLECT)
# ---------------- A: the door
DX0,DX1,DY0,DY1=315,765,560,1360
def line_prog(fr,pts,p,col,th):
    L=[np.hypot(*(np.subtract(pts[i+1],pts[i]))) for i in range(len(pts)-1)];tot=sum(L);d=p*tot
    for i,l in enumerate(L):
        if d<=0:break
        q=min(1,d/l);a=np.array(pts[i],float);b=a+(np.array(pts[i+1])-a)*q
        cv2.line(fr,tuple(np.int32(a)),tuple(np.int32(b)),col,th,cv2.LINE_AA);d-=l
PANEL=np.zeros((800,450,3),np.uint8);PANEL[:]=(NAVY*1.25).astype(np.uint8)
for r in((45,45,405,360),(45,420,405,755)):cv2.rectangle(PANEL,r[:2],r[2:],tuple(int(c) for c in CREAM*.8),3,cv2.LINE_AA)
cv2.rectangle(PANEL,(2,2),(447,797),tuple(int(c) for c in CREAM),4,cv2.LINE_AA)
cv2.circle(PANEL,(50,420),16,tuple(int(c) for c in GOLD),4,cv2.LINE_AA)
def door_layer(fr,theta,alpha=1.):
    """door frame + panel at angle theta (0=closed). hinge on the right."""
    c=tuple(int(x) for x in CREAM);o=fr.copy()
    cv2.rectangle(o,(DX0-34,DY0-34),(DX1+34,DY1),c,4,cv2.LINE_AA);cv2.rectangle(o,(DX0,DY0),(DX1,DY1),c,3,cv2.LINE_AA)
    cv2.line(o,(DX0-200,DY1),(DX1+200,DY1),c,3,cv2.LINE_AA)
    s=np.sin(theta);fx=DX1-450*np.cos(theta)
    q=np.float32([[fx,DY0-110*s],[DX1,DY0],[DX1,DY1],[fx,DY1+110*s]])
    if fx<DX1-4:
        M=cv2.getPerspectiveTransform(np.float32([[0,0],[450,0],[450,800],[0,800]]),q)
        pw=cv2.warpPerspective(PANEL,M,(W,H));pm=cv2.warpPerspective(np.full((800,450),255,np.uint8),M,(W,H)).astype(np.float32)[...,None]/255
        shade=1-.35*s;o=(o*(1-pm)+pw*shade*pm).astype(np.uint8)
    return (fr*(1-alpha)+o*alpha).astype(np.uint8) if alpha<1 else o
def frameA(t):
    fr=BP.copy();th=smooth((t-1.45)/.6)*np.radians(78)
    if t>=1.45:   # the kitchen behind the doorway + light spill
        inner=frameB(2.6);inner=cv2.resize(inner,(DX1-DX0,DY1-DY0),interpolation=cv2.INTER_AREA)
        k=smooth((t-1.45)/.5);fr[DY0:DY1,DX0:DX1]=(fr[DY0:DY1,DX0:DX1]*(1-k)+inner*k).astype(np.uint8)
        spill=np.exp(-(np.maximum(0,gy-DY1)/260)**2)*np.clip(1-np.abs(gx-540)/(330+0.5*np.maximum(0,gy-DY1)),0,1)*(gy>DY1)
        fr=np.clip(fr+GOLD*.55*(spill*k)[...,None],0,255).astype(np.uint8)
    c=tuple(int(x) for x in CREAM)
    if t<1.0:   # pencil draws the frame
        o=fr.copy();p=out(t/1.0)
        line_prog(o,[(DX0-200,DY1),(DX1+200,DY1)],p,c,3)
        line_prog(o,[(DX0-34,DY1),(DX0-34,DY0-34),(DX1+34,DY0-34),(DX1+34,DY1)],p,c,4)
        line_prog(o,[(DX0,DY1),(DX0,DY0),(DX1,DY0),(DX1,DY1)],max(0,p*1.2-.2),c,3)
        if t>.55:o=door_layer(o,0,smooth((t-.55)/.45))
        fr=o
    else: fr=door_layer(fr,th)
    if t<2.05:
        a=1-out((t-1.7)/.3);put(fr,'hook',150,a,(1-out(t/.5))*50)
    z=1+(1080/(DX1-DX0)-1)*inq((t-1.95)/.65)**.8 if t>1.95 else 1
    if z>1:
        c0=np.array([(DX0+DX1)/2,(DY0+DY1)/2]);A=np.float32([[z,0,W/2-z*c0[0]],[0,z,H/2-z*c0[1]]])
        fr=cv2.warpAffine(fr,A,(W,H),flags=cv2.INTER_LINEAR)
        # keep the kitchen sharp: re-render it at the zoomed size
        x0,y0=A@[DX0,DY0,1];x1,y1=A@[DX1,DY1,1];x0,y0,x1,y1=map(int,(x0,y0,x1,y1))
        inner=frameB(2.6);w,h=x1-x0,y1-y0
        if w>0 and h>0:
            im=cv2.resize(inner,(w,h),interpolation=cv2.INTER_AREA);ax0,ay0=max(0,x0),max(0,y0);ax1,ay1=min(W,x1),min(H,y1)
            # don't paint over the door panel (right side, near the hinge)
            fx=A@[DX1-450*np.cos(np.radians(78)),0,1]
            sub=im[ay0-y0:ay1-y0,ax0-x0:ax1-x0];reg=fr[ay0:ay1,ax0:ax1]
            xs=np.arange(ax0,ax1);m=(xs<fx[0]-2)[None,:,None]
            fr[ay0:ay1,ax0:ax1]=np.where(m,sub,reg)
    return fr
# ---------------- B: kitchen
KQ=[(632,322),(880,322),(880,492),(632,492)]
def srcB(t):
    im=P1.copy();return warp_text(im,'kitchen',KQ,out((t-3.05)/.6),.95)
def camB(t):
    if t<4.55: z=1+.05*(t-2.6);cy=533-25*(t-2.6)/2;return 755,cy,z
    k=inq((t-4.55)/1.05);z0=1+.05*1.95;cy0=533-25*1.95/2
    return 755,cy0+(405-cy0)*smooth((t-4.55)/.8),z0*np.exp(np.log(6.5/z0)*k)
def frameB(t):
    cx,cy,z=camB(t);im=srcB(t)
    if t>4.7:   # motion blur while flying into the window
        acc=np.zeros((H,W,3),np.float32)
        for i in range(6):
            cx2,cy2,z2=camB(min(t+i/6/FPS*.8,5.6));acc+=cam(im,cx2,cy2,z2,cv2.INTER_LINEAR)
        fr=(acc/6).astype(np.uint8)
    else: fr=cam(im,cx,cy,z)
    if 3.15<t<5.0:
        q=out((t-3.15)/.35)*(1-out((t-4.65)/.3));put(fr,'pill',1600,q,(1-out((t-3.15)/.35))*50)
    if t>5.15:   # the window's light fills the screen
        k=smooth((t-5.15)/.45);fr=np.clip(fr*(1-k)+255*k,0,255).astype(np.uint8)
    return fr
# ---------------- C: the original video, the window opens to the city
cap=cv2.VideoCapture('v.mp4');vfps=cap.get(cv2.CAP_PROP_FPS) or 30;VF={}
def vframe(tv):
    i=int(round(tv*vfps))
    if i not in VF:
        cap.set(cv2.CAP_PROP_POS_FRAMES,i);ok,f=cap.read();VF[i]=cv2.resize(f,(W,H),interpolation=cv2.INTER_CUBIC)
    return VF[i]
def frameC(t):
    fr=vframe(6.75+(t-5.6)).copy()
    k=1-smooth((t-5.6)/.4);fr=np.clip(fr*(1-k)+255*k,0,255).astype(np.uint8)
    if t>7.15:
        a=out((t-7.15)/.45);put(fr,'sky1',230,a,(1-a)*-40);a2=out((t-7.5)/.45);put(fr,'sky2',450,a2,(1-a2)*-30)
    return fr
# ---------------- D: the room, AC turns on
def camD(t):
    k=smooth((t-9.75)/1.0);return 345+(1205-345)*k,560-20*k,1+.04*(t-8.6)
WQ=[(118,236),(600,346),(600,488),(118,490)]
FQ=[(170,872),(640,802),(670,866),(150,962)]
def srcD(t):
    im=P2.copy();im=warp_text(im,'wall',WQ,out((t-8.75)/.5),.92);im=warp_text(im,'floor',FQ,out((t-9.0)/.5),.85)
    if t>10.7:   # AC on: led + cool air
        k=out((t-10.7)/.3);ov=np.zeros_like(im,np.float32);al=np.zeros(im.shape[:2],np.float32)
        cv2.circle(al,(1262,208),9,1.,-1,cv2.LINE_AA);ov[...]=(255,250,215)
        L=min(1,(t-10.75)/.8)*440
        for i in range(7):
            x0=1128+i*24;ys=np.arange(232,232+int(L),4)
            if len(ys)<2:continue
            xs=x0+(ys-232)*.18+14*np.sin(ys/38+t*7+i*1.3)
            cv2.polylines(al,[np.int32(np.c_[xs,ys])],False,.85,7,cv2.LINE_AA)
        al=cv2.GaussianBlur(al,(0,0),3)*k
        fade=np.clip(1-(np.arange(im.shape[0])[:,None]-232)/460,0,1);al*=np.where(np.arange(im.shape[0])[:,None]<232,1,fade)
        im=np.clip(im*(1-al[...,None])+ov*al[...,None],0,255).astype(np.uint8)
    return im
def frameD(t,src=None):
    cx,cy,z=camD(t);return cam(srcD(t) if src is None else src,cx,cy,z)
# ---------------- E: blueprint + bonus
def frameE(t):
    cx,cy,z=camD(t);ph=cam(srcD(t),cx,cy,z);sk=cam(SK2,cx,cy,z)
    R=out((t-11.6)/.55)*2300;d=np.hypot(gx-(1262-cx)*S*z-W/2,gy-(208-cy)*S*z-H/2)
    m=np.clip((R-d)/80,0,1)[...,None];fr=(ph*(1-m)+sk*m).astype(np.uint8)
    edge=np.exp(-((d-R)/50)**2)[...,None]*(t<12.2);fr=np.clip(fr+GOLD*edge*.8,0,255).astype(np.uint8)
    # dashed extension beyond the wall corner
    xw=int((1290-cx)*S*z+W/2);p=out((t-12.0)/.6);g=tuple(int(c) for c in GOLD)
    pts=[(xw,330),(1040,330),(1040,1160),(xw,1160)];o=fr.copy()
    tot=sum(np.hypot(*np.subtract(pts[i+1],pts[i])) for i in range(3));dl=0
    for i in range(3):
        a=np.array(pts[i],float);b=np.array(pts[i+1],float);L=np.hypot(*(b-a))
        for s in np.arange(0,L,36):
            if dl+s>p*tot:break
            e=min(s+20,L);cv2.line(o,tuple(np.int32(a+(b-a)*s/L)),tuple(np.int32(a+(b-a)*e/L)),g,6,cv2.LINE_AA)
        dl+=L
    if t>12.45:
        k=out((t-12.45)/.3);cx2,cy2=(xw+1040)//2,745;r=int(70*k)
        cv2.line(o,(cx2-r,cy2),(cx2+r,cy2),g,10,cv2.LINE_AA);cv2.line(o,(cx2,cy2-r),(cx2,cy2+r),g,10,cv2.LINE_AA)
    fr=o
    sh=np.clip((gy-1180)/220,0,1)[...,None]*.8*out((t-12.2)/.4);fr=(fr*(1-sh)+NAVY*sh).astype(np.uint8)
    for k,y,d0 in(('bonus',1250,12.25),('bonus2',1500,12.45),('bonus3',1670,12.65)):
        q=out((t-d0)/.4);put(fr,k,y,q,(1-q)*60)
    return fr
# ---------------- F: end card, the door closes in the background
def frameF(t):
    fr=BP.copy();th=np.radians(78)*(1-smooth((t-13.75)/.9))
    d=door_layer(fr.copy(),th);fr=(fr*.8+d*.2).astype(np.uint8)
    for k,y,d0 in(('price',520,13.75),('det',790,14.0),('inv',1060,14.25),('cta',1250,14.5)):
        q=out((t-d0)/.45);put(fr,k,y,q,(1-q)*70)
    return fr
def frame(t):
    if t<2.6: fr=frameA(t)
    elif t<5.6: fr=frameB(t)
    elif t<8.6:
        fr=frameC(t)
        if t>8.32:   # whip to the room
            k=smooth((t-8.32)/.28);a=cv2.blur(fr,(int(1+90*k),1));b=cv2.blur(frameD(8.6),(int(1+90*(1-k)),1))
            sh=int(k*W);o=np.zeros_like(fr);o[:,:W-sh]=a[:,sh:];o[:,W-sh:]=b[:,:sh];fr=o
    elif t<11.6: fr=frameD(t)
    elif t<13.6:
        fr=frameE(t)
    else: fr=frameF(t)
    if 13.6<=t<13.9:
        k=smooth((t-13.6)/.3);fr=(frameE(13.6)*(1-k)+fr*k).astype(np.uint8)
    fr=np.clip(fr*VIG,0,255).astype(np.uint8)
    if t>DUR-.35:fr=(fr*np.clip((DUR-t)/.35,0,1)).astype(np.uint8)
    return fr
if __name__=='__main__':
    if sys.argv[1]=='still':
        L=[float(x) for x in sys.argv[2:]];cv2.imwrite('still.jpg',np.hstack([cv2.resize(frame(t),(360,640),interpolation=cv2.INTER_AREA) for t in L]))
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(cv2.cvtColor(frame(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close();p.wait()
