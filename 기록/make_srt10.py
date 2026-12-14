# v9 컷 자막: v8 다시 받아쓰기(낱말 시각)를 v9 시각으로 옮기고, 손으로 고친 글을 맞춰 .srt를 만든다. '|' = 자막 나눔
import json,sys,math,subprocess,numpy as np
FPS=30000/1001
T='''여러분들이 항상 가는 카페|그 이면에는|어떤 모습이 있을까요?
저는 지금부터|저희 원두를 사용하는|총 6개의 카페를 방문할 겁니다
커피가 어떻게 추출되는지|카페들은 어떤 관리를 받는지 등을
로스팅 회사를 운영하는|저의 시선으로 보여드리겠습니다
자 시작합니다
-
-
-
-
이 커피가 365일 다|맛이 똑같은 게 아니거든요
어쩔 때는 맛이 없고|어쩔 때는 맛있어요
온도나 습도|혹은 계절적인 요인이나|디개싱(가스 빠짐) 정도에 따라
커피 맛이 하루에도|두세 번씩 바뀔 때도 있습니다
그래서 똑같은 세팅값으로|커피를 내려도
시간이 지나면|커피 맛이 바뀌게 되거든요
커피를 잘하는 대표님들이면|사실 괜찮은데
대표님들이 알아서|이렇게 세팅하시니까
모든 대표님들이 다|커피를 잘하진 않잖아요
그래서 저희가 그런 부분에서|도움을 드리기 위해서|매주 금요일마다|저희 비빈 파트너 매장을 방문해서|커피 세팅이|올바르게 되고 있는지를|점검해 드리고 있습니다
첫 번째로 방문할 카페는|덕양구 향동에 있는|카페웨인입니다
보시다시피 넓고 감각적인|인테리어가 특징입니다
점검을 하는 순서는 이렇습니다
먼저 바에 들어가지 않고|커피를 한 잔 먹습니다
커피가 올바르게|추출되고 있는지는|한 잔만 먹어봐도 알거든요
커피 맛이 너무 좋으면|그냥 인사만 하고|나올 때도 있습니다
세팅을 조금|잡아드릴 필요가 있다면|제가 직접 바에 들어가서|세팅을 잡습니다
한 잔 먹고 굳이 세팅을|잡을 필요가 없다고 느꼈습니다
겁나 맛있었거든요
커피에서 느껴지는 맛이 어떤지|추출 세팅이 어떻게 잡혀있는지를|기록하고
바로 다음 카페로 출발하겠습니다
이번에 가는 카페는|일산에 있는 앙트레입니다
단골손님들이 많아|커피 맛에 많이 신경 써야 하는|카페 중 하나입니다
갑자기 그라인더가|조금 나오다가
이게 확 나오다가
조금 나오다가
이런 게 있어요
여기 이게 토출구인데
토출구 안쪽에
정전기 방지핀이 있거든요
그 정전기 방지핀의|위치가 좀 이상하면
얘가 정전기 방지핀에 막혀서|못 나오다가
갑자기 밀려드니까|또 확 나오다가
이렇게 될 수 있어요
제가 봤을 때 얘가|조금 문제가 있는 것 같아요
다시 한번 내려보겠습니다
얘 지금도 맛은 나쁘지 않아요
엄청 이상하진 않은데
좀 더 좋아질 것 같아요
라떼아트 선수 생활을|좀 오래 했어서|네 그것 때문에
미남이신데|커피도 잘 타시네요
그림이 너무 예뻐요
아 원래는 이거 3개였는데
오늘 5개짜리를 받으신 거예요?
점심 식사 했어요?|샌드위치 하나 줄까요?
주시면 차에서|맛있게 잘 먹겠습니다
종종 비빈 파트너 대표님들에게|전화로 원두 상담이|올 때가 있습니다
원두 맛이 이상하거나|뜻하는 맛이 나오지 않을 때|도움을 요청하는 전화인데요
대부분의 대표님들이|추출을 잘 하시기 때문에|몇 가지 조언만으로|커피 맛이 확 좋아지는|경우가 있습니다
이번 대표님은|어떤 문제로 전화했을까요?
문제라기보다는|손님들이 커피가 좀|진해진 것 같다고|말씀해 주셔 가지고
혹시 지금 날씨 때문에 그런 건지|똑같이 추출을 하는데도|손님들이 그렇게 반응을|몇 분이 해 주셨거든요
일단 그렇게 해 보시고요
도징량을 0.5에서 1g 정도|더 올려 보시고
분쇄도는 그냥 놔둬 보세요
네 대표님
19g으로 해서|분쇄도 좀 굵게 했는데
28초에 나왔고요
제가 방금 마셨을 때|묵직함이 좀 없어지고
되게 맛있는 커피가 된 것 같아요
어우 좋은데요?
세 번째로 방문한 카페는|일산 밤리단길에 위치한|브런치 카페 터시입니다
전 이 가방에|추출에 필요한 장비들을|넣고 다닙니다
월간점검 할 때에는|꼭 대표님이 현재|어떻게 세팅을 했는지 물어봅니다
그래야 대표님들이|왜 그렇게 세팅했는지|의도를 알 수 있기 때문입니다
지금 도징량 몇 g 잡으세요?
지금 18g씩 하고 있어요
18g씩 하겠습니다
18g 도징한다는 건|분쇄도를 얇게 하고|도징량을 적게 담는|추출 스타일입니다
산미를 줄이고|고소함과 묵직함을|높이고 싶을 때|사용하는 방법입니다
추출해보니|살짝 연한 느낌이 있었습니다
18g 도징을 유지하며|분쇄도만 곱게|조정해드렸습니다
이렇게 하면 지금보다|더 묵직한 커피가 될 겁니다
네 대표님 끝났고요
커피 후미(뒷맛)가 약간|워터리한(묽은) 느낌이라|그 부분 제가 보정해 드렸습니다
생각보다|한두 달 정도 만에|방문했음에도 불구하고|대부분의 대표님들이 다|세팅을 잘 잡고 계십니다
그래서 제가 사실상|할 게 별로 없는|그런 상황이네요
너무 다들 잘하셔 가지고
자 그다음은 행집이라는|카페를 가 보도록 하겠습니다
잠깐 지금 제가 돌아다니는 곳은|일산의 밤리단길이라는|상권입니다
배후에 거대한 아파트 단지들을|끼고 있는 상권입니다
밤리단길을 중심으로|식당과 카페들이 모여있는데|개성 있고 실력 있는 카페들을|많이 볼 수 있습니다
인스타그램에서|수만 명의 팔로워를|보유하고 있는 능력자 대표님이|운영하는 카페입니다
밝고 따스한 분위기에|이렇게 굿즈까지|잘 준비되어 있습니다
행집 대표님은 추출에|굉장히 많이 신경 쓰십니다
매번 추출할 때마다|저울을 사용하고|몇 g의 에스프레소가 떨어지는지도
하나하나 다 저울을 사용하여|레시피를 칼같이|맞추시는 분입니다
그래서 제가 방문할 때마다|세팅값이 크게|어긋난 적이 없는 카페입니다
19g에서 19.5g의|원두를 사용해서|20초 중반대로 추출하는데
이 추출 스타일은|산미와 단맛 향을 살린|추출 방법입니다
감각적인 카페처럼|커피 맛도 세련되고 감각적입니다
정수 필터를 갈아드렸습니다
와 잘 나오고 있나요?
필터 교체하는 시간
지금 유튜버 같죠?
이 카페는 라페스타 앞에 있는|레온이라는 카페입니다
대표님이 그룹헤드 양쪽에서|나오는 추출 시간이 다르다는|질문을 주셔서|간단한 테스트를 해보겠습니다
맛있네요|이 카페는 맛있는데요?
그러면 제가|테스트 한번 할 건데|유량 테스트를 할 거거든요
10초 동안 물을 흘렸을 때|얼마나 차이가 나는지 봐 볼게요
10초에 110g의 물이 떨어지거든요
얘는 105g 정도|큰 차이는 없거든요
지금은 특별히 문제가 없어요
마지막 방문한 카페는|세팅하는 데|상당히 애를 먹었습니다
커피 후미에서|다크한 느낌이 너무 강해
압력 게이지를 보니|아니나 다를까
10bar가 살짝|넘어가는 수치였습니다
커피머신의 압력 게이지를|바꿀 수도 있지만
이 커피머신의 특징상|압력 게이지를 조정하면
누수가 발생할 위험이 있어
다른 방법을 찾아야 했습니다
높은 압력의 추출에서 오는|과다 추출의 뉘앙스를|줄이기 위해
보일러의 온도를 낮추고|추출량을 40g에서|35g으로 줄였습니다
도징량을 0.5g 정도 올리고|분쇄도를 굵게 하여
클린컵과 단맛을|최대한 좋게 끌어올렸습니다
어찌어찌 결국|맛있게 세팅이 됐습니다
오늘 하루 잘 마무리가 됐습니다
다음에 뵙겠습니다'''.split('\n')
D='작업/컷v7'
segs=json.load(open(f'{D}/재받아쓰기_v8.json'))['segments']
if sys.argv[1:]==['show']:
    for i,sg in enumerate(segs): print(i,round(sg['start'],1),sg['text'].strip(),' => ',T[i] if i<len(T) else '???')
assert len(T)==len(segs),(len(T),len(segs))
p8=json.load(open(f'{D}/pieces_v8.json')); st8=json.load(open(f'{D}/timeline_v8.json'))['starts']
st9=json.load(open(f'{D}/timeline_v9.json'))['starts']
p9=json.load(open(f'{D}/pieces.json')); TL=json.load(open(f'{D}/timeline.json')); st10=TL['starts']
SH2=st9[21]-st10[8]   # v9에서 뺀 구간(조각 8~20)
CUT0=st8[8]; SH=st8[12]-st9[8]            # v8에서 뺀 구간(조각 8~11)
def clen(s): return sum(1 if '가'<=c<='힣' else 0.5 for c in s)
subs=[]
for line,sg in zip(T,segs):
    if line=='-': continue
    ch=line.split('|'); ws=sg['words']
    tot=sum(clen(c) for c in ch); wl=[max(1,len(w['word'].strip())) for w in ws]; wt=sum(wl)
    cum=[0]
    for x in wl: cum.append(cum[-1]+x)
    idx=[0]; acc=0
    for c in ch[:-1]:
        acc+=clen(c); target=acc/tot*wt
        j=min(range(idx[-1]+1,len(ws)),key=lambda j:abs(cum[j]-target)) if idx[-1]+1<len(ws) else len(ws)-1
        idx.append(j)
    idx.append(len(ws))
    for k,c in enumerate(ch):
        a,b=idx[k],idx[k+1]
        if a>=b: a=max(0,b-1)
        s,e=ws[a]['start'],ws[b-1]['end']
        if s>=CUT0: s-=SH; e-=SH
        subs.append([s,e,c])
# v9 → v10: '이 커피가 365일'부터 '도움을 드리기 위해서'까지 자막을 빼고 그 뒤를 당긴다
i0=next(i for i,x in enumerate(subs) if x[2].startswith('이 커피가 365일')); i1=next(i for i,x in enumerate(subs) if x[2]=='도움을 드리기 위해서')
subs=subs[:i0]+[[a-SH2,b-SH2,c] for a,b,c in subs[i1+1:]]
subs[i0][0]=max(subs[i0][0],st10[8]+0.03)
# 받아쓰기가 놓친 행집 대사(매장 소음): 조각 위치로 직접 넣는다
def pst(clip,a):
    for i,x in enumerate(p9):
        if x.get('clip')==clip and abs(x['a']-a)<0.6 and x['k']!='n': return st10[i],x['d']
    raise SystemExit(('조각 없음',clip,a))
for clip,a,txt in [('0071',71.2,'되게 맛있는데?'),('0071',73.0,'제가 세팅을 잡아도|이렇게 잡을 것 같아요'),('0071',77.1,'맛있습니다')]:
    s,d=pst(clip,a); ch=txt.split('|'); tot=sum(clen(c) for c in ch); t=s+0.05
    for c in ch:
        dd=(d-0.1)*clen(c)/tot; subs.append([t,t+dd,c]); t+=dd
subs.sort()
# 자막이 뜨는 순간 소리가 조용하면, 말소리가 커지는 때까지 시작을 늦춘다
_x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{D}/소리_맞춤.wav','-ac','1','-ar','16000','-af','highpass=f=200,lowpass=f=3800','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
_e=np.array([20*np.log10(np.sqrt((_x[i:i+160]**2).mean())+1e-7) for i in range(0,len(_x)-160,160)])
_thr=np.zeros(len(_e)); _vb=st10+[TL['T']]
for i in range(len(_vb)-1):
    a_,b_=int(_vb[i]*100),min(len(_e),int(_vb[i+1]*100))
    if b_>a_: _thr[a_:b_]=np.percentile(_e[a_:b_],20)+8
_sp=_e>_thr
moved=[]
for sb in subs:
    k=int(sb[0]*100); lim=int(min(sb[1]-0.5,sb[0]+2.5)*100); j=k
    while j<lim and _sp[j:j+8].sum()<5: j+=1
    if j>k+3 and j<lim: moved.append(round((j-k)/100,2)); sb[0]=j/100-0.03
print('말 시작에 맞춰 늦춘 자막',len(moved),'개, 중앙값 %.2f초, 최대 %.2f초'%(np.median(moved),max(moved)))
# 말 시작 − 자막 시작 (자막이 말보다 먼저 뜨는 정도)
lead=[]
for sb in subs:
    k=int(sb[0]*100); j=k
    while j<k+300 and j<len(_sp)-8 and _sp[j:j+8].sum()<5: j+=1
    lead.append((j-k)/100)
print('말 시작−자막 시작: 중앙값 %.2f초, 0.3초 넘게 이른 자막 %d개'%(np.median(lead),sum(1 for v in lead if v>0.3)), [(round(s[0],1),s[2],v) for s,v in zip(subs,lead) if v>0.3])
fr=lambda t:round(t*FPS)
S=[[fr(a),fr(b),c] for a,b,c in subs]
for i,s in enumerate(S):
    nxt=S[i+1][0] if i+1<len(S) else 10**9
    if s[1]-s[0]<20:
        s[1]=s[0]+20
        if i+1<len(S) and S[i+1][0]<s[1]+2 and s[1]+2-S[i+1][0]<=10: S[i+1][0]=s[1]+2; nxt=S[i+1][0]
    if nxt-s[1]<30: s[1]=nxt-2
    if s[1]>nxt-2: s[1]=nxt-2
    if s[1]-s[0]<20 and i+1<len(S): s[1]=s[0]+20; S[i+1][0]=s[1]+2
for i,x in enumerate(S[:-1]):
    need=max(20,math.ceil(clen(x[2])/12*FPS)+1); d_=x[1]-x[0]
    if d_<need:
        sh=min(need-d_,9); n_=S[i+1]
        if n_[1]-(x[1]+sh+2)>=20: x[1]+=sh; n_[0]=max(n_[0],x[1]+2)
S[-1][1]=min(S[-1][1],fr(TL['T'])-1)
def tc(f):
    ms=round(f/FPS*1000); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
bad=0; over16=0
with open('작업/자막v10/자막_v10.srt','w') as f:
    for i,(a,b,c) in enumerate(S,1):
        f.write(f"{i}\n{tc(a)} --> {tc(b)}\n{c}\n\n")
        d=(b-a)/FPS; L=clen(c); fl=[]
        if L>16: over16+=1
        if L>22: fl.append('22자초과')
        if L/d>12: fl.append('초당%.1f'%(L/d))
        if b-a<20: fl.append('짧음%d'%(b-a))
        if c[-1] in '.,': fl.append('마침표')
        if i<len(S) and S[i][0]<b+2: fl.append('겹침')
        if fl: bad+=1; print(tc(a),round(d,2),L,c,fl)
json.dump(S,open('작업/자막v10/자막_v10.json','w'),ensure_ascii=False)
print('자막',len(S),'16자 넘는 줄(22자 안쪽)',over16,'걸린 줄',bad)
