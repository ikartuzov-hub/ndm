import sys, subprocess, pathlib
import numpy as np
from playwright.sync_api import sync_playwright
FPS=25; S=pathlib.Path(sys.argv[2]); S.mkdir(parents=True,exist_ok=True)
lang=sys.argv[1]; fr=S/f'frames_{lang}'; fr.mkdir(exist_ok=True)
here=pathlib.Path(__file__).resolve().parent
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1080,'height':1920})
    pg.goto((here/'scene.html').as_uri()); pg.wait_for_timeout(600)
    pg.evaluate(f"setLang('{lang}')"); DUR=pg.evaluate("DUR")
    n=int(DUR*FPS)
    for i in range(n):
        pg.evaluate(f"render({i/FPS})"); pg.screenshot(path=str(fr/f'{i:04d}.png'))
    b.close()
# ---- audio ----
sr=44100; a=np.zeros(int(DUR*sr))
def add(t,sig,g=1):
    i=int(t*sr); j=min(len(a),i+len(sig)); a[i:j]+=sig[:j-i]*g
def tone(f,d,dec=6):
    t=np.linspace(0,d,int(sr*d),False); env=np.exp(-dec*t)
    return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*env
def click(t0): add(t0, tone(1800,.06,60), .25); add(t0+.02, tone(900,.08,40), .15)
def noise(d,dec=20):
    t=np.linspace(0,d,int(sr*d),False); return np.random.default_rng(1).uniform(-1,1,len(t))*np.exp(-dec*t)
add(1.15, noise(.12,40), .5); add(1.15, tone(1400,.05,80), .3)            # CLIC
add(1.4, tone(220,.4,8), .12); add(1.7, tone(196,.4,8), .12)               # oh no
for i in range(3): add(1.5+i*.6, tone(900,.08,30), .1)                     # dog barks
add(4.0, tone(660,.3,8), .15); add(4.15, tone(880,.3,8), .12)               # Zé appears
for i in range(3): click(7.45+i*1.1); add(7.6+i*1.1, tone([784,880,523][i],.3,8), .1)   # options
add(12.2, tone(1200,.2,10), .08); click(12.85)                              # key flies, turns
for i,f in enumerate([659,784,1046]): add(13.45+i*.09, tone(f,.6,4), .12)   # 0 €
add(16.0, noise(.15,25), .1); add(16.25, tone(196,.4,6), .22); add(16.3, tone(147,.5,6), .18)  # bill ×3 buzz
add(18.95, tone(1046,.2,10), .1)                                            # card on leash
for i,f in enumerate([523,659,784,1046]): add(19.2+i*.12, tone(f,.9,3), .14) # finale
add(20.3, tone(1046,.7,2), .1); add(20.3, tone(1568,.7,2), .07)
a=np.tanh(a*1.4)*.8
import wave
wav=S/f'audio_{lang}.wav'
with wave.open(str(wav),'w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a*32767).astype('<i2').tobytes())
out9=S/f'clic_ze_{lang}_9x16.mp4'; out1=S/f'clic_ze_{lang}_1x1.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i',str(fr/'%04d.png'),'-i',str(wav),
  '-vf','format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','20','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',str(out9)],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',str(out9),'-vf','crop=1080:1080:0:420,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','20','-c:a','copy','-movflags','+faststart',str(out1)],check=True)
print(out9, out9.stat().st_size//1024,'KB;', out1, out1.stat().st_size//1024,'KB')
