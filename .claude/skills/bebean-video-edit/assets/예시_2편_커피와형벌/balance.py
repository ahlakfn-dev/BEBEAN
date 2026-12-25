# 초당 12자를 넘는 자막의 시간을 이웃 자막의 여유에서 나눠 받는다
F=1/30; END=378.55
def L(s): return sum(0.5 if c.isascii() else 1 for c in s)
c=[[float(a),float(b),t] for a,b,t in (l.split("|") for l in open("cues_final.txt").read().strip().split("\n"))]
c[-1][1]=min(c[-1][1],END)
def need(x): return max(L(x[2])/12+0.01,0.834)
for it in range(5):
  for i,x in enumerate(c):
    lack=need(x)-(x[1]-x[0])
    if lack<=0: continue
    if i+1<len(c):
        n=c[i+1]; gap=n[0]-x[1]
        if gap>2*F+1e-6: g=min(lack,gap-2*F); x[1]+=g; lack-=g
        if lack>0:
            g=max(0,min(lack,(n[1]-n[0])-need(n),0.35)); n[0]+=g; x[1]+=g; lack-=g
    if lack>0 and i>0:
        p=c[i-1]; g=max(0,min(lack,(p[1]-p[0])-need(p),0.35)); p[1]-=g; x[0]-=g
bad=[(round(a,2),t,round(L(t)/(b-a),1),round(b-a,2)) for a,b,t in c if L(t)>22 or L(t)/(b-a)>12.05 or b-a<0.83 or t[-1] in ".,"]
ov=[i for i in range(len(c)-1) if c[i+1][0]-c[i][1]<2*F-1e-3]
print(len(c),"줄 · 위반",bad,"· 겹침",ov,"· 16자 넘는 줄",[t for a,b,t in c if L(t)>16])
open("cues_final.txt","w").write("\n".join(f"{a:.3f}|{b:.3f}|{t}" for a,b,t in c))
