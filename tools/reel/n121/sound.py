"""נכס 121 – פסקול: שיר מהבנק (corporate-1, ~120 BPM, הכניסה החזקה על 3.0) + אפקטים של מעלית.
python3 sound.py <song.mp3> [offset]   →  m.wav"""
import sys,subprocess,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
SR=48000;DUR=17.0;N=int(SR*DUR);song=sys.argv[1];off=float(sys.argv[2]) if len(sys.argv)>2 else 14.08
subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',str(off),'-t',str(DUR),'-i',song,'-ar',str(SR),'-ac','2','mus.wav'],check=True)
_,m=wavfile.read('mus.wav');m=m.astype(np.float32)/32768;m=np.pad(m,((0,max(0,N-len(m))),(0,0)))[:N]
t=np.arange(N)/SR
env=np.ones(N,np.float32)
env*=np.where(t<3.0,.45+.15*t/3,1)          # quieter during the ride, full at the ding
env*=np.clip((DUR-t)/1.3,0,1);env*=np.clip(t/.25,0,1)
fx=np.zeros((N,2),np.float32);rng=np.random.default_rng(5)
def add(x,tt,g=1.,pan=0.):
    i=int(tt*SR);x=x[:N-i];fx[i:i+len(x),0]+=x*g*(1-max(pan,0));fx[i:i+len(x),1]+=x*g*(1+min(pan,0))
def ding(tt,g=.5):
    for f,d in((1318.5,0),(1046.5,.22)):
        k=np.arange(int(1.6*SR))/SR;add((np.sin(2*np.pi*f*k)+.3*np.sin(2*np.pi*f*2.01*k))*np.exp(-k*3.2),tt+d,g)
def slide(tt,d=.35,g=.35):
    n=int(d*SR);z=rng.standard_normal(n);z=sosfilt(butter(2,[300,2500],'band',fs=SR,output='sos'),z)
    add(z*np.sin(np.linspace(0,np.pi,n))**1.5,tt,g)
def thud(tt,g=.5):
    k=np.arange(int(.25*SR))/SR;add(np.sin(2*np.pi*70*k)*np.exp(-k*22),tt,g)
def click(tt,g=.18):
    k=np.arange(int(.03*SR))/SR;add(rng.standard_normal(len(k))*np.exp(-k*300),tt,g)
hum=sosfilt(butter(2,[60,240],'band',fs=SR,output='sos'),rng.standard_normal(int(3.1*SR)))
add(hum*np.clip(np.arange(len(hum))/SR/0.3,0,1)*np.clip((3.1-np.arange(len(hum))/SR)/.2,0,1),0,.12)
for n in range(8):click(.35+n*.3)
ding(2.92,.42);slide(3.0,.42)
for a,b,c in((5.72,6.0,6.34),(8.72,9.0,9.34),(11.72,12.0,12.34)):
    slide(a,b-a,.3);thud(b,.35);slide(b,c-b,.3)
slide(13.2,.3,.3);thud(13.5,.45);ding(13.5,.3)
mix=m*env[:,None]*.85+fx*.8
mix=mix/max(1e-6,np.abs(mix).max())*.89
wavfile.write('m_raw.wav',SR,(mix*32767).astype(np.int16))
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','m_raw.wav','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar',str(SR),'m.wav'],check=True)
