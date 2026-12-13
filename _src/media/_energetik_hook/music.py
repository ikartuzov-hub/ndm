# Два космических трека для «Энергетик-крючка» на нотах «Тёплой звезды» (D: ре–фа#–ля; хор из 3 расстроенных голосов 0/±7 центов + эхо)
import numpy as np, wave, sys
from scipy.signal import lfilter, butter
SR=44100
def env_adsr(n,a,d,s,r,sr=SR):
    a,d,r=int(a*sr),int(d*sr),int(r*sr); e=np.ones(n)*s
    e[:a]=np.linspace(0,1,a,False) if a else e[:a]; e[a:a+d]=np.linspace(1,s,len(e[a:a+d]),False)
    if r: e[-r:]*=np.linspace(1,0,r)
    return e
def chorus(f,dur,shape='tri',sr=SR):
    t=np.arange(int(dur*sr))/sr; out=0
    for det in (0,-7,7):
        ff=f*2**(det/1200); ph=2*np.pi*ff*t+np.random.default_rng(int(f)).uniform(0,6.28)
        if shape=='sin': w=np.sin(ph)
        elif shape=='tri': w=2/np.pi*np.arcsin(np.sin(ph))
        else: w=sum(np.sin(k*ph)/k for k in range(1,7))*.6   # мягкая «пила»
        out=out+w
    return out/3
def lp(x,fc,order=2): b,a=butter(order,fc/(SR/2)); return lfilter(b,a,x)
def hp(x,fc,order=2): b,a=butter(order,fc/(SR/2),'high'); return lfilter(b,a,x)
def echo(x,dt,fb,mix,taps=6):
    y=x.copy(); d=int(dt*SR)
    for k in range(1,taps+1):
        g=mix*fb**(k-1); 
        if d*k<len(x): y[d*k:]+=x[:-d*k]*g
    return y
class Mix:
    def __init__(s,dur): s.L=np.zeros(int(dur*SR)); s.R=np.zeros(int(dur*SR))
    def add(s,t,x,g=1,pan=0):
        i=int(t*SR); j=min(len(s.L),i+len(x)); 
        if j<=i: return
        s.L[i:j]+=x[:j-i]*g*(1-max(0,pan)); s.R[i:j]+=x[:j-i]*g*(1+min(0,pan))
    def save(s,path,fade_in=.02,fade_out=1.2):
        L,R=s.L,s.R; n=len(L); fi,fo=int(fade_in*SR),int(fade_out*SR)
        for ch in (L,R): ch[:fi]*=np.linspace(0,1,fi); ch[-fo:]*=np.linspace(1,0,fo)**1.5
        m=max(np.abs(L).max(),np.abs(R).max()); L=np.tanh(L/m*1.6)*.82; R=np.tanh(R/m*1.6)*.82
        st=np.empty(2*n); st[0::2]=L; st[1::2]=R
        with wave.open(path,'w') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype('<i2').tobytes())
N=lambda m:440*2**((m-69)/12)   # MIDI → Гц
def note(f,dur,shape='tri',a=.01,d=.15,s=.6,r=.2,cut=3000):
    x=chorus(f,dur+r,shape)*env_adsr(int((dur+r)*SR),a,d,s,r); return lp(x,cut)
def kick():
    t=np.arange(int(.5*SR))/SR; f=52+80*np.exp(-t*28); e=np.exp(-t*9); e[:130]*=np.linspace(0,1,130); e[-800:]*=np.linspace(1,0,800)
    return lp(np.sin(2*np.pi*np.cumsum(f)/SR)*e,900)
def hat(seed):
    n=np.random.default_rng(seed).uniform(-1,1,int(.07*SR)); y=hp(np.concatenate([np.zeros(400),n]),7000)[400:]
    e=np.exp(-np.arange(len(y))/SR*60); e[:120]*=np.linspace(0,1,120); return lp(y*e,11000)*.8
def riser(dur,seed=1):
    n=np.random.default_rng(seed).uniform(-1,1,int(dur*SR)); t=np.linspace(0,1,len(n)); y=np.zeros_like(n)
    for k,(a,b) in enumerate([(0,.25),(.25,.5),(.5,.75),(.75,1)]):
        i,j=int(a*len(n)),int(b*len(n)); y[i:j]=lp(n[i:j],800+6000*b)
    return y*t**2
def wake(m,t0,g=.5):  # подпись Энергетика: две ноты вверх (D4 → A4)
    m.add(t0,echo(note(293.66,.5,'tri',a=.04,d=.3,s=.4,r=.5),.3,.4,.5),g,-.2); m.add(t0+.22,echo(note(440,.6,'tri',a=.04,d=.3,s=.4,r=.6),.3,.4,.5),g,.2)

def track_orbita(path,dur=12.0,F=2.4):
    """«Орбита»: 112 bpm, бодро и чуть таинственно. D | C/D | Bm | D (миксолидийская тайна bVII)."""
    m=Mix(dur); bpm=112; b=60/bpm; s16=b/4; bar=4*b
    wake(m,0.0,.55)
    chords=[[62,66,69,74],[60,64,67,72],[59,62,66,71],[62,66,69,76]]   # D, C, Bm, D(add9)
    bass=[38,38,35,38]                                                 # D2 педаль, на Bm — B1
    t0=.6
    for k in range(int((dur-t0)/bar)+1):
        ch=chords[k%4]; bs=bass[k%4]; tb=t0+k*bar
        for i in range(8):     # пульс баса восьмыми, «дышит» как сайдчейн
            m.add(tb+i*2*s16, note(N(bs),2*s16*.9,'saw',a=.005,d=.08,s=.5,r=.05,cut=700),.55)
        pat=[0,2,1,3,2,1,3,2]*2   # арпеджио шестнадцатыми — ноты Энергетика
        for i,p in enumerate(pat):
            f=N(ch[p]+12)
            m.add(tb+i*s16, note(f,s16*.8,'tri',a=.004,d=.06,s=.3,r=.08,cut=4200), .16, (-.5 if i%2 else .5))
        for i in range(4): m.add(tb+i*b, kick(), .5 if k>0 or i>1 else 0)
        for i in range(4): m.add(tb+i*b+b/2, hat(k*8+i), .12)
    # пэд-подушка: хор с эхом
    for k in range(int(dur/bar)+1):
        ch=chords[k%4]
        for p in ch[:3]: m.add(t0+k*bar, lp(chorus(N(p),bar+.6,'sin')*env_adsr(int((bar+.6)*SR),.5,.4,.7,.6),1800), .07)
    m.add(F-1.0,riser(1.0,3),.35)                                          # нарастание к вспышке ядра (~2,4 с)
    for i,f in enumerate([146.83,220,293.66,369.99,440,587.33,739.99,880]):   # перелив «зарядки» на вспышке
        m.add(F+i*.07, echo(note(f,.5,'tri',a=.01,d=.2,s=.3,r=.6),.27,.45,.5), .22, (-.6+i*.17))
    m.add(F,kick(),.7)
    m.save(path)

def track_zvezda(path,dur=12.0,F=2.4):
    """«Звёздный пульс»: 92 bpm, таинственнее и шире. D | B♭/D | G/D | D(add9) — тёплая звезда в космосе."""
    m=Mix(dur); bpm=92; b=60/bpm; bar=4*b
    wake(m,0.0,.5)
    # гул-дрон D2+A2 с медленным «дыханием» фильтра
    t=np.arange(int(dur*SR))/SR; dr=(chorus(73.42,dur,'saw')+.7*chorus(110,dur,'saw'))
    lfo=900+600*np.sin(2*np.pi*t/ (2*b))   # дышит в такт шара
    y=np.zeros_like(dr); blk=2048
    for i in range(0,len(dr),blk): y[i:i+blk]=lp(dr[i:i+blk],float(lfo[i]),1)
    m.add(0,y*env_adsr(len(y),1.2,.5,1,.5),.22)
    chords=[[62,66,69],[62,65,70],[62,67,71],[62,64,66,69]]
    t0=.4
    for k in range(int((dur-t0)/bar)+1):
        tb=t0+k*bar; ch=chords[k%4]
        for p in ch: m.add(tb, lp(chorus(N(p),bar+.8,'tri')*env_adsr(int((bar+.8)*SR),.6,.6,.6,.8),2200), .09)
        # «сердце» шара: два мягких удара
        for i in range(4):
            m.add(tb+i*b, kick(),.45); m.add(tb+i*b+.18, kick(),.22)
        for i in range(8): m.add(tb+i*b/2, hat(100+k*8+i), .07 if i%2 else .11)
    # колокольчик-мотив Энергетика: фа# – ля – ре – ми (сверху), с долгим эхом
    motif=[(78,0),(81,.5),(86,1),(88,1.75),(86,2.5),(81,3)]
    for rep in range(3):
        for mi,dt in motif:
            m.add(t0+.2+rep*bar+dt*b, echo(note(N(mi),.25,'sin',a=.003,d=.25,s=.15,r=.8,cut=6000),.49,.5,.55), .17, (.4 if mi%2 else -.4))
    m.add(F-.9,riser(.9,7),.3)
    for i,f in enumerate([146.83,220,293.66,369.99,440,587.33,739.99,880]):
        m.add(F+i*.09, echo(note(f,.6,'sin',a=.01,d=.25,s=.35,r=.8),.33,.5,.5), .2, (.6-i*.17))
    m.save(path)

track_orbita('/home/claude/music/track_A_orbita.wav',F=3.5)
track_zvezda('/home/claude/music/track_B_zvezdny_puls.wav',F=3.7)
print('ok')
