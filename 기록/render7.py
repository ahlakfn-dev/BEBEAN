# pieces.json의 조각을 원본에서 잘라 1080p로 만들고 이어 붙인다 (원본은 읽기만 함)
import json, glob, subprocess, os, hashlib, numpy as np
from scipy.io import wavfile
from PIL import Image, ImageDraw, ImageFont
import sys
D=sys.argv[1]; P=json.load(open(f'{D}/pieces.json')); PD='작업/컷v6/조각'
src=lambda n: glob.glob(f'원본/*_{n}_D.MP4')[0]
_w={}
def wav(n):
    if n not in _w:
        sr,x=wavfile.read(glob.glob(f'작업/소리/*_{n}_D.wav')[0]); x=x.astype(np.float32)/32768
        _w[n]=(sr,x.mean(1) if x.ndim>1 else x)
    return _w[n]
def lvl(n,a,d):
    sr,x=wav(n); s=x[int(a*sr):int((a+d)*sr)]
    return (10*np.log10((s**2).mean()+1e-10), 20*np.log10(np.abs(s).max()+1e-6)) if len(s) else (-60,-60)
# 말하는 클립은 클립마다 목소리 크기를 같게(-21dB), 현장 소리만 있는 조각은 작게(-36dB)
sp={}
for p in P:
    if p['k'] in 'vs': sp.setdefault(p['clip'],[]).append(p)
gain={}
for n,ps in sp.items():
    sr,x=wav(n); s=np.concatenate([x[int(p['a']*sr):int((p['a']+p['d'])*sr)] for p in ps])
    m=10*np.log10((s**2).mean()+1e-10); mx=20*np.log10(np.abs(s).max()+1e-6); gain[n]=min(-21-m,-1.5-mx,18)
F=ImageFont.truetype('/usr/local/share/fonts/pretendard/Pretendard-SemiBold.otf',64)
V=['-vf','scale=1920:1080:flags=bicubic,fps=30000/1001,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','18','-video_track_timescale','30000']
A=['-c:a','aac','-b:a','192k','-ac','2','-ar','48000']
lst=[]
for i,p in enumerate(P):
    key=hashlib.md5(json.dumps({k:v for k,v in p.items() if k!='t'},sort_keys=True,ensure_ascii=False).encode()).hexdigest()[:10]
    out=f'{PD}/{key}.mp4'; lst.append(out); d=p['d']
    if os.path.exists(out): continue
    tmp=out+'.tmp.mp4'
    if p['k']=='card':
        im=Image.new('RGB',(1920,1080),'white'); dr=ImageDraw.Draw(im); ls=p['card'].split('\n'); y=540-len(ls)*48
        for l in ls: w=dr.textlength(l,font=F); dr.text(((1920-w)/2,y),l,font=F,fill='black'); y+=96
        im.save(f'{D}/card.png')
        cmd=['ffmpeg','-v','error','-y','-loop','1','-t',f'{d:.4f}','-i',f'{D}/card.png','-f','lavfi','-t',f'{d:.4f}','-i','anullsrc=r=48000:cl=stereo','-map','0:v','-map','1:a']+V+A+['-t',f'{d:.4f}',tmp]
    else:
        n=p['clip']; a=p['a']; spd=p.get('sp',1.0); vc=p.get('vclip',n); va=p.get('va',a)
        if p['k'] in 'vs': g=gain[n]
        else:
            m,mx=lvl(n,a,d*spd); g=min(-36-m,-12-mx,12)
            if p.get('mute'): g=-80
        fo=max(0,d-0.03)
        if spd!=1.0:
            cmd=['ffmpeg','-v','error','-y','-ss',f'{va:.3f}','-t',f'{d*spd:.3f}','-i',src(vc),'-f','lavfi','-t',f'{d:.4f}','-i','anullsrc=r=48000:cl=stereo','-map','0:v:0','-map','1:a']+V[:1]+[f'setpts=PTS/{spd},tpad=stop_mode=clone:stop_duration=8,'+V[1]]+V[2:]+A+['-t',f'{d:.4f}',tmp]
        else:
            af=f"volume={g:.1f}dB,afade=t=in:d=0.02,afade=t=out:st={fo:.3f}:d=0.03,aresample=48000,apad=whole_dur={d:.4f}"
            cmd=['ffmpeg','-v','error','-y','-ss',f'{va:.3f}','-t',f'{d+0.1:.3f}','-i',src(vc),'-ss',f'{a:.3f}','-t',f'{d:.3f}','-i',src(n),'-map','0:v:0','-map','1:a:0']+V+['-af',af]+A+['-t',f'{d:.4f}',tmp]
    subprocess.run(cmd,check=True); os.rename(tmp,out); print(i,len(P),p['k'],p.get('clip',''),flush=True)
open(f'{D}/list.txt','w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in lst))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{D}/list.txt','-c:v','copy','-c:a','aac','-b:a','192k',f'{D}/컷.mp4'],check=True)
print('DONE')
