# 숏츠 소리: 말소리 자르기 + 효과음. 확대 "훅"은 그 자리 말소리보다 1dB만, 나머지는 10dB 이상 작게. 묻힘 검사까지.
import sys,glob,numpy as np,soundfile as sf,pyloudnorm as pl,warnings;from collections import Counter
from scipy.ndimage import minimum_filter1d,uniform_filter1d
from engine import *;warnings.filterwarnings('ignore')
SR=48000;D=R+'효과음/v2/';D2=R+'효과음/v3_zoom/'
MAXL=dict(beans=1.3,water=1.5,coffee=1.5,steam=1.6,boil=1.6,crack=.7,set=.5)
LV=dict(card=-27,tag=-27,pop=-25,press=-25,beans=-33,water=-33,coffee=-34,steam=-32,boil=-34,scrape=-29,stir=-29,crack=-28,hit=-24)
ALL=[l.split(' ',2) for l in open(R+'작업/07_효과음/cues.txt').read().strip().split('\n')];ALL=[(float(a),b,c) for a,b,c in ALL if b[:4] not in('zoom','titl','card')]
def lev(x,w=.05):
    n=int(w*SR);e=np.convolve((x**2).mean(1),np.ones(n)/n,'valid') if len(x)>n else np.array([(x**2).mean()]);return 10*np.log10(e.max()+1e-12)
def cues(s):
    C=[];s.panes([0]) if s.P else None;pv=None
    for n in range(s.N):
        v=s.view(s.T[n])
        if n and v is not pv and v[-1]=='z' and not(pv is not None and pv[-1]=='z' and pv[3:]==v[3:]):C.append((n/30,'zoom','클로즈업'))
        elif n>3 and v is pv and v[-1]=='z' and abs(s.T[n]-s.T[n-1])>1 and 0:pass
        pv=v
    for n in s.first if s.P else []:C.append((n/30,'card','그림이 나타남'))
    sp=lambda t:[n for n in s.map(t) if s.view(s.T[n])[2]=='split']
    if 'SFX' in E[s.k]:
        for t,k in E[s.k]['SFX']:
            if k!='card':C+=[(n/30,k,'') for n in sp(t)]
        C+=[(n/30,'zoom','그림 확대') for n in sp(1256.68)]
    else:
        for p in s.P:
            sa=p['at'];
            for t,k,w in ALL:
                if sa-.01<=t<=sa+(p['b']-p['a'])*p['r']:
                    u=p['a']+(t-sa)/p['r']
                    if u<p['b']-.1:C+=[(n/30,k,w) for n in sp(u)]
            done=set()
            for t in [x[0] for x in p.get('L',[])+p.get('tags',[])]:
                if t>p['a']+.4 and t not in done:done.add(t);C+=[(n/30,'tag','이름표') for n in sp(t)]
    C.sort();O=[]
    for c in C:  # 너무 붙으면 훅 > 그림 > 이름표 순으로 하나만
        if O and c[0]-O[-1][0]<.3:
            r=lambda k:('zoom','hit','crack','card').index(k) if k in('zoom','hit','crack','card') else 9
            if r(c[1])<r(O[-1][1]):O[-1]=c
            continue
        O.append(c)
    for i in range(1,len(O)):
        if O[i][1]==O[i-1][1] and O[i][1]!='zoom':O[i]=(O[i][0],{'tag':'pop','pop':'tag','press':'set','card':'swish'}.get(O[i][1],O[i][1]),O[i][2])
    return [c for c in O if c[0]<s.N/30-.25]
def run(k):
    s=Ep(k);V,_=voice();o=[]
    for i,(a,b) in enumerate(s.SEG):
        x=V[a*1600:b*1600].copy();x=x if x.shape[1]==2 else np.repeat(x,2,1);f=np.linspace(0,1,480)[:,None];x[:480]*=f;x[-480:]*=f[::-1];o.append(x)
    v=np.concatenate(o);assert len(v)==s.N*1600;v*=10**((-14-pl.Meter(SR).integrated_loudness(v))/20);L=len(v);tr=np.zeros_like(v);ZT=np.zeros_like(v);cnt=Counter({x:k for x in LV});zc=E[k].get("zc",k);rows=[]
    for t,kd,w in cues(s):
        if kd=='zoom':
            q='zoom'+'AB'[zc%2];fs=sorted(glob.glob(D2+q+'_*.wav'));f=fs[zc//2%len(fs)];zc+=1
        else:fs=sorted(glob.glob(D+kd+'_*.wav')) or [D+kd+'.wav'];f=fs[cnt[kd]%len(fs)];cnt[kd]+=1
        x,r=sf.read(f,dtype='float32',always_2d=True);assert r==SR;x=np.repeat(x,2,1)[:,:2] if x.shape[1]==1 else x
        if kd in MAXL and len(x)>MAXL[kd]*SR:x=x[:int(MAXL[kd]*SR)].copy();n=int(.35*SR if MAXL[kd]>1 else .15*SR);x[-n:]*=np.linspace(1,0,n)[:,None]**2
        if kd in('beans','water','coffee','steam','boil'):n=int(.06*SR);x=x.copy();x[:n]*=np.linspace(0,1,n)[:,None]
        z=v[max(0,int((t-1)*SR)):int((t+1.5)*SR)];n5=int(.05*SR);e=10*np.log10((z[:len(z)//n5*n5]**2).mean(1).reshape(-1,n5).mean(1)+1e-12);e=e[e>e.max()-25];vo=float(np.median(e))
        zz=kd=='zoom';x=x*10**(((vo-1 if zz else min(LV.get(kd,-28),vo-10))-lev(x))/20);pk=int(np.argmax(np.abs(x).max(1)))/SR
        st=t-pk if zz else t+.1-pk if kd in('card','swish') else t;c=max(0,-int(st*SR));x=x[c:];a=max(0,int(st*SR));n=min(len(x),L-a);tr[a:a+n]+=x[:n]
        if zz:ZT[a:a+n]+=x[:n]
        rows.append((t,kd,os.path.basename(f),w,vo-lev(x)))
    mx=v+tr;mx*=10**((-14-pl.Meter(SR).integrated_loudness(mx))/20);C1=10**(-1.5/20);g=np.minimum(1,C1/np.maximum(np.abs(mx).max(1),1e-9));g=uniform_filter1d(minimum_filter1d(g,481),241);mx*=g[:,None]
    sf.write(s.D+'mix.wav',mx,SR,subtype='PCM_24');open(s.D+'효과음목록.txt','w').write('\n'.join(f'{t:6.2f}\t{kd}\t{f}\t{w}\t목소리가 {d:.1f}dB 큼' for t,kd,f,w,d in rows))
    # 묻힘: 14개 띠 중 훅이 말소리보다 앞서는 띠 수
    oth=v+tr-ZT;F=[125*2**(i/2) for i in range(14)];m=[]
    for t in [r[0] for r in rows if r[1]=='zoom']:
        a=max(0,int((t-.12)*SR));n=int(.05*SR);best=[]
        for q in range(5):
            u=slice(a+q*n,a+(q+1)*n);h=np.hanning(n)[:,None];Z,O=[(np.abs(np.fft.rfft(x[u]*h,axis=0))**2).sum(1) for x in(ZT,oth)];f=np.fft.rfftfreq(n,1/SR);best.append([10*np.log10((Z[(f>=p/1.19)&(f<p*1.19)].sum()+1e-9)/(O[(f>=p/1.19)&(f<p*1.19)].sum()+1e-9)) for p in F])
        m.append(int((np.array(best)>0).sum(1).max()))
    nz=[r[4] for r in rows if r[1]!='zoom'];zz=[r[4] for r in rows if r[1]=='zoom']
    # 말 구간에서 소리가 비는 곳
    e=10*np.log10((v[:len(v)//480*480]**2).mean(1).reshape(-1,480).mean(1)+1e-12);q=e<-45;gaps=[];i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]:j+=1
            if j-i>60:gaps.append((round(i/100,1),round((j-i)/100,2)))
            i=j
        i+=1
    print(f"{k:2d} 효과음 {len(rows)} 훅 {len(zz)} | 훅 차이 {np.round(zz,1).tolist()} 띠 {m} | 다른 소리 최소 차이 {min(nz,default=99):.1f}dB | {pl.Meter(SR).integrated_loudness(mx):.1f}LUFS 꼭대기 {20*np.log10(np.abs(mx).max()):.1f} | 0.6초 넘는 빈 곳 {gaps}",dict(Counter(r[1] for r in rows)),'연달아 같은 소리',sum(a[1]==b[1]!='zoom' for a,b in zip(rows,rows[1:])))
if __name__=='__main__':
    for k in map(int,sys.argv[1].split(',')):run(k)
