# v4 시간표에서 구간을 빼고 v5 시각으로 모두 옮긴다 (컷·소리·자막·확대·진행순서). 입력은 늘 작업/v4_보관/
import json,re,numpy as np,soundfile as sf
R='/home/user/BEBEAN/작업/';B=R+'v4_보관/'
DEL=[(307.1,311.6667,'5:07 왜 그렇게 숫자를…헷갈리더라고요'),(373.8667,376.7333,'6:15 꽤 정확하게 무게가 재집니다'),(470.4667,472.3333,'7:52 기침'),(535.4333,537.4667,'8:58 앞 시도'),(578.5,579.6,'9:39 기침'),(749.5,751.8,'12:29 플랫 버 같은 경우에는'),(863.5333,864.9,'14:24 앞 시도'),(968.6333,971.2333,'16:08 기침(추가로 찾음)')]
D=[(round(a*30),round(b*30)) for a,b,_ in DEL];gone=sum(b-a for a,b in D)
def m(f):return f-sum(min(max(f-a,0),b-a) for a,b in D)
def off(f):return sum(b-a for a,b in D if f>=b)
t=lambda s:m(round(float(s)*30))/30
if __name__=='__main__':
    C=json.load(open(R+'02_컷/cuts_확정_v1.json'));o=[];p=0
    for k,a,b in C:
        n=round((b-a)*30);s=[(0,n)]
        for x,y in D:s=[q for u,v in s for q in((u,min(v,x-p)),(max(u,y-p),v)) if q[1]>q[0]]
        o+=[[k,a+u/30,a+v/30] for u,v in s];p+=n
    N=sum(round((b-a)*30) for _,a,b in o);assert N==p-gone;print('조각',len(C),'→',len(o),'프레임',p,'→',N,'가장 짧은 조각',min(round((b-a)*30) for _,a,b in o))
    json.dump(o,open(R+'02_컷/cuts_확정_v2.json','w'))
    v,sr=sf.read(B+'컷소리_48k.wav',dtype='float32');h=sr//30
    # 15:42대 그라인더 소리 속 헛기침 → 바로 뒤 그라인더 소리로 덮음
    a,b,c=int(961.0*sr),int(961.56*sr),int(961.66*sr);n=int(.04*sr);e=np.ones(b-a);e[:n]=np.linspace(0,1,n);e[-n:]=e[:n][::-1];e=e if v.ndim==1 else e[:,None];v[a:b]=v[a:b]*(1-e)+v[c:c+b-a]*e
    P=[0]+[x for d in D for x in d]+[p];S=[]
    for i in range(0,len(P),2):
        s=v[P[i]*h:P[i+1]*h].copy();n=int(.012*sr);r=np.linspace(0,1,n);r=r if v.ndim==1 else r[:,None]
        if i:s[:n]*=r
        if i+2<len(P):s[-n:]*=r[::-1]
        S.append(s)
    v=np.concatenate(S);sf.write(R+'02_컷/컷소리_v5_48k.wav',v,sr,subtype='PCM_16');print('소리',len(v)/sr,N/30)
    # 자막
    Q=[l.rstrip('\n').split('|') for l in open(B+'cues_final.txt')];drop={'왜 그렇게 숫자를 만들었는지','그쪽에 한번 물어보세요','되게 헷갈리더라고요','꽤 정확하게 무게가 재집니다','플랫 버 같은 경우에는'};fix={'그래서 커피를 잘 못 드시거나':(None,538.3),'아까는 너무 진해 가지고':(864.967,866.0),'숫자가 좀 헷갈리죠?':(311.7,None),'이런 방식을 사용하면':(376.8,None)}
    nx={'연한 걸 추구하시는 분들한테는':538.367,'느껴지지 않던 산미가':866.067};L=[];k=0
    for a,b,s in Q:
        if s in drop:k+=1;continue
        a,b=float(a),float(b)
        if s in fix and abs(a-(fix[s][0] or fix[s][1]))<6:a,b=fix[s][0] or a,fix[s][1] or b
        if s in nx and abs(a-nx[s])<3:a=nx[s]
        L.append([m(round(a*30)),m(round(b*30)),s])
    for p_,q in zip(L,L[1:]):
        if p_[1]>q[0]-2 or 2<q[0]-p_[1]<30:p_[1]=q[0]-2
    open(R+'04_자막/cues_final.txt','w').write(''.join(f'{a/30:.3f}|{b/30:.3f}|{s}\n' for a,b,s in L));print('자막',len(Q),'→',len(L),'뺀 줄',k)
    # 확대·순서 시각
    z=open(B+'zooms.py').read();h_,T,r=re.split(r"T='''\n|\n'''",z,maxsplit=2)
    T='\n'.join('%.2f %.2f |%s'%(t(l.split()[0]),t(l.split()[1]),l.split('|',1)[1]) for l in T.split('\n'))
    open(R+'05_확대/zooms.py','w').write((h_+"T='''\n"+T+"\n'''"+r).replace('NF=36259',f'NF={N}').replace('cuts_확정_v1','cuts_확정_v2'))
    q=open(B+'order.py').read();q=re.sub(r'\(([\d.]+),([\d.]+),(\'\d\. )',lambda g:f'({t(g[1]):.4f},{t(g[2]):.4f},{g[3]}',q);open(R+'06_진행순서/order.py','w').write(q);print(re.search(r'SEC=.*',q)[0])
