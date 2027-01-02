import re,difflib,json,wave,numpy as np
S='/tmp/claude-0/s/702362075120/scratchpad/';D='/home/user/BEBEAN/작업/04_자막/'
W=[]
for l in open('/home/user/BEBEAN/작업/02_컷/fin_sorted.txt'):
    for a in re.sub(r' \(\d+s\)$','',l.strip().split('|',1)[1].strip()).split():
        t,s=a.rsplit('@',1) if '@' in a else (a,None)
        if s:W.append([float(s),t])
rng=[[float(q) for q in l.split('|')[0].split('-')] for l in open('/home/user/BEBEAN/작업/02_컷/fin_sorted.txt')]
w=wave.open('/home/user/BEBEAN/작업/02_컷/컷소리_16k.wav');x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
h=160;n=len(x)//h;d=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-6);d=np.convolve(d,np.ones(3)/3,'same')
nm=lambda s:re.sub(r'[\s,.?!%·…\-]','',s.replace('0점','영점').replace('그룹패드','그룹헤드').replace('시읗','시옷'))
wc=[];wt=[]
for i,(s,t) in enumerate(W):
    m=nm(t);e=W[i+1][0] if i+1<len(W) else s+.6
    e=min(e,s+.12+.17*max(1,len(m)))
    for k,c in enumerate(m):wc.append(c);wt.append((s+(e-s)*k/len(m),s+(e-s)*(k+1)/len(m)))
L=[l.strip() for l in open(D+'문장.txt') if l.strip()]
mc=[];ow=[]
for i,l in enumerate(L):
    for c in nm(l):mc.append(c);ow.append(i)
sm=difflib.SequenceMatcher(None,mc,wc,autojunk=False);M={}
for a,b,k in sm.get_matching_blocks():
    for j in range(k):M[a+j]=b+j
C=[]
st=0
for i,l in enumerate(L):
    k=len(nm(l));hit=[(j,M[st+j]) for j in range(k) if st+j in M]
    if len(hit)<max(1,k*.35):C.append([None,None,l,len(hit),k])
    else:
        j0,m0=hit[0];j1,m1=hit[-1]
        C.append([wt[m0][0]-.13*j0,wt[m1][1]+.13*(k-1-j1),l,len(hit),k])
    if len(hit)<k*.6:print('낮은 일치',i,C[-1][0],l,len(hit),k)
    st+=k
i=0
while i<len(C):
    if C[i][0] is None:
        j=i
        while C[j][0] is None:j+=1
        a=C[i-1][1];b=C[j][0];tot=sum(c[4] for c in C[i:j]);q=a
        for c in C[i:j]:c[0]=q;q+=(b-a)*c[4]/tot;c[1]=q
        i=j
    i+=1
# 시작을 실제 소리(말 시작)에 맞춤: 받아쓰기 시각 근처의 조용→소리 경계
def on(t,lim):
    cand=[]
    for k in range(max(23,int((t-.35)*100)),min(n-9,int((t+1.3)*100))):
        if d[k]>-28 and d[k-1]<=-28 and d[k:k+8].mean()>-28:
            z=k/100
            if z<=t+.45 and d[max(0,k-12):k].max()<-22:cand.append(z)
            elif z<lim and d[k-20:k].max()<-25:cand.append(z)   # 쉬었다 시작하는 말
    return min(cand,key=lambda z:abs(z-t)) if cand else None
sn=0
for i,c in enumerate(C):
    k0=len(nm(''.join(c[2].split()[:1])));q0=sum(len(nm(l)) for l in L[:i]);m2=[M[j] for j in range(q0+k0,q0+len(nm(c[2]))) if j in M]
    lim=wt[m2[0]][0]-.05 if m2 else c[0]+.45
    o=on(c[0],lim)
    if o is not None and (i==0 or o>C[i-1][0]+.4):c[0]=o;sn+=1
print('소리 경계에 맞춘 줄',sn,'/',len(C))
un=''.join(wc[b1:b2]+['|'] and '' for b1,b2 in [])
for tag,a1,a2,b1,b2 in sm.get_opcodes():
    if tag!='equal' and max(a2-a1,b2-b1)>=3:print(f"{wt[min(b1,len(wt)-1)][0]:.1f} 자막[{''.join(mc[a1:a2])}] 받아쓰기[{''.join(wc[b1:b2])}]")
F=1/30;G=2*F
Q=lambda t:round(t*30)/30
for c in C:   # 조용한 곳에서 시작하면 실제 소리까지 늦춤
    k=j=int((c[0]+.02)*100)
    while j<n and j<k+150 and d[j]<-27:j+=1
    if .1<(j-k)/100<1.5:c[0]=j/100
for i,c in enumerate(C):c[0]=max(0,c[0]-.03)
import math
ln=lambda s:sum(.5 if ord(c)<128 else 1 for c in s)
N=lambda t:math.ceil(max(25,ln(t)/12*30)-1e-6)     # 필요한 프레임(0.83초 이상·초당 12자)
B=[round(c[0]*30) for c in C];A0=B[:]
for i in range(len(C)-1):
    lack=N(C[i][2])+2-(A0[i+1]-A0[i])
    if lack>0:
        r=min(4,lack,max(0,A0[i]-(A0[i-1]+N(C[i-1][2])+2))) if i else 0   # 최대 0.13초 먼저
        A0[i]-=r;lack-=r
        if lack>0:A0[i+1]+=lack                                         # 다음 자막을 조금 늦춤
print('0.2초 넘게 늦춘 줄',[(round((a-b)/30,2),round(a/30,1),c[2]) for a,b,c in zip(A0,B,C) if a-b>6])
out=[]
for i,c in enumerate(C):
    a=A0[i];nx=A0[i+1] if i+1<len(C) else 36259
    e=min(max(a+N(c[2]),round((c[1]+.3)*30)),nx-2)
    if nx-e<30:e=nx-2
    out.append([a/30,e/30,c[2]])
json.dump(out,open(S+'cues.json','w'),ensure_ascii=False)
open(D+'cues_final.txt','w').write('\n'.join(f'{a:.3f}|{b:.3f}|{t}' for a,b,t in out))
bad=0
for i,(a,b,t) in enumerate(out):
    if ln(t)>22 or b-a<.83 or ln(t)/(b-a)>12.01 or t[-1] in '.,' or (i and a-out[i-1][1]<.066):bad+=1;print('위반',round(a,2),round(b-a,2),ln(t),t)
print(len(out),'줄, 16자 넘는 줄',sum(ln(t)>16 for *_,t in out),'위반',bad)
