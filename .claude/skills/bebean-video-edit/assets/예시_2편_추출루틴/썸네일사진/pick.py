import json,numpy as np,subprocess,cv2,os
from concurrent.futures import ThreadPoolExecutor
S='/tmp/claude-0/s/788038168476/scratchpad/ph/';R=json.load(open(S+'r_0.json'))+json.load(open(S+'r_533.json'))+[[r[0]+1040.008]+r[1:] for r in json.load(open(S+'r_b.json')) if r[0]>26]
C=[r for r in R if abs(r[5])<.12 and abs(r[6])<10 and .48<r[7]<.72 and r[8]>.4 and r[3]>85 and r[1]>5 and r[1]+r[3]<955 and r[2]>5]
print(len(C));sc=lambda r:min(r[9],900)/900+min(r[3],160)/160-3*abs(r[5])-.03*abs(r[6]);C.sort(key=sc,reverse=True);P=[]
for r in C:
    if all(abs(r[0]-q[0])>1.5 for q in P):P.append(r)
P=sorted(P[:72]);print(len(P));json.dump(P,open(S+'p.json','w'))
def g(j):
    i,r=j;o=f'{S}c{i:02d}.jpg';x,y,w,h=[v*4 for v in r[1:5]];cx,cy=x+w/2,y+h/2;s=int(min(max(w,h)*1.5,2100));X=int(max(0,min(3840-s,cx-s/2)));Y=int(max(0,min(2160-s,cy-s/2)))
    subprocess.run(['ffmpeg','-v','error','-y','-threads','1','-ss',f'{r[0]:.3f}','-i','/home/user/BEBEAN/원본/1231.mp4','-frames:v','1','-vf',f'crop={s}:{s}:{X}:{Y},scale=330:330',o])
with ThreadPoolExecutor(3) as x:list(x.map(g,enumerate(P)))
for k in range(0,len(P),24):
    sh=np.full((4*330,6*330,3),255,np.uint8)
    for n,i in enumerate(range(k,min(k+24,len(P)))):
        a=cv2.imread(f'{S}c{i:02d}.jpg');cv2.putText(a,str(i),(8,40),0,1.3,(0,0,255),3);sh[n//6*330:n//6*330+330,n%6*330:n%6*330+330]=a
    cv2.imwrite(f'{S}sheet{k//24}.jpg',sh)
