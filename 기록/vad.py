# 말하는 장면 안의 0.5초 넘는 빈틈을 소리 크기로 찾아 잘게 나눈다
import numpy as np, glob, json, sys
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
sys.path.insert(0,'작업/컷v4'); from edl import EDL
def wav(num):
    f=glob.glob(f'작업/소리/*_{num}_D.wav')[0]; sr,x=wavfile.read(f); x=x.astype(np.float32)/32768
    return sr, sosfilt(butter(4,[200,3800],'bandpass',fs=sr,output='sos'),x)
H=0.01
def pieces(num,a,b):
    sr,x=wav(num); n=int(H*sr)
    seg=x[int(a*sr):int(b*sr)]; m=len(seg)//n
    e=10*np.log10((seg[:m*n].reshape(m,n)**2).mean(1)+1e-10)
    e=np.convolve(e,np.ones(5)/5,'same')
    thr=max(np.percentile(e,95)-24, np.percentile(e,10)+6)
    v=e>thr
    runs=[];i=0
    while i<m:
        if v[i]:
            j=i
            while j<m and v[j]: j+=1
            runs.append([i*H,j*H]); i=j
        else: i+=1
    runs=[r for r in runs if r[1]-r[0]>=0.06]
    if not runs: return [(a,b)],thr
    mer=[runs[0]]
    for r in runs[1:]:
        if r[0]-mer[-1][1]<0.5: mer[-1][1]=r[1]
        else: mer.append(r)
    out=[]
    for k,r in enumerate(mer):
        s=max(0,r[0]-0.10); t=min(b-a,r[1]+0.18)
        if k>0: s=max(s,(mer[k-1][1]+r[0])/2)
        if k<len(mer)-1: t=min(t,(r[1]+mer[k+1][0])/2)
        out.append((round(a+s,3),round(a+t,3)))
    return out,thr
res=[];tot=0
for ent in EDL:
    num,a,b,k=ent[:4]; ov=list(ent[4:])
    if k!='v': ps=[(a,b)]
    else:
        ps,thr=pieces(num,a,b)
    for p in ps: res.append([num,p[0],p[1],k]+([ov[0],round(ov[1]+p[0]-a,3)] if ov else [])); tot+=p[1]-p[0]
    print(num,k,a,b,'->',' '.join(f'{p[0]:.2f}-{p[1]:.2f}' for p in ps))
json.dump(res,open('작업/컷v4/pieces.json','w'))
print(len(res),'pieces',round(tot,1),'s')
