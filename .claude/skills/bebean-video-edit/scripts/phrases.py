# 소리 크기로 말 덩어리를 찾고, 받아쓴 단어를 덩어리에 배정
import json,sys,wave,numpy as np
W="작업/01_받아쓰기/음성_16k.wav"; J="작업/01_받아쓰기/음성_16k.json"
w=wave.open(W); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
hop=int(sr*0.01); n=len(x)//hop
rms=np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1)+1e-12); db=20*np.log10(rms)
k=5; dbs=np.convolve(db,np.ones(k)/k,mode='same')
floor=np.percentile(dbs,10); top=np.percentile(dbs,95)
thr=float(sys.argv[1]) if len(sys.argv)>1 else floor+12
print(f"# floor {floor:.1f} top {top:.1f} thr {thr:.1f}",file=sys.stderr)
act=dbs>thr
# runs
runs=[];i=0
while i<n:
    if act[i]:
        j=i
        while j<n and act[j]: j+=1
        runs.append([i*0.01,j*0.01]); i=j
    else: i+=1
# drop blips <0.06s, merge gaps <0.4
runs=[r for r in runs if r[1]-r[0]>=0.06]
m=[]
for r in runs:
    if m and r[0]-m[-1][1]<0.4: m[-1][1]=r[1]
    else: m.append(r[:])
words=[]
for s in json.load(open(J))["segments"]:
    for wd in s.get("words",[]): words.append((wd["start"],wd["end"],wd["word"].strip()))
ph=[{"id":i,"s":round(a,2),"e":round(b,2),"w":[]} for i,(a,b) in enumerate(m)]
for (a,b,t) in words:
    mid=(a+b)/2
    best=min(ph,key=lambda p:0 if p["s"]-0.15<=mid<=p["e"]+0.15 else min(abs(mid-p["s"]),abs(mid-p["e"])))
    best["w"].append((a,b,t))
json.dump(ph,open("작업/02_컷/phrases.json","w"),ensure_ascii=False)
for p in ph:
    pk=dbs[int(p["s"]*100):int(p["e"]*100)].max()
    print(f'{p["id"]:3d} {int(p["s"]//60):02d}:{p["s"]%60:05.2f} {p["e"]-p["s"]:5.2f}s {pk:5.1f}dB | {" ".join(t for _,_,t in p["w"])}')
