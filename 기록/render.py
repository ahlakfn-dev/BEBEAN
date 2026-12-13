# pieces.json의 조각을 원본에서 하나씩 잘라 1080p로 만들고 이어 붙인다 (원본은 읽기만 함)
import json, glob, subprocess, os, re, sys
D='작업/컷v4'; P=json.load(open(f'{D}/pieces.json')); os.makedirs(f'{D}/조각',exist_ok=True)
def src(num): return glob.glob(f'원본/*_{num}_D.MP4')[0]
# 클립별 목소리 크기 재기 -> 같은 크기로 맞출 게인
gain={}
for num in sorted({p[0] for p in P}):
    rs=[p for p in P if p[0]==num]
    sel='+'.join(f'between(t,{r[1]},{r[2]})' for r in rs)
    r=subprocess.run(['ffmpeg','-v','info','-i',glob.glob(f'작업/소리/*_{num}_D.wav')[0],'-af',f"aselect='{sel}',volumedetect",'-f','null','-'],capture_output=True,text=True).stderr
    m=float(re.search(r'mean_volume: ([-\d.]+)',r).group(1)); mx=float(re.search(r'max_volume: ([-\d.]+)',r).group(1))
    tgt=-34 if all(r[3]=='b' for r in rs) else -21
    g=min(tgt-m, -1.5-mx, 18); gain[num]=(round(g,1),m,mx)
json.dump(gain,open(f'{D}/gain.json','w'))
lst=[]
for i,ent in enumerate(P):
    num,a,b,k=ent[:4]; vsrc,vs=(src(ent[4]),ent[5]) if len(ent)>4 else (src(num),a)
    out=f'{D}/조각/{i:03d}_{num}.mp4'; d=b-a; lst.append(out)
    if os.path.exists(out): continue
    g=gain[num][0] if k!='b' else min(gain[num][0], -34-gain[num][1])
    af=f"volume={g}dB,afade=t=in:d=0.02,afade=t=out:st={max(0,d-0.03):.3f}:d=0.03,aresample=48000"
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{vs:.3f}','-t',f'{d:.3f}','-i',vsrc,'-ss',f'{a:.3f}','-t',f'{d:.3f}','-i',src(num),'-map','0:v:0','-map','1:a:0',
      '-vf','scale=1920:1080:flags=bicubic,fps=30000/1001,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','18',
      '-af',af,'-c:a','aac','-b:a','192k','-ac','2','-video_track_timescale','30000',out+'.tmp.mp4'],check=True)
    os.rename(out+'.tmp.mp4',out); print(i,num,a,b,flush=True)
open(f'{D}/list.txt','w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in lst))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{D}/list.txt','-c:v','copy','-c:a','aac','-b:a','192k',f'{D}/컷_v4.mp4'],check=True)
print('DONE')
