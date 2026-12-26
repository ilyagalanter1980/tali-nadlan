"""נכס 124 – פסקול: שיר עם מילים מהבנק (vocal-7, 110 BPM, ה-drop על 3.0) + נקישת מנעול ומעברים.
python3 sound.py <song.mp3> [offset]  →  m.wav"""
import sys,subprocess,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
SR=48000;DUR=17.0;N=int(SR*DUR);song=sys.argv[1];off=float(sys.argv[2]) if len(sys.argv)>2 else 51.62
subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',str(off),'-t',str(DUR),'-i',song,'-ar',str(SR),'-ac','2','mus.wav'],check=True)
_,m=wavfile.read('mus.wav');m=m.astype(np.float32)/32768;m=np.pad(m,((0,max(0,N-len(m))),(0,0)))[:N]
t=np.arange(N)/SR;env=np.clip((DUR-t)/1.3,0,1)*np.clip(t/.2,0,1)
fx=np.zeros((N,2),np.float32);rng=np.random.default_rng(9)
def add(x,tt,g=1.):
    i=int(tt*SR);x=x[:N-i];fx[i:i+len(x)]+=x[:,None]*g
def bp(x,lo,hi):return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def whoosh(land,d=.7,g=.5):
    n=int((d+.25)*SR);k=np.arange(n)/SR;z=rng.standard_normal(n);o=np.zeros(n);b=2048
    for j in range(0,n,b):
        q=min(j/SR/d,1);fc=300+5200*q**2;o[j:j+b]=bp(z[max(0,j-512):j+b],max(fc*.6,60),min(fc*1.7,18000))[-len(z[j:j+b]):]
    add(o*np.where(k<d,(k/d)**2.4,np.exp(-(k-d)*16)),land-d,g)
def boom(tt,g=.5):
    k=np.arange(int(1.0*SR))/SR;add(np.sin(2*np.pi*np.cumsum(38+75*np.exp(-k*14))/SR)*np.exp(-k*4.2),tt,g)
def pop(tt,g=.2):
    k=np.arange(int(.12*SR))/SR;add(np.sin(2*np.pi*(600+900*np.exp(-k*40))*k)*np.exp(-k*30),tt,g)
B=60/110.0;T2=3.0+7*B;T3=T2+6*B;T4=T3+5*B
def click(tt,g=.5):
    k=np.arange(int(.05*SR))/SR;add(bp(rng.standard_normal(len(k)),1500,6000)*np.exp(-k*120),tt,g)
click(2.25,.45);click(2.42,.35)
whoosh(3.0,.65,.5);boom(3.0,.55)
whoosh(T2,.35,.35);whoosh(T3,.35,.35);whoosh(T4,.75,.45);boom(T4,.5)
mix=m*env[:,None]*.9+fx*.7
mix=mix/max(1e-6,np.abs(mix).max())*.89
wavfile.write('m_raw.wav',SR,(mix*32767).astype(np.int16))
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','m_raw.wav','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar',str(SR),'m.wav'],check=True)
