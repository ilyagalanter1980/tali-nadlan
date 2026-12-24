#!/usr/bin/env python3
"""להקה מדגימות של כלים אמיתיים – מוזיקה מקורית לסרטוני הנכסים.
כלים: FluidR3_GM soundfont (Frank Wen), CC BY 3.0, דרך gleitz/midi-js-soundfonts.
python3 tools/band.py <out.wav> [seconds] [style] [seed]
style: pop (שמח, קצבי) | strings (כינורות, מרגש) | lounge (פסנתר ובס, רגוע-יוקרתי) | funk (בס קופצני, אנרגטי)
הדגימות נשמרות ב-~/.cache/tali-band (לא בריפו).
"""
import os,sys,subprocess,wave,numpy as np,urllib.request
from scipy.signal import butter,sosfilt
SR=44100
BASE='https://raw.githubusercontent.com/gleitz/midi-js-soundfonts/gh-pages/FluidR3_GM'
CACHE=os.path.expanduser('~/.cache/tali-band')
NAMES=['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B']
def nn(m):return f'{NAMES[m%12]}{m//12-1}'
_S={}
def sample(inst,m):
    k=(inst,m)
    if k in _S:return _S[k]
    d=os.path.join(CACHE,inst);os.makedirs(d,exist_ok=True);f=os.path.join(d,nn(m)+'.mp3')
    if not os.path.exists(f):urllib.request.urlretrieve(f'{BASE}/{inst}-mp3/{nn(m)}.mp3',f)
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    x=np.frombuffer(raw,np.float32).copy();_S[k]=x;return x
def lp(x,f):return sosfilt(butter(2,f,'low',fs=SR,output='sos'),x)
def hp(x,f):return sosfilt(butter(2,f,'high',fs=SR,output='sos'),x)
def env(n,a=.005,r=.1):
    t=np.arange(n)/SR;e=np.minimum(1,t/max(a,1e-4));rel=int(r*SR)
    if rel and n>rel:e[-rel:]*=np.linspace(1,0,rel)
    return e
CH={'Am':(57,[57,60,64]),'F':(53,[53,57,60]),'C':(48,[52,55,60]),'G':(55,[55,59,62]),'Dm':(50,[50,53,57]),'Em':(52,[52,55,59]),
    'Bb':(46,[50,53,58]),'D':(50,[50,54,57]),'E':(52,[52,56,59]),'Fmaj7':(53,[53,57,60,64])}
STY={
 'pop':    dict(bpm=112,prog=['Am','F','C','G'],bass='electric_bass_finger',pad='string_ensemble_1',keys='acoustic_grand_piano',arp='pizzicato_strings',lead='violin',drums='pop'),
 'strings':dict(bpm=96, prog=['F','C','Dm','Bb'],bass='cello',pad='string_ensemble_1',keys=None,arp='pizzicato_strings',lead='violin',drums='soft'),
 'lounge': dict(bpm=92, prog=['Dm','Am','Bb','C'],bass='acoustic_bass',pad='string_ensemble_2',keys='electric_piano_1',arp=None,lead='vibraphone',drums='soft'),
 'funk':   dict(bpm=118,prog=['Em','G','D','C'],bass='slap_bass_1',pad='string_ensemble_1',keys='electric_piano_2',arp='pizzicato_strings',lead='violin',drums='pop'),
}
def make(seconds=15.,style='pop',seed=0):
    s=STY[style];rng=np.random.default_rng(seed);beat=60/s['bpm'];bar=4*beat;N=int((seconds+2)*SR)
    L=np.zeros(N);R=np.zeros(N)
    def add(x,t,g=1.,pan=0.):
        i=int(t*SR)
        if i>=N:return
        x=x[:N-i]*g;L[i:i+len(x)]+=x*(1-max(pan,0));R[i:i+len(x)]+=x*(1+min(pan,0))
    def note(inst,m,t,dur,g,pan=0.,a=.005,r=.12):
        x=sample(inst,m);n=min(len(x),int((dur+r)*SR));add(x[:n]*env(n,a,r),t,g,pan)
    nb=int(np.ceil(seconds/bar))
    # melody motif (scale degrees over the bar's chord), varied per seed
    motifs=[[0,2,1,0,None,2,3,2],[2,None,1,2,3,None,2,1],[0,1,2,None,2,1,0,None]]
    mot=motifs[seed%len(motifs)]
    for b in range(nb):
        root,tri=CH[s['prog'][b%len(s['prog'])]];t0=b*bar;sec=b//4   # sec 0: intro-ish, later fuller
        # pad: long chord, fades in
        for k,m in enumerate(tri):note(s['pad'],m,t0,bar,.09 if b else .06,(-.3,0,.3,0)[k%4],a=.25,r=.3)
        # bass
        bm=root-12 if root>=50 else root
        if s['bass'] in('cello','acoustic_bass'):pat=[(0,1.5),(1.5,.5),(2,1.5),(3.5,.5)]
        else:pat=[(0,.5),(.75,.25),(1.5,.5),(2,.5),(2.75,.25),(3,.5),(3.5,.5)]
        for i,(p,d) in enumerate(pat):
            m=bm+(12 if s['bass']=='slap_bass_1' and i in(1,4) else 0)+(7 if i==len(pat)-1 and b%2 else 0)
            note(s['bass'],m,t0+p*beat,d*beat*.95,.55 if s['bass']!='cello' else .5,r=.06)
        # keys: off-beat stabs
        if s['keys'] and b>0:
            for p in((1,3) if style!='lounge' else (0,2.5)):
                for m in tri:note(s['keys'],m+12 if style!='lounge' else m,t0+p*beat,.35*beat,.12,.2,r=.08)
        # arp: pizzicato 8ths
        if s['arp']:
            seq=[0,1,2,1,0,2,1,2]
            for i,q in enumerate(seq):note(s['arp'],tri[q%len(tri)]+12,t0+i*beat/2,beat/2,.16,(-.4,.4)[i%2],r=.05)
        # lead melody from bar 2
        if b>=1 and s['lead']:
            for i,q in enumerate(mot):
                if q is None:continue
                scale=tri+[tri[0]+12];m=scale[q%len(scale)]+12
                if b%4==3 and i==len(mot)-1:m+=2
                note(s['lead'],m,t0+i*beat/2,beat*.55,.2,.05,a=.02,r=.12)
        # drums
        for k in range(4):
            tb=t0+k*beat
            if s['drums']=='pop' or k in(0,2):
                n=int(.35*SR);t=np.arange(n)/SR;add(np.sin(2*np.pi*np.cumsum(48+90*np.exp(-t*30))/SR)*np.exp(-t*9),tb,.55 if b else .35)
            if k in(1,3) and b>0:
                n=int(.2*SR);z=sosfilt(butter(2,[900,4000],'band',fs=SR,output='sos'),rng.standard_normal(n));add(z*np.exp(-np.arange(n)/SR*28),tb,.28 if s['drums']=='pop' else .14)
            for h in((.5,) if s['drums']=='soft' else (0,.5)):
                n=int(.05*SR);add(hp(rng.standard_normal(n),7000)*np.exp(-np.arange(n)/SR*90),tb+h*beat,.07,.25)
    st=np.stack([L,R],1)[:int(seconds*SR)]
    t=np.arange(len(st))/SR;st*=np.minimum(1,t/.05)[:,None]*np.minimum(1,(seconds-t)/1.2)[:,None]
    # gentle glue: soft clip + normalize
    st=np.tanh(st*1.3);st*=.9/(np.abs(st).max()+1e-9);return st
def write(path,seconds=15.,style='pop',seed=0):
    st=make(seconds,style,seed)
    with wave.open(path,'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((st*32767).astype('<i2').tobytes())
if __name__=='__main__':
    a=sys.argv[1:];write(a[0],float(a[1]) if len(a)>1 else 15.,a[2] if len(a)>2 else 'pop',int(a[3]) if len(a)>3 else 0)
