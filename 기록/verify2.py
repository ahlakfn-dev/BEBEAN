# 모자이크할 트랙이 진짜 얼굴인지 다시 확인한다: 상자 주변을 잘라 크게 키운 뒤 얼굴 찾기를 한 번 더 돌려 점수를 매긴다
import cv2,json,sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import face; from face import *
import onnxruntime as ort
so=ort.SessionOptions(); so.intra_op_num_threads=4; so.log_severity_level=3
face.det=ort.InferenceSession('작업/모델/buffalo_l/det_10g.onnx',so,providers=['CPUExecutionProvider']); face.DIN=face.det.get_inputs()[0].name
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
        if best is None: best={'f':[],'b':[],'s':[],'c':[]}; tracks.append(best); live.append(best)
        best['f'].append(fi); best['b'].append(b); best['s'].append(d[5]); best['c'].append(d[0])
need={}
for ti,t in enumerate(tracks):
    n=len(t['f']); ks=sorted(set([0,n//4,n//2,3*n//4,n-1]))
    for k in ks: need.setdefault(t['f'][k],[]).append((ti,k))
cap=cv2.VideoCapture(src); thumbs={}
for t in tracks: t['v']=[]
for fi in sorted(need):
    cap.set(1,fi); ok,im=cap.read()
    if not ok: continue
    H,W=im.shape[:2]
    for ti,k in need[fi]:
        x1,y1,x2,y2=tracks[ti]['b'][k]; w,h=x2-x1,y2-y1; cx,cy=(x1+x2)/2,(y1+y2)/2; r=max(w,h)*2.0
        X1,Y1,X2,Y2=[int(v) for v in (max(0,cx-r),max(0,cy-r),min(W,cx+r),min(H,cy+r))]
        if X2-X1<6 or Y2-Y1<6: tracks[ti]['v'].append(0); continue
        crop=im[Y1:Y2,X1:X2]; s=600/max(crop.shape[:2]); crop=cv2.resize(crop,(max(1,int(crop.shape[1]*s)),max(1,int(crop.shape[0]*s))),interpolation=cv2.INTER_CUBIC)
        best=0
        for sc,b,kp in detect(crop,640,0.2):
            bx,by=(b[0]+b[2])/2,(b[1]+b[3])/2
            if abs(bx-crop.shape[1]/2)<crop.shape[1]*0.2 and abs(by-crop.shape[0]/2)<crop.shape[0]*0.2 and (b[2]-b[0])>crop.shape[1]*0.1: best=max(best,sc)
        tracks[ti]['v'].append(float(best))
        if k==len(tracks[ti]['f'])//2: c2=crop[crop.shape[0]//4:crop.shape[0]*3//4,crop.shape[1]//4:crop.shape[1]*3//4]; thumbs[ti]=cv2.resize(c2,(96,96))
out=[]
for ti,t in enumerate(tracks):
    s_=np.array(t['s']); out.append({'f0':t['f'][0],'f1':t['f'][-1],'n':len(t['f']),'cmax':max(t['c']),'cmed':float(np.median(t['c'])),'sim':float(np.percentile(s_,90)),'v':float(np.median(t['v'])) if t['v'] else 0,'w':float(np.median([b[2]-b[0] for b in t['b']]))})
json.dump(out,open('작업/모자이크v9/verify2.json','w'))
order=sorted(thumbs,key=lambda i:out[i]['v'])
cols=24; rows=(len(order)+cols-1)//cols; sheet=np.zeros((rows*112,cols*96,3),np.uint8)
for j,i in enumerate(order):
    y,x=j//cols*112,j%cols*96; sheet[y:y+96,x:x+96]=thumbs[i]
    cv2.putText(sheet,'%.2f %d'%(out[i]['v'],out[i]['n']),(x+2,y+108),cv2.FONT_HERSHEY_SIMPLEX,0.36,(0,255,255),1)
cv2.imwrite('작업/모자이크v9/verify2.jpg',sheet,[cv2.IMWRITE_JPEG_QUALITY,85]); print(len(tracks),sheet.shape)
