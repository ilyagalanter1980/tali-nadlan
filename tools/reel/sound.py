"""פסקול ל-m.wav. SFX_ONLY=1: רק אפקטים (עיפרון, נקישות, מעברים) – למיקס עם שיר מהבנק (remix.py), 120 פעימות לדקה: עיפרון, נקישות מנורה, מעברים וגרוב. הזמנים תואמים ל-render.py."""
import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import music as m,numpy as np,wave
from scipy.signal import butter,sosfilt
SFX=os.environ.get('SFX_ONLY')=='1'
SR=m.SR;N=int(17*SR);S=np.zeros((N,2));rng=np.random.default_rng(3)
def add(x,t,g=1,pan=0):
    i=int(t*SR);x=x[:N-i]
    S[i:i+len(x),0]+=x*g*(1-max(pan,0));S[i:i+len(x),1]+=x*g*(1+min(pan,0))
m.STYLES['reel']=dict(bpm=120,chords=[("D",1),("A#",0),("F",0),("C",0)],four=True,arp=True,bright=1.0)
if not SFX:
    g=m.make(9.5,'reel',7);i=int(3.5*SR);env=np.ones(len(g));f=int(.12*SR);env[-f:]=np.linspace(1,0,f);S[i:i+len(g)]+=g*env[:,None]*.62
# intro pad + end chord
def chord(root,mi,d,a,o=4):
    t=np.arange(int(d*SR))/SR;x=sum(np.sin(2*np.pi*q*t)+.4*np.sin(2*np.pi*q*1.004*t)+.25*np.sin(4*np.pi*q*t) for q in m.chord_notes(root,mi,o));return m.lp(x*np.minimum(1,t/a),2200)
if not SFX:
    x=chord("D",1,3.5,1.8);add(x*np.linspace(.4,1,len(x)),0,.035)
    x=chord("D",0,4,.02);t=np.arange(len(x))/SR;add(x*np.exp(-t*.75),13,.09)
    for k,nn in enumerate((74,78,81,86)):
        q=440*2**((nn-69)/12);t=np.arange(int(2.5*SR))/SR;add(np.sin(2*np.pi*q*t)*np.exp(-t*2.2),13+k*.125,.1,(-.4,.4)[k%2])
# pencil
for k in range(9):
    d=rng.uniform(.09,.2);z=rng.standard_normal(int(d*SR));z=sosfilt(butter(2,[2500,7500],'band',fs=SR,output='sos'),z);w=np.sin(np.linspace(0,np.pi,len(z)))**.7;add(z*w*(1+.4*np.sin(np.arange(len(z))/SR*2*np.pi*55)),.08+k*.2,.13,rng.uniform(-.5,.5))
# lamp clicks
for k,(tt,nn) in enumerate(((2.,74),(2.5,77),(3.,81))):
    c=rng.standard_normal(int(.012*SR))*np.exp(-np.arange(int(.012*SR))/SR*500);add(c,tt,.55)
    q=440*2**((nn-69)/12);t=np.arange(int(1.1*SR))/SR;add((np.sin(2*np.pi*q*t)+.35*np.sin(2*np.pi*q*2.76*t)*np.exp(-t*6))*np.exp(-t*4),tt,.26,(-.4,0,.4)[k])
def whoosh(land,d=.95,g=.5):
    n=int((d+.25)*SR);t=np.arange(n)/SR;z=rng.standard_normal(n);o=np.zeros(n);b=2048
    for j in range(0,n,b):
        q=j/SR/d;fc=300+5200*min(q,1)**2.2;sos=butter(2,[fc*.6,min(fc*1.7,18000)],'band',fs=SR,output='sos');seg=z[max(0,j-512):j+b];o[j:j+b]=sosfilt(sos,seg)[-len(z[j:j+b]):]
    e=np.where(t<d,(t/d)**2.6,np.exp(-(t-d)*16));add(o*e,land-d,g)
def boom(tt,g=.7):
    t=np.arange(int(1.1*SR))/SR;add(np.sin(2*np.pi*np.cumsum(38+75*np.exp(-t*14))/SR)*np.exp(-t*4.2),tt,g)
whoosh(3.5,.45,.45);boom(3.5,.8)
for l in(6.5,9.5,12.):whoosh(l);boom(l,.5)
boom(13,.6)
t=np.arange(N)/SR;S*=np.minimum(1,(17-t)/.7)[:,None]
S=np.tanh(S*1.25);S*=.89/np.abs(S).max()
with wave.open('m.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((S*32767).astype('<i2').tobytes())
