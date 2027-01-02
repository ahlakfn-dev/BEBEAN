import soundfile as sf,numpy as np,glob
v,sr=sf.read('/home/user/BEBEAN/작업/02_컷/목소리_v5.wav',dtype='float32',always_2d=True);F=[125*2**(i/2) for i in range(14)]
for t in(31.1,35.1,762.367):
    z=v[int((t-1)*sr):int((t+1.5)*sr)];n5=int(.05*sr);e=10*np.log10((z[:len(z)//n5*n5]**2).mean(1).reshape(-1,n5).mean(1)+1e-12);e=e[e>e.max()-25];vo=np.median(e);R=[]
    for f in sorted(glob.glob('/home/user/BEBEAN/효과음/v3_zoom/*.wav')):
        x,_=sf.read(f,dtype='float32',always_2d=True);n=int(.05*sr);l=10*np.log10(np.convolve((x**2).mean(1),np.ones(n)/n,'valid').max());x=x*10**((vo-1-l)/20);pk=abs(x).max(1).argmax()
        for sh in(0,1,2,3,4):
            a=int((t+sh/30)*sr)-pk;c=np.zeros((2*sr,x.shape[1]),'float32');o=v[int(t*sr)-sr:int(t*sr)+sr];s=a-int(t*sr)+sr;c[s:s+len(x)]+=x;b=[]
            for k in range(5):
                q=slice(int(sr-.12*sr)+k*n+int(sh/30*sr),int(sr-.12*sr)+(k+1)*n+int(sh/30*sr));w=np.hanning(n)[:,None];Z,O=[(abs(np.fft.rfft(y[q]*w,axis=0))**2).sum(1) for y in(c,o)];fr=np.fft.rfftfreq(n,1/sr)
                b.append([Z[(fr>=p/1.19)&(fr<p*1.19)].sum()>O[(fr>=p/1.19)&(fr<p*1.19)].sum() for p in F])
            R.append((int(np.array(b).sum(1).max()),-sh,f.split('/')[-1]))
    print(t,round(float(vo),1),sorted(R,reverse=True)[:5])
