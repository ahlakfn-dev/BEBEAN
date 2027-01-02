# 장면효과음.txt(옛 시각) + 확대 + 순서 제목 → cues.txt(v5 시각)
import sys
R='/home/user/BEBEAN/작업/';sys.path[:0]=[R,R+'05_확대',R+'06_진행순서']
import retime as r,zooms as z,order,re
src=open(R+'03_그래픽/scenes.js').read();G={n:(a,b) for n,a,b in z.G};O=[]
import subprocess,os
W=z.build()
for q in [q for q in open(R+'07_효과음/장면효과음.txt').read().strip().split('\n')]:
    n,l=q.split('|');l=[x.split(' ',2) for x in l.split(';')];a0=float(l[0][0])-.05;d=G[n][0]-round(a0*30)/30
    assert abs(d-round(d*30)/30)<1e-3,(n,d)
    for t,k,w in l:
        t=float(t)+d;assert G[n][0]<=t<G[n][1],(n,t,G[n]);O.append((t,k,w))
for a,b,t in order.SEC:O.append((a/30,'title',t))
for i,q in enumerate(z.Z):
    # 화면이 가장 빨리 들어가는 프레임
    g=[abs(W.get(f,z.FULL)[2]-W.get(f-1,z.FULL)[2]) for f in range(q['fa']-1,q['fa']+16)];f=q['fa']-1+g.index(max(g));O.append((f/30,'zoom'+'AB'[i%2],'크게 확대: '+q['name']))
O.sort()
while 1:  # 너무 촘촘하면 글자 소리부터 뺀다
    k=[i for i in range(1,len(O)-1) if O[i][1]=='tag' and min(O[i][0]-O[i-1][0],O[i+1][0]-O[i][0])<2.0]
    if not k:break
    O.pop(k[0])
for i in range(1,len(O)):
    if O[i][1]==O[i-1][1]:O[i]=(O[i][0],{'pop':'tag','beans':'scrape','tag':'pop','swish':'scrape'}.get(O[i][1],O[i][1]),O[i][2])
open(R+'07_효과음/cues.txt','w').write(''.join(f'{t:.3f} {k} {w}\n' for t,k,w in O))
print(len(O));print('같은 종류 연달아',[(round(a[0],1),a[1]) for a,b in zip(O,O[1:]) if a[1]==b[1]],'0.35초 안쪽',[(round(a[0],1),a[1],b[1]) for a,b in zip(O,O[1:]) if b[0]-a[0]<.35])
