# 자막 문장을 편집본 받아쓰기(단어 시각)에 글자 단위로 맞춰 시각을 잡는다
import json,re,difflib,sys
F=1/30
J=json.load(open(sys.argv[1])); T0=float(sys.argv[3]) if len(sys.argv)>3 else 0
ws=[w for s in J["segments"] for w in s.get("words",[])]
def norm(s): return re.sub(r"[\s,.?!%·…\-]","",s)
wc=[];wt=[]
for w in ws:
    n=norm(w["word"]); d=(w["end"]-w["start"])/max(1,len(n))
    for k,ch in enumerate(n): wc.append(ch); wt.append((w["start"]+k*d,w["start"]+(k+1)*d))
lines=[l.strip() for l in open(sys.argv[2]) if l.strip()]
mc=[];own=[]
for i,l in enumerate(lines):
    for ch in norm(l): mc.append(ch); own.append(i)
# 받아쓰기는 T0 이후만
first=next(k for k,(a,b) in enumerate(wt) if a>=T0-0.3)
wc2=wc[first:]; wt2=wt[first:]
sm=difflib.SequenceMatcher(None,mc,wc2,autojunk=False)
m={}
for a,b,n in sm.get_matching_blocks():
    for k in range(n): m[a+k]=b+k
cues=[]
for i,l in enumerate(lines):
    idx=[k for k,o in enumerate(own) if o==i]; hit=[m[k] for k in idx if k in m]
    if len(hit)<max(1,len(idx)//4): cues.append([None,None,l,len(hit),len(idx)]); continue
    cues.append([wt2[min(hit)][0],wt2[max(hit)][1],l,len(hit),len(idx)])
# 못 맞춘 줄은 앞뒤 사이로 나눠 채움
for i,c in enumerate(cues):
    if c[0] is None:
        p=cues[i-1][1]; n=next(x[0] for x in cues[i+1:] if x[0] is not None); c[0]=p+0.05; c[1]=n-0.1
out=[]
for i,c in enumerate(cues):
    nxt=cues[i+1][0] if i+1<len(cues) else c[1]+0.5
    a=max(c[0]-0.05,T0); b=min(c[1]+0.20,nxt-2*F)
    out.append(f"{a:.3f}|{b:.3f}|{c[2]}")
    if c[3]<c[4]*0.6: print("낮은 일치:",f"{a:.1f}",c[2],c[3],"/",c[4],file=sys.stderr)
open(sys.argv[4] if len(sys.argv)>4 else "cues_2.txt","w").write("\n".join(out)+"\n")
print(len(out),"줄",file=sys.stderr)
