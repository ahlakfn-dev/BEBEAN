# v12 화면: 바뀌지 않은 조각은 이전 화면(얼굴·머신 모자이크가 들어간 화면_v11)에서, 새로 생긴 조각은 새 컷에서 가져오고, 머신 속 모자이크를 더 넓힌다
import cv2,json,subprocess,numpy as np
FPS=30000/1001; F=lambda t:int(round(t*FPS)); D='작업/컷v7'
P=json.load(open(f'{D}/pieces.json')); TL=json.load(open(f'{D}/timeline.json')); ST=TL['starts']; T=TL['T']
P0=json.load(open(f'{D}/pieces_v11.json')); ST0=json.load(open(f'{D}/timeline_v11.json'))['starts']
key=lambda x:(x['k'],x.get('clip'),round(x.get('a',0),2),x.get('vclip'),x.get('va'),x.get('card'))
old={key(x):i for i,x in enumerate(P0)}
N=F(T); src=[None]*N; newp=[]
for i,x in enumerate(P):
    a=F(ST[i]); b=F(ST[i+1]) if i+1<len(ST) else N; j=old.get(key(x))
    if j is None: newp.append((i,x['clip'],round(ST[i],2))); continue
    a0=F(ST0[j]); n0=F(ST0[j+1])-a0
    for n in range(a,min(b,N)): 
        if n-a<n0: src[n]=a0+(n-a)
print('새 컷에서 가져오는 조각',newp,'프레임',sum(s is None for s in src),'/',N)
# 머신 속 모자이크 추가(초, x1,y1,x2,y2 화면 비율)
KEYS=[[(370.20,.14,.62,1,1),(370.5,.14,.40,1,1),(370.7,.14,.60,1,1),(371.0,.14,.50,1,1),(372.89,.14,.50,1,1)],
      [(370.75,.14,0,1,.02),(371.0,.14,0,1,.17),(371.5,.14,0,1,.18),(372.89,.14,0,1,.19)]]
def boxes(t):
    r=[]
    for ks in KEYS:
        if ks[0][0]<=t<=ks[-1][0]:
            ts=[k[0] for k in ks]; r.append([float(np.interp(t,ts,[k[j] for k in ks])) for j in range(1,5)])
    return r
o=cv2.VideoCapture('작업/완성v11/화면_v11.mp4'); c=cv2.VideoCapture(f'{D}/컷.mp4'); oi=-1; oim=None
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30000/1001','-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','작업/완성v12/화면_v12.mp4'],stdin=subprocess.PIPE)
for n in range(N):
    ok,im=c.read()
    if src[n] is not None:
        while oi<src[n]: _,oim=o.read(); oi+=1
        im=oim.copy()
    for b in boxes(n/FPS):
        x1,y1,x2,y2=int(b[0]*1920),int(b[1]*1080),int(b[2]*1920),int(b[3]*1080)
        if y2-y1<8: continue
        roi=im[y1:y2,x1:x2]; s=cv2.resize(roi,(max(1,(x2-x1)//44),max(1,(y2-y1)//44)),interpolation=cv2.INTER_AREA); im[y1:y2,x1:x2]=cv2.resize(s,(x2-x1,y2-y1),interpolation=cv2.INTER_NEAREST)
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait(); print('frames',N)
