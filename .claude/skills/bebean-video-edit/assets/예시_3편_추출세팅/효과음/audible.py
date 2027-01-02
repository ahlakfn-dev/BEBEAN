# 클로즈업 소리가 말소리에 묻히는지: 소리 나는 0.25초 동안 음높이 띠별로 (효과음 - 나머지 소리) dB
import soundfile as sf,numpy as np,sys
def run(ztrack,etrack,G=1):
    z,sr=sf.read(ztrack,dtype='float32');e,_=sf.read(etrack,dtype='float32');v,_=sf.read('/home/user/BEBEAN/작업/02_컷/목소리_v5.wav',dtype='float32');v=v if v.ndim==2 else np.stack([v,v],1)
    o=v*G+(e-z);T=[float(l.split()[0]) for l in open('cues.txt') if ' zoom' in l];F=[125*2**(i/2) for i in range(14)];R=[]
    for t in T:
        a=int((t-.12)*sr);n=int(.05*sr);best=[]
        for k in range(8):
            s=slice(a+k*n,a+(k+1)*n);w=np.hanning(n)[:,None];Z,O=[(np.abs(np.fft.rfft(x[s]*w,axis=0))**2).sum(1) for x in(z,o)];f=np.fft.rfftfreq(n,1/sr)
            best.append([10*np.log10((Z[(f>=p/1.19)&(f<p*1.19)].sum()+1e-9)/(O[(f>=p/1.19)&(f<p*1.19)].sum()+1e-9)) for p in F])
        b=np.array(best);R.append((t,(b>0).sum(1).max(),b.max(),20*np.log10(np.sqrt((z[a:a+5*n]**2).mean())/np.sqrt((o[a:a+5*n]**2).mean()))))
    c=np.array([r[1] for r in R]);print(ztrack,'14개 띠 중 말소리보다 앞선 띠: 중간',np.median(c),'최소',c.min(),'| 4개 미만인 곳',(c<4).sum(),'/',len(c));return R
R=run(sys.argv[1],sys.argv[2])
print([(round(r[0],1),int(r[1])) for r in R if r[1]<4])
