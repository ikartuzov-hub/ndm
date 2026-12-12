# Эп. 10 · живой крючок Veo (просьба Игоря 12.12 18:24: «4–5 с, именно с Энергетиком»).
# python3 assemble_veo.py <veo.mp4> <папка с treino_ze_<lang>_9x16.mp4> <lang...>
# Крючок: Veo 3.1 Lite v1, отрезок 1,2–5,9 с (вспышка ядра и взрыв искр) → наплыв 0,4 с в наше вступление с 2,2 с (момент титра «Treino»).
import sys, subprocess, pathlib, wave
import numpy as np
veo, D = sys.argv[1], pathlib.Path(sys.argv[2]); langs=sys.argv[3:]
A0,A1,X,CUT = 1.2, 5.9, 0.4, 2.2
H=A1-A0; OFF=H-X
sr=44100
def rd(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',str(p),'-f','s16le','-ac','1','-ar',str(sr),'-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw,'<i2').astype(np.float64)/32767
def tone(f,d,dec=6):
    t=np.linspace(0,d,int(sr*d),False); return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-dec*t)*np.minimum(1,t*200)
def noise(d,seed):
    t=np.linspace(0,d,int(sr*d),False); n=np.random.default_rng(seed).uniform(-1,1,len(t)); n=np.convolve(n,np.ones(30)/30,'same'); return n*np.sin(np.pi*t/d)**2
hook=np.zeros(int(H*sr))
def add(t,s,g):
    i=int(t*sr); j=min(len(hook),i+len(s)); hook[i:j]+=s[:j-i]*g
add(0,noise(1.6,1),.16); add(.15,tone(523,.5,5),.18); add(.3,tone(784,.7,4),.18)          # проснулся
rng=np.random.default_rng(5)
for k in range(10): add(.6+k*.12,tone(float(rng.choice([1046,1318,1568,1760])),.3,9),.05)
add(1.7,noise(.7,2),.2)                                                                  # нарастание к вспышке
for f in (262,392,523,784): add(2.3,tone(f,1.8,2.2),.09)                                  # вспышка ядра
for k in range(18): add(2.7+k*.07,tone(float(rng.choice([1318,1568,2093,2349,2637])),.25,12),.05)   # взрыв искр
hook=np.tanh(hook*1.3)*.8
for lang in langs:
    src=D/f'treino_ze_{lang}_9x16.mp4'; main=rd(src)[int(CUT*sr):]
    n=int(X*sr); fade=np.linspace(0,1,n)
    au=np.concatenate([hook[:-n], hook[-n:]*(1-fade)+main[:n]*fade, main[n:]])
    wav=D/f'hook_audio_{lang}.wav'
    with wave.open(str(wav),'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(au,-1,1)*32767).astype('<i2').tobytes())
    out9=D/f'treino_ze_veo_{lang}_9x16.mp4'; out1=D/f'treino_ze_veo_{lang}_1x1.mp4'
    fc=(f"[0:v]trim={A0}:{A1},setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,fps=25,format=yuv420p,setsar=1[a];"
        f"[1:v]trim=start={CUT},setpts=PTS-STARTPTS,fps=25,format=yuv420p,setsar=1[b];"
        f"[a][b]xfade=transition=fade:duration={X}:offset={OFF:.2f}[v]")
    subprocess.run(['ffmpeg','-v','error','-y','-i',veo,'-i',str(src),'-i',str(wav),'-filter_complex',fc,'-map','[v]','-map','2:a',
      '-c:v','libx264','-preset','veryfast','-crf','20','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',str(out9)],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(out9),'-vf','crop=1080:1080:0:420,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','20','-c:a','copy','-movflags','+faststart',str(out1)],check=True)
    print(lang, out9.stat().st_size//1024,'KB')
