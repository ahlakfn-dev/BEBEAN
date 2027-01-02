# 자막이 앞말 끝나기 전에 넘어간 곳을 찾아 진짜 말 시작으로 옮긴다. early.py [적용]
import wave,sys,numpy as np
w=wave.open('작업/02_컷/컷소리_v5_16k.wav');x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.
h=160;N=len(x)//h;d=20*np.log10(np.sqrt((x[:N*h].reshape(N,h)**2).mean(1))+1e-6);d=np.convolve(d,np.ones(3)/3,'same')
F='작업/04_자막/cues_final.txt';C=[l.rstrip('\n').split('|') for l in open(F)];C=[[float(a),float(b),t] for a,b,t in C]
DG=dict(zip('0123456789',(1,1,1,1,1,1,1,1,1,1)))
def syl(t):
    n=0
    for c in t:n+=1 if '가'<=c<='힣' else 1.3 if c.isdigit() else 1 if c=='.' and n else 1.2 if c.isalpha() else 0
    return max(1,n-(t.endswith('.')))
fl=np.array([np.percentile(d[max(0,i*50-200):i*50+200],10) for i in range(N//50+1)]);V=np.array([d[i]>fl[i//50]+8 for i in range(N)])
vt=lambda a,b:V[int(round(a*100)):int(round(b*100))].sum()/100
end=lambda i:C[i+1][0] if i+1<len(C) and C[i+1][0]-C[i][1]<.1 else C[i][1]
med=np.median([vt(a,end(i))/syl(t) for i,(a,b,t) in enumerate(C)])
def cost(v,n):return abs(np.log(max(v,.05)/(n*med)))*1.0
out=[];amb=[]
for i in range(1,len(C)):
    a,b,t=C[i];p=C[i-1]
    if a-p[1]>.1:continue
    s=int(round(a*100));e=min(s+80,int(b*100)-40)
    if np.percentile(d[max(0,s-150):s+250],80)-fl[s//50]<14 or V[s-4:s+5].mean()<.6:continue
    j=s;best=None
    while j<e:
        if not V[j]:
            k=j
            while k<N and not V[k]:k+=1
            if k-j>=9:best=(j,k);break
            j=k
        j+=1
    if not best:continue
    j,k=best;g=vt(a,j/100);vp=vt(p[0],a);vq=vt(a,end(i));np_,nq=syl(p[2]),syl(t)
    now=cost(vp,np_)+cost(vq,nq);new=cost(vp+g,np_)+cost(vq-g,nq)
    # 앞말 끝이 a 앞에서 이미 끊겼다 다시 이어졌으면(틈이 바로 앞) 지금 자리가 맞다
    m=now-new
    fw=syl(t.split()[0])*med   # 첫 단어 길이: 틈 앞 소리가 첫 단어만큼 길면 '첫 단어 뒤 쉼'이라 그대로 둔다
    (out if fw>g+.06 or (m>.2 and g<.6) or (m>.06 and abs(g-fw)>.07 and g<.6) else amb).append((i,a,round(g,2),k/100-.03,round(m,2),p[2],t))
print('한 글자',round(med,3),'옮길 곳',len(out),'그대로',len(amb))
if __name__=='__main__':
    ln=lambda t:sum(.5 if ord(c)<128 else 1 for c in t);n=part=0;late=[]
    for i,a,g,k,m,_,t in out:
        new=min(k,C[i][1]-max(.84,ln(t)/12+.005));part+=new<k-.1
        if new<=a+.05:continue
        f=round(new*30);C[i][0]=f/30;C[i-1][1]=(f-2)/30;n+=1
    print('옮긴 곳',n,'읽을 시간 때문에 덜 옮긴 곳',part)
    if sys.argv[1:]==['적용']:open(F,'w').write(''.join(f'{a:.3f}|{b:.3f}|{t}\n' for a,b,t in C))
