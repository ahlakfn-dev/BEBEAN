# 얼굴 찾기(SCRFD)와 얼굴 구분(ArcFace) — 주인공 얼굴은 남기고 다른 사람 얼굴만 가리기 위해 쓴다
import numpy as np, cv2, onnxruntime as ort
M='/home/user/BEBEAN/작업/모델/buffalo_sc/'
so=ort.SessionOptions(); so.intra_op_num_threads=4; so.log_severity_level=3
det=ort.InferenceSession(M+'det_500m.onnx',so,providers=['CPUExecutionProvider'])
rec=ort.InferenceSession(M+'w600k_mbf.onnx',so,providers=['CPUExecutionProvider'])
DIN=det.get_inputs()[0].name; RIN=rec.get_inputs()[0].name
ARC=np.array([[38.2946,51.6963],[73.5318,51.5014],[56.0252,71.7366],[41.5493,92.3655],[70.7299,92.2041]],np.float32)
def detect(img,size=640,thr=0.4):
    h,w=img.shape[:2]; s=size/max(h,w); nh,nw=int(h*s),int(w*s)
    canvas=np.zeros((size,size,3),np.uint8); canvas[:nh,:nw]=cv2.resize(img,(nw,nh))
    blob=cv2.dnn.blobFromImage(canvas,1/128,(size,size),(127.5,127.5,127.5),swapRB=True)
    outs=det.run(None,{DIN:blob}); res=[]
    for i,st in enumerate([8,16,32]):
        sc=outs[i].reshape(-1); bb=outs[i+3].reshape(-1,4)*st; kp=outs[i+6].reshape(-1,10)*st
        n=size//st; ys,xs=np.mgrid[:n,:n]; c=np.stack([xs,ys],-1).reshape(-1,2)*st; c=np.repeat(c,2,0).astype(np.float32)
        k=np.where(sc>=thr)[0]
        for j in k:
            x1,y1=c[j]-bb[j,:2]; x2,y2=c[j]+bb[j,2:]
            kps=(c[j][None]+kp[j].reshape(5,2))/s
            res.append((float(sc[j]),[x1/s,y1/s,x2/s,y2/s],kps))
    if not res: return []
    boxes=[[b[0],b[1],b[2]-b[0],b[3]-b[1]] for _,b,_ in res]
    keep=cv2.dnn.NMSBoxes(boxes,[r[0] for r in res],thr,0.4)
    return [res[i] for i in np.array(keep).reshape(-1)]
def embed(img,kps):
    Mx,_=cv2.estimateAffinePartial2D(kps.astype(np.float32),ARC,method=cv2.LMEDS)
    if Mx is None: return None
    a=cv2.warpAffine(img,Mx,(112,112))
    blob=cv2.dnn.blobFromImage(a,1/127.5,(112,112),(127.5,127.5,127.5),swapRB=True)
    e=rec.run(None,{RIN:blob})[0][0]; return e/np.linalg.norm(e)
