import json,wave,numpy as np
ph=json.load(open("작업/02_컷/phrases.json"))
w=wave.open("작업/01_받아쓰기/음성_16k.wav"); sr=16000; x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
def db(t0,t1):
    s=x[int(t0*sr):int(t1*sr)]; return 20*np.log10(np.sqrt((s**2).mean()+1e-12))
def snap(t,win=0.12):
    best=min(np.arange(t-win,t+win,0.005),key=lambda u:db(u-0.015,u+0.015)); return round(float(best),3),round(float(db(best-0.015,best+0.015)),1)
DROP={147,0,4,7,15,19,22,23,24,25,28,30,31,40,43,47,62,66,67,68,71,77,78,79,88,89,99,104,109,115,118,135,137,144,156,157,163,174,182,185,189,190,200,204,205,206,211,212,213,216,219,232,233,234,235,236}
# 덩어리 안에서 자르는 곳 (id: (새 시작, 새 끝)) — 단어 경계 근처의 가장 조용한 지점으로 맞춤
SUB={}
def sub(i,start=None,end=None):
    r={}
    if start: r["s"],r["sdb"]=snap(start)
    if end: r["e"],r["edb"]=snap(end)
    SUB[i]=r; print("sub",i,r)
sub(3,end=14.46); sub(117,end=494.76); sub(134,end=569.92); sub(149,start=644.46); sub(158,start=676.05)
print("110 그냥|매달",snap(459.82),"111 돈을|고정비",snap(463.88))
sub(110,end=459.67)
PRE,POST=0.08,0.10
def ext_end(e,limit):
    t=e
    while t<min(e+0.45,limit) and db(t,t+0.04)>-43: t+=0.02
    return t
SUB[146]={"e":ext_end(636.0,636.9)+POST}; SUB[228]={"e":ext_end(962.9,963.9)+POST}
nxt={ph[k]["id"]:ph[k+1]["s"] for k in range(len(ph)-1)}
segs=[]
for p in ph:
    if p["id"] in DROP: continue
    s,e=p["s"]-PRE,p["e"]+POST; u=SUB.get(p["id"],{})
    if "s" in u: s=u["s"]
    if "e" in u: e=u["e"]
    else: e=ext_end(p["e"],nxt.get(p["id"],9e9)-0.12)+POST
    segs.append([round(max(0,s),3),round(e,3),p["id"]])
m=[]
for s in segs:
    if m and s[0]-m[-1][1]<0.02: m[-1][1]=s[1]; m[-1][2]=f'{m[-1][2]}+{s[2]}'
    else: m.append([s[0],s[1],str(s[2])])
json.dump([[a,b] for a,b,_ in m],open("작업/02_컷/cuts.json","w"))
json.dump(m,open("작업/02_컷/cuts_ids.json","w"))
tot=sum(b-a for a,b,_ in m); print(len(m),"segments",round(tot,2),"s  removed",round(992.27-tot,2))
