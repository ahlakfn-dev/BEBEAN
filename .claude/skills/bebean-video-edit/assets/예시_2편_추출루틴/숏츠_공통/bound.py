import sys,glob,subprocess as sp
from engine import *
from concurrent.futures import ThreadPoolExecutor
k=int(sys.argv[1]);s=Ep(k);f=sorted(glob.glob(R+f'완성/숏츠{k:02d}_*.mp4'))[-1]
b=sp.run(['ffmpeg','-v','error','-i',f,'-vf','scale=135:240:flags=area','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
x=np.frombuffer(b,np.uint8).reshape(-1,240,135)[:,8:108].astype(np.int16);d=np.r_[0,[np.abs(x[i]-x[i-1]).mean() for i in range(1,len(x))]];pv=None
for n in range(len(x)):
    v=s.view(s.T[n])
    if n and v is not pv:
        w=[(i-n,round(float(d[i]),1)) for i in range(max(1,n-10),min(len(d),n+11)) if i!=n and d[i]>3 and d[i]>2.6*max(.6,np.median(np.r_[d[max(1,i-5):i],d[i+1:i+6]]))]
        w=[q for q in w if abs(q[0])>0]
        if w:print(k,round(n/30,2),round(s.T[n]/30,2),'경계',round(float(d[n]),1),'가까운 컷',w)
    pv=v
