# מוזיקה לסרטון ההצלחות: שיר מהבנק + "חבטות" קטנות של כרטיס על השולחן בביטים + חותמת בסוף
# הרצה מתיקיית העבודה: python3 sound.py <נתיב לשיר>   (קורא את cfg.json)
import json,subprocess,sys,numpy as np
from scipy.io import wavfile
SR=48000;DUR=16.5
cfg=json.load(open('cfg.json'))
subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',str(cfg['music_offset']),'-t',str(DUR),'-i',sys.argv[1],'-ar',str(SR),'-ac','2','mus.wav'],check=True)
_,m=wavfile.read('mus.wav');m=m.astype(np.float32)/32768
n=int(SR*DUR);m=np.pad(m,((0,max(0,n-len(m))),(0,0)))[:n]
fx=np.zeros(n,np.float32)
def hit(t,g=1.,f=90):
    i=int(t*SR);L=int(.18*SR);k=np.arange(L)/SR
    s=np.sin(2*np.pi*f*k*(1-k*2))*np.exp(-k*28)+np.random.randn(L)*np.exp(-k*90)*.35
    e=min(n,i+L);fx[i:e]+=g*s[:e-i]
for b,(name,deal) in zip(cfg['beats'],cfg['order']):   # deal=1 כרטיס עסקה, 0 תמונת אנשים
    hit(b,.8 if deal else .55)
hit(13.75,1.3,70)   # החותמת "נמכר!"
fx=np.stack([fx,fx],1)
# מוזיקה: כניסה רכה, יציאה ב-1.2 שניות האחרונות
env=np.ones(n,np.float32);a=int(.25*SR);env[:a]=np.linspace(0,1,a);r=int(1.2*SR);env[-r:]=np.linspace(1,0,r)
mix=m*env[:,None]*.9+fx*.35
mix=mix/max(1e-6,np.abs(mix).max())*.89
wavfile.write('m_raw.wav',SR,(mix*32767).astype(np.int16))
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','m_raw.wav','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar',str(SR),'m.wav'],check=True)
