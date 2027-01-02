# 효과음을 놓고 목소리와 섞는다. 목소리와 자막 시각은 그대로. 결과: 효과음트랙.wav 섞은소리.wav 효과음목록.txt
import numpy as np,soundfile as sf,glob,sys
GAIN=0
PICK={31.1:('zoomB_2.wav',2),35.1:('zoomB_5.wav',0),762.367:('zoomB_5.wav',3)}   # 그라인더 소리에 묻혀서 더 잘 들리는 소리로 고른 곳(몇 프레임 늦춤)
from collections import Counter
D='/home/user/BEBEAN/효과음/v2/';SR=48000;v,sr=sf.read('/home/user/BEBEAN/작업/02_컷/목소리_v5.wav',dtype='float32');assert sr==SR
v=v if v.ndim==2 else np.stack([v,v],1);L=len(v);tr=np.zeros_like(v);ZT=np.zeros_like(v)
MAXL=dict(beans=1.3,water=1.5,coffee=1.5,steam=1.6,boil=1.6,crack=.7,set=.5,ice=1.2)   # 길게 끌면 말을 가린다
LV=dict(zoomA=-22,zoomB=-22,title=-23,card=-27,tag=-27,pop=-25,press=-25,beans=-33,water=-33,coffee=-34,steam=-32,boil=-34,scrape=-29,stir=-29,crack=-28,hit=-24,ice=-30,dial=-26,click=-25,lock=-26,set=-27,swish=-27)
def lev(x,w=.05):  # 가장 큰 0.05초의 크기(dB)
    n=int(w*SR);e=np.convolve((x**2).mean(1),np.ones(n)/n,'valid') if len(x)>n else np.array([(x**2).mean()]);return 10*np.log10(e.max()+1e-12)
C=[l.split(' ',2) for l in open('cues.txt').read().strip().split('\n')];cnt=Counter();rows=[]
for t,k,w in C:
    t=float(t);fs=sorted(glob.glob(D+f'{k}_*.wav')+glob.glob('/home/user/BEBEAN/효과음/v3_zoom/'+k+'_*.wav')) or [D+k+'.wav'];f=fs[cnt[k]%len(fs)];cnt[k]+=1
    if t in PICK:f='/home/user/BEBEAN/효과음/v3_zoom/'+PICK[t][0]
    x,r=sf.read(f,dtype='float32');assert r==SR;x=x if x.ndim==2 else np.stack([x,x],1)
    if k in MAXL and len(x)>MAXL[k]*SR:x=x[:int(MAXL[k]*SR)].copy();n=int(.35*SR if MAXL[k]>1 else .15*SR);x[-n:]*=np.linspace(1,0,n)[:,None]**2
    if k in('beans','water','coffee','steam','boil'):n=int(.06*SR);x=x.copy();x[:n]*=np.linspace(0,1,n)[:,None]
    z=v[max(0,int((t-1)*SR)):int((t+1.5)*SR)];n5=int(.05*SR);e=10*np.log10((z[:len(z)//n5*n5]**2).mean(1).reshape(-1,n5).mean(1)+1e-12);e=e[e>e.max()-25];vo=float(np.median(e))
    x=x*10**(((vo-1 if k[:4]=='zoom' else min(LV.get(k,-28),vo-10))-lev(x))/20);pk=int(np.argmax(np.abs(x).max(1)))/SR   # 그 자리 목소리보다 늘 10dB 이상 작게
    st=t+PICK.get(t,(0,0))[1]/30-pk if k[:4]=='zoom' else t+.1-pk if k in('title','card','swish') else t
    a=max(0,int(st*SR));n=min(len(x),L-a);tr[a:a+n]+=x[:n]
    if k[:4]=='zoom':ZT[a:a+n]+=x[:n]
    rows.append((t,k,f.split('/')[-1],w,vo-lev(x)))
G=10**(-GAIN/20);mx=(v+tr)*G
from scipy.ndimage import minimum_filter1d,uniform_filter1d   # 꼭대기만 -1dBFS로 누른다(넘는 순간 앞뒤 몇 ms만)
C1=10**(-1.05/20);g=np.minimum(1,C1/np.maximum(np.abs(mx).max(1),1e-9));g=uniform_filter1d(minimum_filter1d(g,481),241);print('눌린 시간 초',round(float((g<.999).sum()/SR),2),'가장 많이 눌린 dB',round(float(20*np.log10(g.min())),2));mx=mx*g[:,None]
sf.write('클로즈업트랙.wav',ZT*G,SR,subtype='PCM_24');sf.write('효과음트랙.wav',tr*G,SR,subtype='PCM_24');sf.write('섞은소리.wav',mx,SR,subtype='PCM_24')
open('효과음목록.txt','w').write('\n'.join(f'{int(t//60)}:{t%60:05.2f}\t{k}\t{f}\t{w}\t목소리가 {d:.1f}dB 큼' for t,k,f,w,d in rows))
g=np.array([r[4] for r in rows]);print(len(rows),'개, 10분에',round(len(rows)/(L/SR)*600),dict(cnt));print('같은 종류 연달아',sum(a[1]==b[1] for a,b in zip(rows,rows[1:])),'가장 짧은 간격',round(min(b[0]-a[0] for a,b in zip(rows,rows[1:])),2))
print('목소리와 차이 dB: 가장 작은',g.min().round(1),'중간',np.median(g).round(1));print([(r[0],r[1],round(r[4],1)) for r in rows if r[4]<9]);print('최고',round(20*np.log10(np.abs(mx).max()),2),'dBFS')

print([(a[0],b[0],a[1]) for a,b in zip(rows,rows[1:]) if a[1]==b[1]])
