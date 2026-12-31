# 추출 루틴 편(1231.mp4) 뒷부분 컷. 0~17:33은 사용자가 직접 편집한 그대로 둔다.
import json,wave,numpy as np
w=wave.open('작업/01_받아쓰기/음성_16k.wav');x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
h=160;n=len(x)//h;d=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-6);d=np.convolve(d,np.ones(3)/3,'same')
ph={p['id']:p for p in json.load(open('작업/02_컷/phrases.json'))}
NG={10:'응어리져 있는 쪽에(1차)',9:'물기가…',16:'이런 침칠봉은(다시 말함)',17:'너무 귀찮아요 쓰기가(다시 말함)',18:'그래서 이런 침칠봉…',28:'침칠봉을 사용하는(1차)',29:'방식은 이렇습니다(1차)',
30:'침칠봉을 사용할 때는(2차)',31:'원두가루에(2차)',32:'침칠봉을 이렇게(2차)',33:'장착시키고(2차)',34:'이런 식으로 돌려주면 됩니다(2차)',39:'만약에 이런 침칠봉을 쓰고 있다(1차)',42:'이',43:'원두가루 위에다가 이(고쳐 말함)',
59:'자 그 다음엔 장착을 해볼 건데요(1차)',60:'자 그 다음엔 커피,(2차)',64:'보통 맨 오른쪽으로…',71:'싱글 보일러…',77:'이때…',102:'커피의 아주 일부분…',103:'커피의…',109:'자 그리고(1차)',110:'추출 버튼을 누르면 됩니다(1차)',
123:'일상적인…',125:'이렇게',153:'자 그 다음엔 마무리입니다(1차)',168:'이쪽을 쳐야 돼요(1차)',4:'그래서…',5:'원두가…',21:'그래서…'}
NOISE={14,22,23,26,27,38,41,54,57,58,63,86,92,94,111,112,113,114,115,154,155,156,169,174,178}
PRE,POST=.12,.18
S={i:p['s'] for i,p in ph.items()};E={i:p['e'] for i,p in ph.items()}
S[177]=1712.71; E[55]=1227.90; S[87]=1354.42; S[120]=1480.80; S[93]=1375.11; E[56]=1232.36; E[177]=1718.26
K=[]                       # (시작,끝) 말 덩어리
for i in ph:
    if i in NG or i in NOISE or i==0 or i in(90,91):continue
    K.append([S[i],E[i],str(i)])
def split(i,*g):
    global K
    k=[q for q in K if q[2]==str(i)][0];K.remove(k);s=k[0]
    for a,b in g:K.append([s,a,str(i)]);s=b
    K.append([s,k[1],str(i)])
ph[177]['s']=1712.71
split(74,(1300.70,1301.56),(1303.32,1305.78));split(175,(1702.55,1704.71),(1705.60,1706.42),(1708.36,1708.99));split(177,(1712.95,1714.19))
# 말없는 동작: 살려 둘 만큼만
ACT=[(1167.0,1170.3,'침칠봉 돌리고 결과'),(1198.9,1200.8,'침칠봉으로 젓기'),(1236.45,1239.10,'탬핑'),(1370.05,1372.75,'포터필터 세게 치는 나쁜 예'),(1424.90,1426.15,'살포시 장착'),(1691.9,1694.3,'솔질')]
K+= [[a,b,'동작:'+t] for a,b,t in ACT]
K.sort()
seg=[]
for a,b,t in K:
    act=t[0]=='동'
    if seg and a-seg[-1][1]<=(.53 if t!='62' else 0) and not any(ph[j]['s']<a and ph[j]['e']>seg[-1][1] and (j in NG or j in NOISE) for j in ph):
        seg[-1][1]=max(b,seg[-1][1]);seg[-1][2].append(t);seg[-1][3]=act
    else:seg.append([a,b,[t],act,act])
lim=[p['s'] for p in ph.values()]
out=[]
for k,(a,b,ids,ae,as_) in enumerate(seg):
    if not as_:
        pe=max([ph[j]['e'] for j in ph if ph[j]['e']<=a+.01] or [0]);a=max(a-PRE,min(pe+.04,a-.03))
    if not ae:
        ns=min([s for s in lim if s>=b-.01] or [9e9]);t=b
        while t<min(b+.25,ns-.1) and d[int(t*100)]>-36:t+=.01
        b=min(max(t+.06,b+POST),max(ns-.05,b+.03))
    out.append([a,b,ids])
for o in out:
    if o[2][0]=='87':o[0]=1354.36
out[0][0]=0
q=lambda t:round(t*30)/30
out=[[q(a),q(b),i] for a,b,i in out]
for u,v in zip(out,out[1:]):assert u[1]<=v[0]+1e-6,(u,v)
json.dump([[a,b] for a,b,_ in out],open('작업/02_컷/cuts.json','w'))
json.dump(dict(seg=out,NG=[[ph[i]['s'],t] for i,t in sorted(NG.items())]),open('작업/02_컷/cuts_ids.json','w'),ensure_ascii=False)
t=0
for a,b,i in out:
    print(f'{int(t//60):02d}:{t%60:05.2f} <- {a:.2f}~{b:.2f} ({b-a:.1f}s)',','.join(i));t+=b-a
r=sum(b-max(a,1053.0333) for a,b,_ in out);print(len(out),'조각 전체 %.1f초, 뒷부분 %.1f→%.1f초'%(t,1726.17-1053.03,r))
