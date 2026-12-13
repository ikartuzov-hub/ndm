# Энергетик-крючок v2: отрезок Veo + свой трек → (а) отдельный крючок 9:16 и 1:1, (б) эпизод 10 с этим крючком (наплыв в вступление с 2,2 с)
import sys,subprocess
veo,a0,track,name,lang=sys.argv[1],float(sys.argv[2]),sys.argv[3],sys.argv[4],sys.argv[5]
H=4.8; X=.4; CUT=2.2; O='/home/claude/out'
vh=f"[0:v]trim={a0}:{a0+H},setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,fps=25,format=yuv420p,setsar=1"
# (а) отдельный крючок: 4,8 с, хвост музыки 0,5 с затухает
subprocess.run(['ffmpeg','-v','error','-y','-i',veo,'-i',track,'-filter_complex',vh+",fade=t=out:st=4.4:d=0.4[v];[1:a]atrim=0:4.8,afade=t=out:st=4.2:d=0.6[a]",
 '-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','19','-c:a','aac','-b:a','160k','-movflags','+faststart',f'{O}/{name}_9x16.mp4'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',f'{O}/{name}_9x16.mp4','-vf','crop=1080:1080:0:420','-c:v','libx264','-preset','veryfast','-crf','19','-c:a','copy',f'{O}/{name}_1x1.mp4'],check=True)
# (б) эпизод: крючок → наплыв в наш эпизод (без старого вступления до титра); трек плавно уступает звуку эпизода
src=f'{O}/treino_ze_{lang}_9x16.mp4'; off=H-X
fc=(vh+"[a];"
    f"[1:v]trim=start={CUT},setpts=PTS-STARTPTS,fps=25,format=yuv420p,setsar=1[b];[a][b]xfade=transition=fade:duration={X}:offset={off}[v];"
    f"[2:a]atrim=0:{H+.6},afade=t=out:st={off}:d=1.0,aformat=channel_layouts=stereo[ta];"
    f"[1:a]atrim=start={CUT},asetpts=PTS-STARTPTS,adelay={int(off*1000)}|{int(off*1000)},aformat=channel_layouts=stereo,afade=t=in:st={off}:d={X}[ea];"
    "[ta][ea]amix=inputs=2:duration=longest:normalize=0[au]")
subprocess.run(['ffmpeg','-v','error','-y','-i',veo,'-i',src,'-i',track,'-filter_complex',fc,'-map','[v]','-map','[au]',
 '-c:v','libx264','-preset','veryfast','-crf','20','-c:a','aac','-b:a','128k','-movflags','+faststart',f'{O}/{name}_ep10_{lang}_9x16.mp4'],check=True)
print('ok',name)
