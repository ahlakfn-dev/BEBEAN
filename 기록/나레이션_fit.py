# 나레이션 녹음을 대본 문장별로 자른다 (다시 읽은 곳은 뒤쪽만, 0.5초 넘는 쉼은 0.3초로)
import numpy as np, json
from scipy.io import wavfile
sr,x=wavfile.read('작업/나레이션/n.wav'); x=x.astype(np.float32)/32768
H=int(0.01*sr); m=len(x)//H; e=10*np.log10((x[:m*H].reshape(m,H)**2).mean(1)+1e-10); es=np.convolve(e,np.ones(5)/5,'same')
thr=np.percentile(es,95)-30; sp=es>thr
L=[[(5.8,9.4)],[(10.0,13.7)],[(14.3,21.1)],[(22.0,22.7)],
 [(24.8,29.1)],
 [(36.9,39.7)],[(39.7,44.9)],[(44.9,48.9)],[(48.9,52.6)],[(53.5,57.9)],[(57.9,64.0)],[(64.8,69.0)],[(69.0,70.7)],
 [(75.8,78.4)],[(78.4,82.9)],
 [(87.2,91.4)],[(91.4,93.6),(96.1,99.4)],[(100.3,106.1)],[(106.1,109.0)],
 [(113.0,117.5)],[(118.7,121.4)],[(122.8,126.4)],[(127.1,130.6)],
 [(134.6,139.5)],[(145.9,150.3)],[(152.0,154.6)],[(154.6,158.6)],[(158.6,162.4)],
 [(166.4,181.6)],
 [(186.8,191.5)],[(191.5,195.8)],[(195.8,199.7)],[(199.7,207.6)],[(210.4,215.7)],[(216.8,226.3)],[(226.3,230.8)],
 [(234.5,236.5)],
 [(240.5,246.5)],
 [(251.4,255.0)],[(255.5,262.4)],[(263.9,265.9)],[(265.9,272.7)],[(273.8,282.5)],[(282.5,290.2)],[(290.2,295.4)],[(297.1,301.0)]]
def snap(t,w=0.45):
    # 대략 시각 근처에서 가장 조용한 지점
    a=max(0,int((t-w)*100)); b=min(m,int((t+w)*100)); return (a+int(np.argmin(es[a:b])))/100
def trim(a,b):
    i=int(a*100); j=int(b*100)
    while i<j and not sp[i]: i+=1
    while j>i and not sp[j-1]: j-=1
    return max(a,i/100-0.06), min(b,j/100+0.12)
out=[];info=[]
for k,rs in enumerate(L):
    segs=[]
    for a,b in rs:
        a,b=trim(snap(a),snap(b)); 
        # 안쪽의 긴 쉼 줄이기
        i=int(a*100); j=int(b*100); cur=a; q=i
        while q<j:
            if not sp[q]:
                r=q
                while r<j and not sp[r]: r+=1
                if (r-q)/100>0.5 and r<j:
                    segs.append((cur,q/100+0.15)); cur=r/100-0.15
                q=r
            else: q+=1
        segs.append((cur,b))
    while len(segs)>1 and segs[0][1]-segs[0][0]<0.45: segs.pop(0)   # 말 앞의 짧은 잡음 버리기
    parts=[]
    for a,b in segs:
        y=x[int(a*sr):int(b*sr)].copy(); f=int(0.015*sr); y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f); parts.append(y)
    y=np.concatenate(parts); out.append(y); info.append({'d':len(y)/sr,'segs':[(round(a,2),round(b,2)) for a,b in segs]})
# 크기: 말하는 부분 평균을 -21dB로
allv=np.concatenate(out); g=10**((-21-10*np.log10((allv**2).mean()))/20); g=min(g,0.89/np.abs(allv).max())
for k,y in enumerate(out): wavfile.write(f'작업/나레이션/문장/{k:02d}.wav',sr,(y*g*32767).astype(np.int16))
json.dump(info,open('작업/나레이션/문장.json','w'))
print(len(out),'문장',round(sum(i['d'] for i in info),1),'초','gain',round(20*np.log10(g),1),'dB')
for k,i in enumerate(info): print(k,round(i['d'],2),i['segs'])
