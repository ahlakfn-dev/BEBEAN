import json,subprocess,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
S='/tmp/claude-0/s/788038168476/scratchpad/ph/';O='완성/썸네일후보_v1/';P=json.load(open(S+'p.json'))
L=[(3,0),(19,-8),(59,0),(63,0),(12,-4),(4,4),(61,0),(34,-12),(1,12),(56,12)]
def g(j):
    n,(i,d)=j;t=P[i][0]+d/30;o=f'{O}썸네일_{n:02d}.jpg';subprocess.run(['ffmpeg','-v','error','-y','-threads','1','-ss',f'{t:.3f}','-i','원본/1231.mp4','-frames:v','1','-q:v','1','-pix_fmt','yuvj444p',o],check=True);return cv2.imdecode(np.fromfile(o,np.uint8),1),t,i
with ThreadPoolExecutor(3) as x:A=list(x.map(g,enumerate(L,1)))
sh=np.full((5*540+60,2*960+30,3),255,np.uint8);f=np.zeros((2*500,5*400,3),np.uint8)
for n,(a,t,i) in enumerate(A):
    b=cv2.resize(a,(960,540),interpolation=cv2.INTER_AREA);cv2.rectangle(b,(0,0),(86,70),(255,255,255),-1);cv2.putText(b,str(n+1),(12,54),0,1.6,(17,17,17),4,cv2.LINE_AA);y=10+n//2*550;x=10+n%2*970;sh[y:y+540,x:x+960]=b
    X,Y,w,h=[int(v*4) for v in P[i][1:5]];s=int(max(w,h)*1.3);cx,cy=X+w//2,Y+h//2;x0=max(0,min(3840-s,cx-s//2));y0=max(0,min(2160-s,cy-s//2));f[n//5*500:n//5*500+400,n%5*400:n%5*400+400]=cv2.resize(a[y0:y0+s,x0:x0+s],(400,400),interpolation=cv2.INTER_AREA);print(n+1,round(t,2),a.shape)
cv2.imwrite(S+'final.jpg',sh,[1,92]);cv2.imwrite(S+'faces.jpg',f)
