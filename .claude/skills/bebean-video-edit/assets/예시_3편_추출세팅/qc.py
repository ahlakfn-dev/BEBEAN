# qc.py 영상 : 프레임 한 번 훑어 검사(4토막 동시). 확대 순간 맞음·번쩍임·2초 모음
import sys,subprocess,numpy as np,cv2,json
from concurrent.futures import ThreadPoolExecutor
sys.path[:0]=['작업/05_확대','작업/06_진행순서'];import zooms as z,order,render
V=sys.argv[1];W=z.build();N=z.NF;w,h=320,180
cuts=set(z.CUT)|{q['fa'] for q in z.Z}|{q['fb'] for q in z.Z}
def rd(f,a,n):
    p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-threads','1','-ss',f'{max(0,a/30-.004):.5f}','-i',f,'-frames:v',str(n),'-vf',f'scale={w}:{h}:flags=area','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
    return p
def part(k):
    a,b=round(N*k/4),round(N*(k+1)/4);P=rd(V,a,b-a);q=[];out=[]
    for f in range(a,b):
        y=np.frombuffer(P.stdout.read(w*h),np.uint8).reshape(h,w).astype(np.float32);q.append(y)
        if len(q)>3:q.pop(0)
        if len(q)==3:
            g=q[1];m=np.s_[20:150,95:];d1=abs(g[m]-q[0][m]).mean();d2=abs(g[m]-q[2][m]).mean();d0=abs(q[0][m]-q[2][m]).mean()
            if min(d1,d2)>18 and d0<min(d1,d2)*.6:out.append((f-1,round(float(d1)),round(float(d0))))
    return out
def zs(q):
    f=q['fa']+min(40,(q['fb']-q['fa'])//2);p=rd(V,f,1);y=np.frombuffer(p.stdout.read(w*h),np.uint8).reshape(h,w).astype(np.float32)
    p=subprocess.run(['ffmpeg','-nostdin','-v','error','-threads','1','-ss',f'{(f-1)/30-.004:.5f}','-i','작업/05_확대/바탕_1080p.mp4','-frames:v','3','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout;l,t,s=W[f];e=[]
    for k in range(3):
        b=np.frombuffer(p,np.uint8)[k*1920*1080:(k+1)*1920*1080].reshape(1080,1920);c=cv2.resize(render.warp(b,W[f],1920,1080),(w,h),interpolation=cv2.INTER_AREA).astype(np.float32);e.append(round(float(abs(c-y)[20:150].mean()),2))
    return q['no'],e
with ThreadPoolExecutor(4) as x:
    F=[] if 'zoom' in sys.argv else sum(x.map(part,range(4)),[]);Z=list(x.map(zs,z.Z))
print('한 프레임만 번쩍',[(round(f/30,2),f in cuts or f+1 in cuts,a,b) for f,a,b in F])
print('확대 순간 어긋남',[(n,e) for n,e in Z if e[1]>min(e)+.05],'최대 차이',max(e[1] for _,e in Z))
