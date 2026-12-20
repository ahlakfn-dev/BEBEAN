# 가려질 사람 묶음마다 가운데 프레임 얼굴을 잘라 모음 그림으로(내 얼굴이 섞였는지 눈으로 확인)
import json,sys,numpy as np,cv2
fj='작업/09_v9전체/얼굴_v9.json'; FPS=30000/1001; W,H=1920,1080
D=json.load(open(fj)); N=D['frames']; sx=W/D['W']
src_code=open('작업/09_v9전체/render_v9.py').read()
blk=src_code[src_code.index('def iou'):src_code.index('boxes=[[]')]
exec(blk)
cap=cv2.VideoCapture('작업/09_v9전체/바탕_v9_1080p.mp4'); tiles=[]; info=[]
k=0
for t in tracks:
    s=np.array(t['s']); me=np.median(s)>=0.28 or (s>=0.40).mean()>=0.3
    if me or (len(t['f'])==1 and t['c'][0]<0.6): continue
    i=len(t['f'])//2; fr=t['f'][i]; b=t['b'][i]
    cap.set(cv2.CAP_PROP_POS_FRAMES,fr); ok,im=cap.read()
    cx,cy,w,h=(b[0]+b[2])/2,(b[1]+b[3])/2,(b[2]-b[0])*2.2,(b[3]-b[1])*2.2; w=h=max(w,h,80)
    x1,y1=int(max(0,cx-w/2)),int(max(0,cy-h/2)); x2,y2=int(min(W,cx+w/2)),int(min(H,cy+h/2))
    c=cv2.resize(im[y1:y2,x1:x2],(160,160)); cv2.rectangle(c,(0,0),(160,20),(0,0,0),-1)
    cv2.putText(c,f'{k} {t["f"][0]/FPS:.0f}s {np.median(s):.2f}',(2,15),cv2.FONT_HERSHEY_SIMPLEX,0.45,(0,255,255),1)
    tiles.append(c); info.append(dict(k=k,f0=t['f'][0],f1=t['f'][-1],sim=float(np.median(s)),n=len(t['f']))); k+=1
json.dump(info,open('작업/09_v9전체/검사/사람묶음.json','w'))
for s in range(0,len(tiles),60):
    T=tiles[s:s+60]+[np.zeros((160,160,3),np.uint8)]*(60-len(tiles[s:s+60]))
    cv2.imwrite(f'작업/09_v9전체/검사/사람묶음_{s//60+1:02d}.jpg',np.vstack([np.hstack(T[r*10:r*10+10]) for r in range(6)]))
print(k)
