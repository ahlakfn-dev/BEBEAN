FPS=30;F=1/FPS
def L(s): return sum(0.5 if c.isascii() else 1 for c in s)
cues=[[float(a),float(b),t] for a,b,t in (l.split("|") for l in open("cues.txt").read().strip().split("\n"))]
MIN=0.834
for i,c in enumerate(cues):
    if c[1]-c[0]<MIN: c[1]=c[0]+MIN
    if i+1<len(cues):
        n=cues[i+1]
        if n[0]<c[1]+2*F: n[0]=c[1]+2*F; n[1]=max(n[1],n[0]+MIN)
for i in range(len(cues)-1):
    a,b=cues[i],cues[i+1]
    if b[0]-a[1]<1.0: a[1]=b[0]-2*F
bad=[(round(a,2),t,L(t),round(L(t)/(b-a),1),round(b-a,2)) for a,b,t in cues if L(t)>22 or L(t)/(b-a)>12 or b-a<0.83 or t[-1] in ".,"]
over16=sum(1 for a,b,t in cues if L(t)>16)
open("cues_final.txt","w").write("\n".join(f"{a:.3f}|{b:.3f}|{t}" for a,b,t in cues))
print(len(cues),"cues; >16자(22자 이내):",over16,"; 위반:",bad)
