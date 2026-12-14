# edl6.py → pieces.json(조각 목록) + narr.json(나레이션 구간과 자막)
import numpy as np, glob, json, re, sys
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
sys.path.insert(0,'작업/컷v6'); from edl6 import SEQ
LEN={n.split('_')[2]:d for n,d in json.load(open('기록/클립목록.json'))}
MUTE={'0044','0071','0046','0101','0102','0099','0049','0043','0057','0015','0023','0070','0012','0063'}  # 남의 말소리가 섞인 클립은 나레이션 구간에서 소리를 끈다
RATE=5.2  # 1초에 읽는 글자 수(차 안 말 속도 기준)
def syl(t):
    n=len(re.findall('[가-힣]',t))+1.5*len(re.findall(r'\d',t))+2*len(re.findall(r'\dg',t))+len(re.findall('bar',t))+2*t.count('.5')
    return n
def dur(t): return syl(t)/RATE+0.35*len(re.findall(r'[.?]( |$)',t))+0.15*t.count(',')+0.25
def wav(num):
    f=glob.glob(f'작업/소리/*_{num}_D.wav')[0]; sr,x=wavfile.read(f); x=x.astype(np.float32)/32768
    if x.ndim>1: x=x.mean(1)
    return sr,x
H=0.01
def vadp(num,a,b):
    sr,x=wav(num); x=sosfilt(butter(4,[200,3800],'bandpass',fs=sr,output='sos'),x); n=int(H*sr)
    seg=x[int(a*sr):int(b*sr)]; m=len(seg)//n
    e=10*np.log10((seg[:m*n].reshape(m,n)**2).mean(1)+1e-10); e=np.convolve(e,np.ones(5)/5,'same')
    thr=max(np.percentile(e,95)-24,np.percentile(e,10)+6); v=e>thr; runs=[];i=0
    while i<m:
        if v[i]:
            j=i
            while j<m and v[j]: j+=1
            runs.append([i*H,j*H]); i=j
        else: i+=1
    runs=[r for r in runs if r[1]-r[0]>=0.06]
    if not runs: return [(a,b)]
    mer=[runs[0]]
    for r in runs[1:]:
        if r[0]-mer[-1][1]<0.5: mer[-1][1]=r[1]
        else: mer.append(r)
    out=[]
    for k,r in enumerate(mer):
        s=max(0,r[0]-0.10); t=min(b-a,r[1]+0.18)
        if k>0: s=max(s,(mer[k-1][1]+r[0])/2)
        if k<len(mer)-1: t=min(t,(r[1]+mer[k+1][0])/2)
        out.append((round(a+s,3),round(a+t,3)))
    return out
def chunks(t):
    # 한 자막 22자 안쪽으로 띄어쓰기에서 나눈다
    out=[];cur=''
    for w in t.split(' '):
        if cur and len(cur)+1+len(w)>20: out.append(cur);cur=w
        else: cur=(cur+' '+w).strip()
    if cur: out.append(cur)
    if len(out)>1 and len(out[-1])<5:
        last=out.pop(); out[-1]+=' '+last
    return out
P=[];NARR=[];T=0.0;FR=1001/30000
fr=lambda d: round(d/FR)*FR
def add(p):
    global T
    p['d']=fr(p['d']); p['t']=round(T,4); P.append(p); T+=p['d']
for ent in SEQ:
    if ent[0]=='N':
        blk={'s':T,'lines':[]}
        for text,shots in ent[1]:
            d=dur(text); t0=T; each=d/len(shots)
            for sh in shots:
                c,a=sh[0],sh[1]; sp=sh[2] if len(sh)>2 else 1.0
                a=max(0,min(a,LEN[c]-each*sp-0.05))
                add({'k':'n','clip':c,'a':round(a,3),'d':each,'sp':sp,'mute':c in MUTE})
            blk['lines'].append({'s':t0,'e':T,'text':text})
        blk['e']=T; NARR.append(blk)
    elif ent[0]=='CARD':
        d=dur(ent[1]); t0=T; add({'k':'card','d':d,'card':ent[2]})
        NARR.append({'s':t0,'e':T,'lines':[{'s':t0,'e':T,'text':ent[1]}]})
    else:
        num,a,b,k=ent[:4]; ov=ent[4:]
        for s,e in (vadp(num,a,b) if k=='v' else [(a,b)]):
            p={'k':k,'clip':num,'a':s,'d':e-s}
            if ov: p['vclip']=ov[0]; p['va']=round(ov[1]+s-a,3)
            add(p)
# 나레이션 자막: 문장을 나눠 글자 수 비율로 시각을 준다
SUBS=[]
for blk in NARR:
    for ln in blk['lines']:
        parts=[];
        for sent in re.split(r'(?<=[.?]) ',ln['text']): parts+=chunks(sent)
        w=[syl(p)+1 for p in parts]; tot=sum(w); t=ln['s']
        for p,x in zip(parts,w):
            d=(ln['e']-ln['s'])*x/tot; SUBS.append({'s':round(t,3),'e':round(t+d-2*FR,3),'t':'('+p.rstrip('.,')+')'}); t+=d
json.dump(P,open('작업/컷v6/pieces.json','w'),ensure_ascii=False,indent=0)
json.dump({'T':T,'narr':NARR,'subs':SUBS},open('작업/컷v6/narr.json','w'),ensure_ascii=False,indent=0)
nt=sum(b['e']-b['s'] for b in NARR)
print(len(P),'조각',f'전체 {T:.1f}s ({int(T//60)}:{T%60:04.1f})',f'나레이션 {nt:.1f}s ({nt/T*100:.0f}%)',len(SUBS),'자막')
mm=lambda t:f'{int(t//60)}:{t%60:04.1f}'
out=['나레이션 대본 (러프 컷 v6 기준) — 괄호 안 시각은 영상 속 분:초, 길이는 그 문장에 잡아 둔 화면 길이',f'읽는 속도는 1초에 {RATE}글자로 가정했어요. 녹음해 주시면 실제 길이에 맞춰 화면을 다시 맞춥니다.','']
for i,b in enumerate(NARR,1):
    out.append(f'[{i}] {mm(b["s"])} ~ {mm(b["e"])}  ({b["e"]-b["s"]:.1f}초)')
    for ln in b['lines']: out.append(f'   {mm(ln["s"])}  ({ln["e"]-ln["s"]:.1f}초)  {ln["text"]}')
    out.append('')
open('작업/컷v6/나레이션_대본_v1.txt','w').write('\n'.join(out)); print('\n'.join(out[:14]))
