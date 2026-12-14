# 멀리 작게 찍힌 얼굴을 더 찾는다: 정해 둔 구간만 원래 크기(1920)와 2배 확대한 4조각으로 다시 찾아 dets에 보탠다
import cv2,json,sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from face import *
src='작업/컷v7/컷_v9.mp4'; DC=src+'.dets.json'
if not os.path.exists(DC+'.bak'): os.rename(DC,DC+'.bak')
dets=json.load(open(DC+'.bak')); REF=np.load('작업/모자이크/ref.npy')
cap=cv2.VideoCapture(src); fps=cap.get(5)
def iou(a,b):
    x1,y1,x2,y2=max(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),min(a[3],b[3]); i=max(0,x2-x1)*max(0,y2-y1)
    return i/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i+1e-6)
add=0
for t0,t1 in [(58.63,65.6),(142.31,151.92),(413.81,420.32)]:
    f0,f1=int(t0*fps)+1,int(t1*fps); cap.set(1,f0)
    for fi in range(f0,f1):
        ok,im=cap.read()
        if not ok: break
        found=[(sc,b) for sc,b,k in detect(im,1920,0.3)]
        for ox,oy in [(0,0),(960,0),(0,540),(960,540),(480,270)]:
            crop=cv2.resize(im[oy:oy+540,ox:ox+960],(1920,1080))
            found+=[(sc,[b[0]/2+ox,b[1]/2+oy,b[2]/2+ox,b[3]/2+oy]) for sc,b,k in detect(crop,1920,0.3)]
        for sc,b in found:
            b=[float(v) for v in b]
            if b[2]-b[0]>160: continue                      # 큰 얼굴은 이미 찾은 것
            if any(iou(b,d[1:5])>0.3 for d in dets[fi]): continue
            dets[fi].append([max(float(sc),0.6)]+b+[0.0]); add+=1
    print(t0,t1,'누적',add,flush=True)
json.dump(dets,open(DC,'w'))
