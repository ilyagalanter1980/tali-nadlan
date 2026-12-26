"""נכס 120 – פסקול מקורי ל-m.wav (16.5 שניות). הזמנים תואמים ל-render.py:
עיפרון 0-1, חריקת דלת 1.45, נקישה 1.5, כניסה 2.6, אור החלון 5.6, מעבר מהיר 8.6, צפצוף מזגן 10.7, עיפרון 11.6, סיום 13.6."""
import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
import music as m,numpy as np,wave
from scipy.signal import butter,sosfilt
SFX=os.environ.get('SFX_ONLY')=='1'   # רק אפקטים, למיקס עם שיר מהבנק (../remix.py)
SR=m.SR;D=17.0;N=int(D*SR);S=np.zeros((N,2));rng=np.random.default_rng(12)
def add(x,t,g=1,pan=0):
    i=int(t*SR);x=x[:max(0,N-i)]
    S[i:i+len(x),0]+=x*g*(1-max(pan,0));S[i:i+len(x),1]+=x*g*(1+min(pan,0))
def bp(x,lo,hi):return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
# groove from 2.6 to 13.6
m.STYLES['n120']=dict(bpm=118,chords=[("A",1),("F",0),("C",0),("G",0)],four=True,arp=True,bright=.95)
g=m.make(11.2,'n120',120) if not SFX else np.zeros((int(.2*SR),2));e=np.ones(len(g));f=int(.15*SR);e[-f:]=np.linspace(1,0,f);i=int(2.6*SR);S[i:i+len(g)]+=g*e[:,None]*.62
def chord(root,mi,d,a,o=4):
    t=np.arange(int(d*SR))/SR;x=sum(np.sin(2*np.pi*q*t)+.4*np.sin(2*np.pi*q*1.004*t) for q in m.chord_notes(root,mi,o));return m.lp(x*np.minimum(1,t/a),2000)
if not SFX:x=chord("A",1,2.8,1.2);add(x*np.linspace(.3,1,len(x)),0,.03)
# pencil
for k in range(6):
    d=rng.uniform(.1,.2);z=bp(rng.standard_normal(int(d*SR)),2500,7500);w=np.sin(np.linspace(0,np.pi,len(z)))**.7;add(z*w,.05+k*.16,.12,rng.uniform(-.5,.5))
for k in range(5):
    d=rng.uniform(.1,.2);z=bp(rng.standard_normal(int(d*SR)),2500,7500);w=np.sin(np.linspace(0,np.pi,len(z)))**.7;add(z*w,11.6+k*.15,.1,rng.uniform(-.5,.5))
# door: latch click + soft creak (pitch-swept resonant noise)
c=rng.standard_normal(int(.015*SR))*np.exp(-np.arange(int(.015*SR))/SR*400);add(bp(c,800,4000),1.42,.9)
n=int(.6*SR);t=np.arange(n)/SR;fq=320+180*np.sin(t*9)+120*t
cr=np.sin(2*np.pi*np.cumsum(fq)/SR)*(1+.6*np.sign(np.sin(2*np.pi*np.cumsum(fq*.5)/SR)))*.25
add(bp(cr*np.sin(np.pi*t/t[-1])**.5,250,2500),1.5,.18)
def whoosh(land,d=.6,g=.5,up=True):
    n=int((d+.25)*SR);t=np.arange(n)/SR;z=rng.standard_normal(n);o=np.zeros(n);b=2048
    for j in range(0,n,b):
        q=min(j/SR/d,1);fc=300+5200*(q if up else 1-q)**2;o[j:j+b]=bp(z[max(0,j-512):j+b],max(fc*.6,60),min(fc*1.7,18000))[-len(z[j:j+b]):]
    e=np.where(t<d,(t/d)**2.4,np.exp(-(t-d)*16));add(o*e,land-d,g)
def boom(tt,g=.6):
    t=np.arange(int(1.1*SR))/SR;add(np.sin(2*np.pi*np.cumsum(38+75*np.exp(-t*14))/SR)*np.exp(-t*4.2),tt,g)
whoosh(2.6,.65,.45);boom(2.6,.7)
# window light: rising shimmer into 5.6
n=int(1.1*SR);t=np.arange(n)/SR;sh=sum(np.sin(2*np.pi*q*t) for q in(1760,2217,2637))*(t/t[-1])**2;add(sh,4.5,.025);whoosh(5.6,1.0,.4)
whoosh(8.6,.28,.55);boom(8.6,.45)
# AC beep-beep
for k in(0,.16):
    t=np.arange(int(.09*SR))/SR;add(np.sin(2*np.pi*2350*t)*np.minimum(1,t/.004)*np.minimum(1,(.09-t)/.01),10.7+k,.12)
whoosh(12.0,.5,.3);boom(13.6,.55)
if not SFX:
  x=chord("A",1,3,.02);t=np.arange(len(x))/SR;add(x*np.exp(-t*.8),13.6,.08)
for k,nn in enumerate(() if SFX else (69,72,76,81)):
    q=440*2**((nn-69)/12);t=np.arange(int(2.2*SR))/SR;add(np.sin(2*np.pi*q*t)*np.exp(-t*2.4),13.6+k*.12,.09,(-.4,.4)[k%2])
t=np.arange(N)/SR;S*=np.minimum(1,(D-t)/.6)[:,None]
S=np.tanh(S*1.25);S*=.89/np.abs(S).max()
with wave.open('m.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((S*32767).astype('<i2').tobytes())
