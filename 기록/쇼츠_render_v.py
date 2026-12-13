# 세로 쇼츠: 원본에서 직접 9:16으로 잘라 만든다(가로 완성본을 쓰지 않음). 조각마다 내 얼굴 위치를 찾아 가운데로 잡는다.
import json,glob,subprocess,os,sys,cv2,numpy as np
sys.path.insert(0,'작업/모자이크'); from face import *
REF=np.load('작업/모자이크/ref.npy'); D='작업/쇼츠'
EDL=[('0004',14.77,20.31,'v'),('0006',65.85,71.75,'s'),
 ('0012',1.5,3.5,'b'),('0026',1.5,3.5,'b'),
 ('0047',186.9,189.2,'s'),('0043',50.0,53.0,'b'),
 ('0061',78.0,81.0,'b'),
 ('0068',11.78,12.9,'v'),('0068',13.66,19.9,'v'),
 ('0083',7.6,9.4,'s'),('0083',9.9,12.3,'s'),
 ('0093',79.6,82.0,'s'),
 ('0094',29.93,32.62,'v'),('0094',33.33,34.5,'v'),
 ('0098',13.0,15.0,'b')]
gain=json.load(open('작업/컷v4/gain.json'))
def src(n,ext='MP4'): return glob.glob(f'원본/*_{n}_D.{ext}')[0]
P=[]; lst=[]
for i,(num,a,b,k) in enumerate(EDL):
    cap=cv2.VideoCapture(src(num,'LRF')); w=cap.get(3); xs=[]
    for t in np.linspace(a,b,5)[1:-1]:
        cap.set(0,t*1000); ok,im=cap.read()
        if not ok: continue
        best=None
        for sc,bx,kp in detect(im,960,0.4):
            e=embed(im,kp); s=float((REF@e).max()) if e is not None else 0
            if s>0.3 and (best is None or s>best[0]): best=(s,(bx[0]+bx[2])/2/w)
        if best: xs.append(best[1])
    cx=float(np.median(xs)) if xs else 0.5
    cw=2160*9/16; x=int(min(max(cx*3840-cw/2,0),3840-cw))
    out=f'{D}/조각/{i:02d}_{num}.mp4'; d=b-a; lst.append(out); P.append([num,a,b,k,x])
    g=gain[num][0] if k!='b' else min(gain[num][0],-34-gain[num][1])
    af=f"volume={g}dB,afade=t=in:d=0.02,afade=t=out:st={max(0,d-0.03):.3f}:d=0.03,aresample=48000"
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{a:.3f}','-t',f'{d:.3f}','-i',src(num),'-vf',f'crop={int(cw)}:2160:{x}:0,scale=1080:1920:flags=bicubic,fps=30000/1001,format=yuv420p',
      '-c:v','libx264','-preset','veryfast','-crf','18','-af',af,'-c:a','aac','-b:a','192k','-ac','2','-video_track_timescale','30000',out],check=True)
    print(i,num,a,b,'x',x,len(xs),flush=True)
json.dump(P,open(f'{D}/pieces.json','w'))
open(f'{D}/list.txt','w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in lst))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{D}/list.txt','-c:v','copy','-c:a','aac','-b:a','192k',f'{D}/쇼츠_컷.mp4'],check=True)
print('DONE')
