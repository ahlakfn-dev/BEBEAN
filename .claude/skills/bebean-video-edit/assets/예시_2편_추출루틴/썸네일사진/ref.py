import json,subprocess,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
P=json.load(open('p.json'));I=[3,19,4,12,1,34,56,61,63,59]
def g(i):
    x,y,w,h=[v*4 for v in P[i][1:5]];s=int(max(w,h)*1.25);X=int(max(0,min(3840-s,x+w/2-s/2)));Y=int(max(0,min(2160-s,y+h/2-s*.52)))
    r=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',f'{P[i][0]-16/30:.3f}','-i','/home/user/BEBEAN/원본/1231.mp4','-frames:v','9','-vf',f"select='not(mod(n,4))',crop={s}:{s}:{X}:{Y},scale=240:240",'-fps_mode','vfr','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,240,240,3)
with ThreadPoolExecutor(3) as x:A=list(x.map(g,I))
for k in(0,5):
    sh=np.zeros((5*240,9*240,3),np.uint8)
    for r in range(5):
        for c,a in enumerate(A[k+r]):
            a=a.copy();cv2.putText(a,f'{I[k+r]}:{(c-4)*4}',(4,24),0,.8,(0,0,255),2);sh[r*240:r*240+240,c*240:c*240+240]=a
    cv2.imwrite(f'ref{k//5}.jpg',sh)
