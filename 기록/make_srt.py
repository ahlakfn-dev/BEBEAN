# 다시 받아쓴 글(단어 시각)에 손으로 고친 자막 글을 맞춰 .srt를 만든다. '|' = 자막 나눔, 빈 글 = 자막 없음
import json,sys
FPS=30000/1001
T='''이제 한 절반 정도 한 것 같습니다
하루가 참 기네요
오늘은 카페 10군데를 갈 겁니다
다 저희 원두를 쓰고 있는|비빈 파트너분들이고요
매주 금요일마다|월간점검이라는 걸 합니다
이 커피가 365일 다|맛이 똑같은 게 아니거든요
어쩔 때는 맛이 없고|어쩔 땐 맛있어요
온도나 습도|혹은 계절적인 요인이나|디개싱(가스 빠짐) 정도에 따라
커피 맛이 하루에도|두세 번씩 바뀔 때도 있습니다
그래서 저희가 그런 부분에서|도움을 드리기 위해서
매주 금요일마다|저희 비빈 파트너 매장을 방문해서
커피 세팅이|올바르게 되고 있는지를|점검해 드리고 있습니다
자 저는 이제 일산으로 갑니다
저처럼 커피를 오래 한 사람들은
맛없는 커피를|못 먹는 병에 걸립니다
이게 직업병 같은 건데요
심지어 어떤 경우에는|휴게소 가서|커피를 사 먹었거든요
6천 원이었나 되게 비쌌어요
근데 와 무슨 진짜|베트남 로부스타를|강배전으로|새까맣게 태운|그런 맛이 나는 거예요
그런 커피는 잘 못 먹겠더라고요
그래서 한 입 먹고 그냥 버렸어요
갑자기 그라인더가|조금 나오다가 확 나오다가|조금 나오다가 이런 게 있어요
여기 이게 토출구인데|토출구 안쪽에|정전기 방지핀이 있거든요
정전기 방지핀 위치가 이상하면
얘가 정전기 방지핀에 막혀서|못 나오다가
밀려드니까 또 확 나오다가|이렇게 될 수 있어요
제가 봤을 때 얘가|조금 문제가 있는 것 같아요
다시 내려 보겠습니다
지금도 맛은 나쁘지 않아요
엄청 이상하진 않은데|좀 더 좋아질 것 같아요
라떼아트 선수 생활을|좀 오래 했어서

네 그것 때문에
미남이신데|커피도 잘 타시네요
감사합니다
그림이 너무 예뻐요
3개에서 5개로|업그레이드됐어요


아 원래는 이거 3개였는데

오늘 5개짜리를 받으신 거예요?
점심 식사 했어요?
샌드위치 하나 줄까요?
주시면 차에서 잘 먹겠습니다

문제라기보다는|손님들이 커피가 좀|진해진 것 같다고|말씀해 주셔 가지고
혹시 지금 날씨 때문에 그런 건지|똑같이 추출을 하는데도|손님들이 그렇게 반응을|몇 분이 해 주셨거든요
일단 그렇게 해 보시고요
도징량을 0.5에서 1g 정도|더 올려 보시고
그다음에 분쇄도는|그냥 놔둬 보세요
네 대표님
19g으로 해서|분쇄도 좀 굵게 했는데|28초에 나왔고요
제가 방금 마셨을 때|묵직함이 좀 없어지고
되게 맛있는 커피가 된 것 같아요
어우 좋은데요?
지금 도징량 몇 g 잡으세요?
지금 18g씩 하고 있어요
18g씩 하겠습니다
네 대표님 끝났고요
커피 후미(뒷맛)가 약간|워터리한(묽은) 느낌이라
그 부분 제가 보정해 드렸습니다
생각보다|한두 달 정도 만에|방문했음에도 불구하고
대부분의 대표님들이 다|세팅을 잘 잡고 계십니다
그래서 제가 사실상|할 게 별로 없는|그런 상황이네요
너무 다들 잘하셔 가지고
자 그다음은 행집이라는|카페를 가 보도록 하겠습니다
되게 맛있는데?
제가 세팅을 잡아도|이렇게 잡을 것 같아요
맛있습니다
와 잘 나오고 있나요?

필터 교체하는 시간
지금 유튜버 같죠?
정말 힘들다
이 카페는 라페스타 앞에 있는|레온이라는 카페입니다
맛있네요
이 카페는 맛있는데요?
그러면 제가 테스트 한번 할 건데
유량 테스트를 할 거거든요
10초 동안 물을 흘렸을 때|얼마나 차이가 나는지 봐 볼게요
10초에 110g의 물이 떨어지거든요
얘는 105g 정도|큰 차이는 없거든요
지금은 특별히 문제가 없어요
근데 공장 사이즈가 커졌으니까
27평에서 120평으로|거의 3~4배 커졌으니까'''.split('\n')
segs=json.load(open('작업/컷v3/재받아쓰기_v3.json'))['segments']
assert len(T)==len(segs),(len(T),len(segs))
def clen(s): return sum(1 if '가'<=c<='힣' else 0.5 for c in s)
subs=[]
for line,sg in zip(T,segs):
    if not line: continue
    ch=line.split('|'); ws=sg['words']
    if sys.argv[1:]==['show']: print(f"{sg['start']:.2f} {sg['text'].strip()}  =>  {line}")
    tot=sum(clen(c) for c in ch); wl=[max(1,len(w['word'].strip())) for w in ws]; wt=sum(wl)
    cum=[0]; 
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
        subs.append([ws[a]['start'],ws[b-1]['end'],c])
# 첫 통화 문장은 실제 소리가 136.1초에 시작(받아쓰기가 0.4초 이르게 적음)
# 받아쓰기 시각(틈 없이 이어 들은 시각)을 실제 화면 시각으로 바꾼다 — sync_fix.py의 표
sys.path.insert(0,'작업/자막'); import sync_fix
MAP=json.load(open('작업/컷v5/시각표.json'))
subs=[[sync_fix.conv(a,MAP),sync_fix.conv(b,MAP),c] for a,b,c in subs]
# 받아쓰기는 쉬었다 말할 때 낱말 시작을 '조용한 구간의 처음'으로 적는다 → 자막이 말보다 먼저 뜬다.
# 자막이 뜨는 순간 소리가 조용하면, 실제로 말소리가 커지는 때까지 자막 시작을 늦춘다.
import subprocess,numpy as np
_x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','작업/컷v5/소리_맞춤.wav','-ac','1','-ar','16000','-af','highpass=f=200,lowpass=f=3800','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
_e=np.array([20*np.log10(np.sqrt((_x[i:i+160]**2).mean())+1e-7) for i in range(0,len(_x)-160,160)])
_thr=np.zeros(len(_e)); _vb=MAP['v']+[MAP['T']]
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
fr=lambda t:round(t*FPS)
S=[[fr(a),fr(b),c] for a,b,c in subs]
for i,s in enumerate(S):
    nxt=S[i+1][0] if i+1<len(S) else 10**9
    if s[1]-s[0]<20:
        s[1]=s[0]+20
        if i+1<len(S) and S[i+1][0]<s[1]+2 and s[1]+2-S[i+1][0]<=10: S[i+1][0]=s[1]+2; nxt=S[i+1][0]
    if nxt-s[1]<30: s[1]=nxt-2          # 틈이 1초보다 짧으면 다음 자막 2프레임 전까지
    if s[1]>nxt-2: s[1]=nxt-2
    if s[1]-s[0]<20 and i+1<len(S): s[1]=s[0]+20; S[i+1][0]=s[1]+2
# 12.7~13.0초는 얼굴이 화면 아래까지 내려와 자막과 겹친다 → 그 자막은 얼굴이 올라간 컷(13.05초)부터 띄운다
for i,x in enumerate(S):
    if x[2].startswith('이 커피가 365일'):
        x[0]=round(13.08*FPS); S[i-1][1]=min(S[i-1][1],round(12.35*FPS))
# 시작을 늦춰서 너무 짧아지거나 빨라진 자막은 끝을 조금(최대 0.3초) 늘리고 다음 자막을 그만큼 늦춘다
import math
for i,x in enumerate(S[:-1]):
    need=max(20,math.ceil(clen(x[2])/12*FPS)+1); d_=x[1]-x[0]
    if d_<need:
        sh=min(need-d_,9); n_=S[i+1]
        if n_[1]-(x[1]+sh+2)>=20: x[1]+=sh; n_[0]=max(n_[0],x[1]+2)
def tc(f):
    ms=round(f/FPS*1000); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
bad=0
with open('작업/자막/자막_v2.srt','w') as f:
    for i,(a,b,c) in enumerate(S,1):
        f.write(f"{i}\n{tc(a)} --> {tc(b)}\n{c}\n\n")
        d=(b-a)/FPS; L=clen(c)
        fl=[]
        if L>16: fl.append('16자초과')
        if L/d>12: fl.append('초당%.1f'%(L/d))
        if b-a<20: fl.append('짧음%d'%(b-a))
        if c[-1] in '.,': fl.append('마침표')
        if fl: bad+=1; print(tc(a),round(d,2),L,c,fl)
json.dump(S,open('작업/자막/자막_v2.json','w'),ensure_ascii=False)
print('자막',len(S),'걸린 줄',bad)
