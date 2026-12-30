# 완성본이 원본과 프레임이 맞는지 센다(그래픽 아래쪽만 비교). 사용: shift_check.py 완성본.mp4 원본.mp4
import subprocess,numpy as np,sys
def rd(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','scale=270:480,crop=270:140:0:330','-pix_fmt','gray','-fps_mode','passthrough','-f','rawvideo','-'],stdout=-1).stdout,np.uint8).reshape(-1,140,270).astype(int)
from concurrent.futures import ThreadPoolExecutor
a,b=ThreadPoolExecutor(2).map(rd,[sys.argv[1],sys.argv[2]]);print(len(a),len(b))
r=[]
for i in range(len(a)):
    e={k:abs(a[i]-b[i+k]).mean() for k in(-2,-1,0,1,2) if 0<=i+k<len(b)};m=min(e,key=e.get)
    r.append(m if e[0]-e[m]>.15 else 0)
q=0
for i in range(1,len(r)+1):
    if i==len(r) or r[i]!=r[q]:
        if r[q]:print('밀림',q,i-1,r[q])
        q=i
print('밀린 프레임',sum(x!=0 for x in r))
