# 소리끼리 비교해 같은 말이 0.7~5초 안에 두 번 나오는 곳 찾기 (받아쓰기가 합쳐 적는 반복용). repeat.py 소리_16k.wav
import sys,wave,numpy as np
w=wave.open(sys.argv[1]);x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.
h,n=320,800;N=(len(x)-n)//h;W=np.hanning(n);fr=np.fft.rfftfreq(1024,1/16000)
mel=lambda f:2595*np.log10(1+f/700);c=np.linspace(mel(120),mel(6000),28);B=np.maximum(0,1-abs(mel(fr)[None]-c[1:-1,None])/(c[1]-c[0]))
E=np.concatenate([np.log(abs(np.fft.rfft(np.stack([x[i*h:i*h+n]*W for i in range(s,min(s+2000,N))]),1024))**2@B.T+1e-5) for s in range(0,N,2000)])
en=E.mean(1);k=np.arange(26);D=np.cos(np.pi*np.outer(np.arange(1,14),k+.5)/26);M=E@D.T
d=np.zeros_like(M);d[2:-2]=(M[4:]-M[:-4]);M=np.hstack([M-M.mean(0),d]);M/=M.std(0);M/=np.linalg.norm(M,axis=1,keepdims=True)
L=int(sys.argv[2]) if len(sys.argv)>2 else 35;act=(en>np.median(en)-1).astype(float);R=[]
box=np.ones(L)/L
for lag in range(35,250):
    best=np.full(len(M)-lag,-1.)
    for j in(-1,0,1):  # 말 빠르기 조금 다른 것
        q=np.einsum('ij,ij->i',M[:len(M)-lag-2],M[lag+j:lag+j+len(M)-lag-2]);best[:len(q)]=np.maximum(best[:len(q)],q)
    s=np.convolve(best,box,'valid');a=np.convolve(act[:len(best)]*act[lag:lag+len(best)],box,'valid')
    for i in np.where((s>.52)&(a>.6))[0]:R.append((s[i],i*.02,lag*.02))
R.sort(reverse=True);P=[]
for s,t,l in R:
    if all(abs(t-p[1])>1.2 for p in P):P.append((s,t,l))
P.sort(key=lambda p:-p[0])
for s,t,l in P[:45]:print(f'{s:.2f} {t:.1f}초 ↔ {t+l:.1f}초')
