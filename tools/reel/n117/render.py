"""נכס 117, "איפה שותים כאן קפה של בוקר?" – 17 שניות, 1080x1920, 120 BPM (מעברים על 3.0, 7.5, 11.0, 13.5).
A 0-3.0    הרחוב (p3), השאלה כתובה בשמיים, המצלמה טסה אל מרפסת בבניין
B 3.0-7.5  הנוף מהמרפסת (p1): "מרפסת 14 מ״ר", "נוף לפינה ירוקה ושקטה" בשמיים, כוס קפה מצוירת עם אדים
C 7.5-11.0 חדר השינה (p2): הנוף מתכווץ לתוך החלון, "4 חדרים · 114 מ״ר" על הקיר
D 11.0-13.5 שוב ברחוב, מבט רחב: "ממ״ד מקורי מהקבלן", "בניין עם מעלית" בשמיים
E 13.5-17  סיום: מחיר, פרטים, טלפון ורישיון
תיקיית עבודה: p1..p3.jpg, t_*.png (text.py)
python3 render.py still 0.5 2.6 ...  |  python3 render.py v <from> <to> out.mp4
"""
import cv2,numpy as np,sys,subprocess
W,H,FPS,DUR=1080,1920,30,17.0
NAVY=np.array([67,36,26],np.float32);GOLD=(124,194,227)
def out(x): x=np.clip(x,0,1);return 1-(1-x)**4
def smooth(x): x=np.clip(x,0,1);return x*x*x*(x*(6*x-15)+10)
def inq(x): x=np.clip(x,0,1);return x**2.4
P1,P2,P3=[cv2.imread(f'p{i}.jpg') for i in(1,2,3)]
TX={k:cv2.imread(f't_{k}.png',cv2.IMREAD_UNCHANGED) for k in['hook','sky1','sky2','wall','sky3','sky4','price','det','cta']}
gy,gx=np.mgrid[0:H,0:W].astype(np.float32)
S0=H/933   # cover scale for the 1400x933 photos
def put(fr,k,cx,cy,a=1.,sc=1.):
    if a<=0:return
    t=TX[k]
    if sc!=1:t=cv2.resize(t,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
    h,w=t.shape[:2];x=int(cx-w/2);y=int(cy-h/2);x0,y0=max(x,0),max(y,0);x1,y1=min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0:return
    t=t[y0-y:y1-y,x0-x:x1-x];al=t[...,3:].astype(np.float32)/255*a
    fr[y0:y1,x0:x1]=np.clip(fr[y0:y1,x0:x1]*(1-al)+t[...,:3]*al,0,255).astype(np.uint8)
def warp_text(img,k,quad,prog,op=.92,lo=.75,fade=1.):
    if prog<=0 or fade<=0:return img
    t=TX[k].copy();h,w=t.shape[:2]
    e=w-prog*(w+160);xs=np.arange(w);t[...,3]=(t[...,3]*np.clip((xs-e)/160,0,1)[None]).astype(np.uint8)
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
    A=np.float32([[s,0,W/2-s*cx],[0,s,H/2-s*cy]]);return cv2.warpAffine(img,A,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT),A
def mapq(A,q):q=np.float32(q);return q@A[:,:2].T+A[:,2]
def cup(fr,t,a):
    """כוס קפה מצוירת בקו זהב, עם אדים שעולים"""
    if a<=0:return
    ov=fr.copy();cx,cy=540,1390;col=GOLD;th=7
    cv2.ellipse(ov,(cx,cy+130),(190,34),0,0,360,col,th,cv2.LINE_AA)              # saucer
    cv2.ellipse(ov,(cx,cy-60),(130,28),0,0,360,col,th,cv2.LINE_AA)               # rim
    pts=np.array([[cx-130,cy-60],[cx-112,cy+60],[cx-70,cy+108],[cx+70,cy+108],[cx+112,cy+60],[cx+130,cy-60]],np.int32)
    cv2.polylines(ov,[pts],False,col,th,cv2.LINE_AA)
    cv2.ellipse(ov,(cx+140,cy+5),(48,44),0,-90,90,col,th,cv2.LINE_AA)            # handle
    for k,dx in enumerate((-50,0,50)):
        ys=np.arange(0,230,4);ph=t*4+k*1.7
        xs=cx+dx+18*np.sin(ys/38+ph)
        y0=cy-90-ys
        al=(1-ys/230)
        P=np.stack([xs,y0],1).astype(np.int32)
        for i in range(len(P)-1):
            if al[i]>.05:cv2.line(ov,tuple(P[i]),tuple(P[i+1]),col,5,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,a,fr,1-a,0)
END_BG=None
def frame(t):
    global END_BG
    if t<3.0:   # A: street -> fly to the balcony
        z=inq((t-2.2)/.8);w=out((t-2.2)/.5);cx=600+580*w;cy=466-286*w;s=S0*(1.04+.04*t/2.2)*(1+10*z)
        cx=np.clip(cx,W/2/s,1400-W/2/s);cy=np.clip(cy,H/2/s,933-H/2/s)   # no mirrored edges
        fr,A=cam(P3,cx,cy,s)
        q=mapq(A,[[355,50],[850,50],[850,330],[355,330]]);warp_text(fr,'hook',q,out((t-.15)/.9),.95,.8,1-smooth((t-2.15)/.3))
        if t>2.75:g=smooth((t-2.75)/.25);fr=np.clip(fr*(1-g)+255*g,0,255).astype(np.uint8)
    elif t<7.5: # B: the view
        u=(t-3.0)/4.5;s=S0*(1.0+.08*u);fr,A=cam(P1,750,440,s)
        q=mapq(A,[[495,30],[1005,30],[1005,175],[495,175]])
        warp_text(fr,'sky1',q,out((t-3.3)/.7),.95,.8,1-smooth((t-5.0)/.25))
        q=mapq(A,[[520,25],[980,25],[980,205],[520,205]])
        warp_text(fr,'sky2',q,out((t-5.3)/.8),.95,.8)
        cup(fr,t,out((t-3.9)/.5)*(1-smooth((t-7.1)/.3)))
        if t<3.25:g=1-smooth((t-3.0)/.25);fr=np.clip(fr*(1-g)+255*g,0,255).astype(np.uint8)
    elif t<11.0: # C: bedroom – the view shrinks into the window, then pan to the wall
        u=smooth((t-7.5)/1.0);s=S0*(1.75-.75*u);v=smooth((t-8.5)/1.0)
        cx=675+(1060-675)*v;cy=330+(470-330)*u
        fr,A=cam(P2,cx,cy,s)
        k=1-smooth((t-7.6)/.9)
        if k>0:   # the view sits in the window glass
            win=mapq(A,[[482,232],[868,232],[868,428],[482,428]])
            M=cv2.getPerspectiveTransform(np.float32([[300,150],[1200,150],[1200,750],[300,750]]),np.float32(win))
            vw=cv2.warpPerspective(P1,M,(W,H),flags=cv2.INTER_LINEAR)
            m=np.zeros((H,W),np.float32);cv2.fillConvexPoly(m,np.int32(win),1.)
            m=cv2.GaussianBlur(m,(0,0),3)[...,None]*k
            fr=(fr*(1-m)+vw*m).astype(np.uint8)
        q=mapq(A,[[905,360],[1300,360],[1300,560],[905,560]])
        warp_text(fr,'wall',q,out((t-9.3)/.8),.92,.85)
    elif t<13.5: # D: back on the street, wide
        u=(t-11.0)/2.5;s=S0*(1.12-.08*u);fr,A=cam(P3,560,470,s)
        q=mapq(A,[[330,40],[800,40],[800,300],[330,300]]);warp_text(fr,'sky3',q,out((t-11.2)/.7),.95,.8,1-smooth((t-12.3)/.2))
        q=mapq(A,[[320,90],[810,90],[810,230],[320,230]]);warp_text(fr,'sky4',q,out((t-12.5)/.6),.95,.8)
        if t<11.15:g=1-smooth((t-11.0)/.15);fr=np.clip(fr*(1-g)+255*g,0,255).astype(np.uint8)
    else:        # E: end card
        if END_BG is None:
            b,_=cam(P1,750,500,S0*1.1);b=cv2.GaussianBlur(b,(0,0),18);END_BG=(b*.25+NAVY*.75).astype(np.uint8)
        fr=END_BG.copy();k=smooth((t-13.5)/.35)
        if k<1:
            p,_=cam(P3,560,470,S0*1.04);fr=(p*(1-k)+fr*k).astype(np.uint8)
        put(fr,'price',W/2,720,out((t-13.65)/.35),sc=1+.15*(1-out((t-13.65)/.3)))
        put(fr,'det',W/2,890,out((t-13.95)/.35))
        put(fr,'cta',W/2,1230,out((t-14.3)/.4))
        cup(fr,t,.0)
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
