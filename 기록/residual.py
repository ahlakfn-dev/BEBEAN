# 모자이크한 결과 영상을 더 정확한 모델로 다시 훑어, 아직 안 가려진 얼굴을 찾아 한 장으로 모은다 (5프레임마다)
import cv2,json,sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import face; from face import *
import onnxruntime as ort
so=ort.SessionOptions(); so.intra_op_num_threads=4; so.log_severity_level=3
face.det=ort.InferenceSession('작업/모델/buffalo_l/det_10g.onnx',so,providers=['CPUExecutionProvider']); face.DIN=face.det.get_inputs()[0].name
REF=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ref.npy'))
src,outp=sys.argv[1],sys.argv[2]; cap=cv2.VideoCapture(src); fi=0; hits=[]
while True:
    ok,im=cap.read()
    if not ok: break
    if fi%5==0:
        for sc,b,k in detect(im,1280,0.5):
            e=embed(im,k); sim=float((REF@e).max()) if e is not None else 0.0
            hits.append([fi,float(sc),[float(v) for v in b],sim])
    fi+=1
json.dump(hits,open(outp+'.json','w'))
# 주인공과 덜 닮은 것만 추려, 1초 단위로 하나씩 그림으로
cand=[h for h in hits if h[3]<0.40]; seen=set(); cells=[]
cap=cv2.VideoCapture(src)
for f,sc,b,sim in cand:
    key=(f//30,int(b[0]//200),int(b[1]//200))
    if key in seen: continue
    seen.add(key); cap.set(1,f); ok,im=cap.read(); x1,y1,x2,y2=b
    cx,cy=(x1+x2)/2,(y1+y2)/2; r=max(120,(x2-x1)*1.6)
    a,b_,c,d=int(max(0,cx-r)),int(max(0,cy-r)),int(min(1920,cx+r)),int(min(1080,cy+r))
    cv2.rectangle(im,(int(x1),int(y1)),(int(x2),int(y2)),(0,0,255),2)
    cr=cv2.resize(im[b_:d,a:c],(200,200)); cv2.putText(cr,'%.1f %.2f %.2f'%(f/29.97,sc,sim),(2,16),0,0.5,(0,255,255),1); cells.append(cr)
print('hits',len(hits),'cand',len(cand),'cells',len(cells))
for p in range(0,len(cells),54):
    cs=cells[p:p+54]
    while len(cs)%9: cs.append(np.zeros((200,200,3),np.uint8))
    cv2.imwrite('%s_%d.jpg'%(outp,p//54),np.vstack([np.hstack(cs[i:i+9]) for i in range(0,len(cs),9)]))
