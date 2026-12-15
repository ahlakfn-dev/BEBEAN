# v11 화면 만들기: 얼굴 모자이크본(v9 시간)에서 지운 구간을 빼고, 바꾼 두 구간은 새 컷에서 가져오고, 머신 아래쪽에 모자이크를 얹는다
import cv2,subprocess,numpy as np
FPS=30000/1001; F=lambda t:int(round(t*FPS))
old=cv2.VideoCapture('작업/모자이크v9/모자이크_f.mp4'); new=cv2.VideoCapture('작업/컷v7/컷.mp4')
SWAP=[(F(128.4617),F(147.1804)),(F(215.0815),F(221.6211))]   # 새 컷에서 가져올 구간(프레임)
# 머신 아래쪽 모자이크: (초, x1,y1,x2,y2 화면 비율) 사이를 이어서 움직인다. 컷마다 따로.
KEYS=[[(365.40,.30,.60,1,.97),(365.5,.30,.52,1,.95),(366.0,.20,.16,1,.66),(366.5,.10,.10,1,.64),(366.84,.10,.10,1,.66)],
      [(366.87,.10,.20,1,.84),(367.0,.10,.20,1,.86),(367.5,0,.20,1,1),(368.0,0,.23,1,1),(368.5,0,.26,1,1),(369.0,0,.28,1,1),(369.5,0,.28,1,1),(370.0,0,.36,1,1),(370.5,.26,.40,1,1),(371.0,.26,.66,1,1),(372.89,.26,.66,1,1)]]
def box(t):
    for ks in KEYS:
        if ks[0][0]<=t<=ks[-1][0]:
            ts=[k[0] for k in ks]; return [float(np.interp(t,ts,[k[j] for k in ks])) for j in range(1,5)]
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30000/1001','-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','작업/완성v11/화면_v11.mp4'],stdin=subprocess.PIPE)
n=0; i9=0; prev=None; LATE=(F(147.1804),F(215.0815))   # 이 구간은 새 소리가 1프레임 늦어서 화면도 1프레임 늦춘다
while True:
    ok,im=old.read()
    if not ok: break
    i9+=1
    if 508<=i9-1<=1453: continue
    ok2,im2=new.read()
    cur=im
    if any(a<=n<b for a,b in SWAP) and ok2: im=im2
    elif LATE[0]<=n<LATE[1] and prev is not None: im=prev.copy()
    prev=cur
    b=box(n/FPS)
    if b:
        x1,y1,x2,y2=int(b[0]*1920),int(b[1]*1080),int(b[2]*1920),int(b[3]*1080); roi=im[y1:y2,x1:x2]
        s=cv2.resize(roi,(max(1,(x2-x1)//44),max(1,(y2-y1)//44)),interpolation=cv2.INTER_AREA); im[y1:y2,x1:x2]=cv2.resize(s,(x2-x1,y2-y1),interpolation=cv2.INTER_NEAREST)
    ff.stdin.write(im.tobytes()); n+=1
ff.stdin.close(); ff.wait(); print('frames',n)
