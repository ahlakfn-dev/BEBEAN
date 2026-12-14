# 트랙 번호를 주면 그 자리의 화면을 잘라 한 장으로 모아 본다 (사람 눈으로 얼굴인지 확인하는 용도)
import cv2, numpy as np, sys, json
src='작업/컷v7/컷_v9.mp4'; dets=json.load(open(src+'.dets.json')); N=len(dets)
def iou(a,b):
    x1,y1,x2,y2=max(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),min(a[3],b[3]); i=max(0,x2-x1)*max(0,y2-y1)
    return i/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i+1e-6)
tracks=[]; live=[]
for fi in range(N):
    live=[t for t in live if fi-t['f'][-1]<=20]
    for d in dets[fi]:
        b=d[1:5]; best=None;bi=0.2
        for t in live:
            v=iou(t['b'][-1],b)
            if v>bi and t['f'][-1]<fi: best,bi=t,v
        if best is None: best={'f':[],'b':[]}; tracks.append(best); live.append(best)
        best['f'].append(fi); best['b'].append(b)
ids=[int(x) for x in sys.argv[2:]]
cap=cv2.VideoCapture(src); cells=[]
for i in ids:
    t=tracks[i]; k=len(t['f'])//2; fi=t['f'][k]; x1,y1,x2,y2=t['b'][k]
    cap.set(1,fi); ok,im=cap.read()
    cx,cy=(x1+x2)/2,(y1+y2)/2; r=max(140,(x2-x1)*1.6)
    a,b_,c,d=int(max(0,cx-r)),int(max(0,cy-r)),int(min(1920,cx+r)),int(min(1080,cy+r))
    cv2.rectangle(im,(int(x1),int(y1)),(int(x2),int(y2)),(0,0,255),2)
    cr=cv2.resize(im[b_:d,a:c],(300,300)); cv2.putText(cr,'%d %.1fs'%(i,fi/29.97),(4,22),0,0.7,(0,255,255),2); cells.append(cr)
while len(cells)%6: cells.append(np.zeros((300,300,3),np.uint8))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(cells[i:i+6]) for i in range(0,len(cells),6)]))
