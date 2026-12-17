# 효과음 고르기 → 놓기 → 섞기. 결과: 효과음트랙.wav, 효과음목록.txt
import json,sys,numpy as np,soundfile as sf,pyloudnorm as pyln
GAP=float(sys.argv[1]) if len(sys.argv)>1 else 2.4
SR=48000; D="/home/user/BEBEAN/효과음/v1/"
ev=json.load(open("sfx_events.json"))
def kind(v):
    s=" ".join(v)
    if "title" in s or "s5/" in s: return "screen"
    if any(x.startswith("memo/") for x in v): return "memo"
    if "paste" in s: return "photo"
    if "<module>" in s or "wf/" in s or "donut/" in s or "hline" in s: return "bar"
    return "number"
PRI=["screen","photo","bar","memo","number"]
m=[]
for t,v in ev:
    k=kind(v)
    if m and t-m[-1][0]<0.25:
        if PRI.index(k)<PRI.index(m[-1][1]): m[-1][1]=k
        continue
    m.append([t,k])
sel=[];last=-9
for t,k in m:
    if k in("screen","memo") or t-last>=GAP:
        if sel and t-sel[-1][0]<0.6: continue
        sel.append([t,k]); last=t
ALT={"number":"tick","tick":"number","photo":"tick","bar":"number","screen":"bar","memo":"tick"}
for i in range(1,len(sel)):
    if sel[i][1]==sel[i-1][1]: sel[i][1]=ALT[sel[i][1]]
N={"screen":4,"bar":4,"photo":4,"number":6,"tick":6,"memo":3}; cnt={k:0 for k in N}
meter=pyln.Meter(SR,block_size=0.05)
voice,_=sf.read("목소리_48k.wav"); L=len(voice); track=np.zeros_like(voice)
TARGET=float(sys.argv[2]) if len(sys.argv)>2 else -38.0
rows=[]
for t,k in sel:
    cnt[k]+=1; f=f"{k}_{(cnt[k]-1)%N[k]+1}.wav"; x,sr=sf.read(D+f); x=x if x.ndim==2 else np.stack([x,x],1)
    pk=int(np.argmax(np.abs(x).max(1)))/SR
    st=t-0.01 if k in("number","tick") else t+0.06-pk
    g=10**((TARGET-meter.integrated_loudness(x))/20) if len(x)>SR*0.05 else 1
    x=x*g; a=max(0,int(st*SR)); n=min(len(x),L-a); track[a:a+n]+=x[:n]
    rows.append((t,k,f,st))
sf.write("효과음트랙.wav",track,SR,subtype="PCM_24")
open("효과음목록.txt","w").write("\n".join(f"{int(t//60)}:{t%60:05.2f}\t{k}\t{f}" for t,k,f,_ in rows))
from collections import Counter
print(len(rows),"개",dict(Counter(k for _,k,_,_ in rows)))
same=sum(1 for i in range(1,len(rows)) if rows[i][2]==rows[i-1][2] or rows[i][1]==rows[i-1][1])
print("연달아 같은 종류:",same)
