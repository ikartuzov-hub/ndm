# Эп. 10 · Treino «Ligar tradutor» — рендер: python3 render.py <lang> <папка>  → 9:16 и 1:1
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
        pg.evaluate(f"render({i/FPS})"); pg.screenshot(path=str(fr/f'{i:04d}.jpg'),type='jpeg',quality=92)
    b.close()
# ---- звук: без голоса; вступление — «Тёплая звезда» (две ноты вверх, перелив, тёплый аккорд) ----
sr=44100; a=np.zeros(int(DUR*sr)+sr)
def add(t,sig,g=1):
    i=int(t*sr); j=min(len(a),i+len(sig)); a[i:j]+=sig[:j-i]*g
def tone(f,d,dec=6):
    t=np.linspace(0,d,int(sr*d),False); env=np.exp(-dec*t)*np.minimum(1,t*200)
    return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*env
def pad(f,d):
    t=np.linspace(0,d,int(sr*d),False); env=np.minimum(1,t/.4)*np.exp(-1.2*t)
    return sum(np.sin(2*np.pi*f*k*t)/k for k in (1,2,3))*env
def click(t0): add(t0, tone(1800,.06,60), .2); add(t0+.02, tone(900,.08,40), .12)
def swoosh(t0,d=.8,g=.12):
    t=np.linspace(0,d,int(sr*d),False); n=np.random.default_rng(int(t0*10)).uniform(-1,1,len(t))
    k=np.ones(40)/40; n=np.convolve(n,k,'same'); env=np.sin(np.pi*t/d)**2; add(t0,n*env,g)
I=6.0
# вступление
swoosh(0,1.0,.18)
add(.2,tone(523,.5,5),.2); add(.36,tone(784,.7,4),.2)                         # проснулся
rng=np.random.default_rng(3)
for k in range(16): add(.6+k*.08,tone(float(rng.choice([1046,1175,1318,1568,1760,2093])),.35,9),.06)   # перелив искр
for f in (262,330,392,523): add(2.3,pad(f,3.0),.06)                           # тёплый аккорд под титр
add(2.35,tone(1046,.9,3),.08)
swoosh(4.2,.7,.14); add(4.5,tone(659,.4,5),.1); add(4.62,tone(988,.5,5),.08)  # раскол на две половины
swoosh(5.3,.7,.12); add(5.6,tone(1318,.6,4),.07)
# эпизод (+6 с)
for i,t0 in enumerate([.3,1.3]): add(I+t0,tone(440,.18,12),.08); add(I+t0+.12,tone(392,.2,12),.06)   # чужая речь
add(I+1.5,tone(220,.4,8),.1); add(I+1.8,tone(196,.4,8),.1)                    # «?»
add(I+4.0,tone(660,.3,8),.15); add(I+4.15,tone(880,.3,8),.12)                  # Зé
click(I+6.15)                                                                  # телефон на прилавке
add(I+6.2,tone(523,.4,5),.14); add(I+6.35,tone(784,.6,4),.14)                  # шар проснулся
for t0 in (7.3,8.3,9.4,10.4,12.2,12.9): add(I+t0,tone(1175,.12,20),.06)       # «твоя очередь»
for t0 in (7.9,10.0,12.5): add(I+t0,tone(1568,.25,10),.05)                    # слово через шар
for i,f in enumerate([659,784,1046]): add(I+13.0+i*.09,tone(f,.6,4),.12)       # продажа
for i in range(3): click(I+13.6+i*.18)                                          # монеты
add(I+16.1,tone(196,.5,5),.12)                                                  # заряд на исходе
click(I+16.3); swoosh(I+17.1,.5,.1)                                             # карточка → ушла
for k,f in enumerate([523,659,784,1046,1318]): add(I+17.4+k*.07,tone(f,.5,5),.08)   # перезарядка
for i,f in enumerate([523,659,784,1046]): add(I+19.2+i*.12,tone(f,.9,3),.13)   # финал
add(I+20.3,tone(1046,.7,2),.1); add(I+20.3,tone(1568,.7,2),.07)
a=a[:int(DUR*sr)]; a=np.tanh(a*1.4)*.8
import wave
wav=S/f'audio_{lang}.wav'
with wave.open(str(wav),'w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a*32767).astype('<i2').tobytes())
out9=S/f'treino_ze_{lang}_9x16.mp4'; out1=S/f'treino_ze_{lang}_1x1.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i',str(fr/'%04d.jpg'),'-i',str(wav),
  '-vf','format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','20','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',str(out9)],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',str(out9),'-vf','crop=1080:1080:0:420,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','20','-c:a','copy','-movflags','+faststart',str(out1)],check=True)
print(out9, out9.stat().st_size//1024,'KB;', out1, out1.stat().st_size//1024,'KB')
