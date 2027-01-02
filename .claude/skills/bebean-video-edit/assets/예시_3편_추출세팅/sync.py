# 4K에서 뽑은 프레임이 바탕과 같은 순간인지: 확대마다 바탕의 f-1,f,f+1 과 비교
import sys,numpy as np,cv2
sys.path.insert(0,'작업/06_진행순서');import render as r;z=r.z
from concurrent.futures import ThreadPoolExecutor
def one(q):
    f=q['fa']+min(40,(q['fb']-q['fa'])//2);c=max(i for i in range(len(r.C)) if z.CUT[i]<=f);o=f-z.CUT[c];k=r.shift(c)
    p=r.rd(['-threads','1','-ss',f"{r.C[c][1]:.5f}",'-i',r.R+'원본/'+r.SRC[r.C[c][0]],'-vf',f'fps=30,trim=start_frame={o-k}:end_frame={o-k+1},setpts=PTS-STARTPTS','-frames:v','1']);b=p.stdout.read(3840*2160*3//2);p.kill();p.wait()
    a=cv2.resize(np.frombuffer(b,np.uint8)[:3840*2160].reshape(2160,3840),(480,270),interpolation=cv2.INTER_AREA).astype(float);e=[]
    m=r.rd(['-threads','1','-ss',f'{(f-1)/30-.004:.5f}','-i',r.M,'-frames:v','3'])
    for k in range(3):
        y=np.frombuffer(m.stdout.read(1920*1080*3//2),np.uint8)[:1920*1080].reshape(1080,1920);e.append(abs(cv2.resize(y,(480,270),interpolation=cv2.INTER_AREA)-a).mean())
    m.kill();print(q['no'],[round(float(v),2) for v in e],flush=True);return q['no'],e
with ThreadPoolExecutor(4) as x:R=list(x.map(one,[q for q in z.Z if str(q['no']) in sys.argv[1:] or len(sys.argv)<2]))
bad=[(n,[round(v,2) for v in e]) for n,e in R if e[1]>min(e)+.05];print('어긋난 곳',bad,'최대 차이',max(e[1] for _,e in R))
