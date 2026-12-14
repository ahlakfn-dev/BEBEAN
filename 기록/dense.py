# 자동으로 놓친 얼굴을 위한 정밀 찾기: 정해 준 구간·영역만 매 프레임 크게 키워 더 정확한 모델(det_10g)로 찾고,
# 여러 프레임 이어서 잡힌 것만(=진짜 얼굴) 프레임별 가림 상자로 저장한다
import cv2,json,sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import face; from face import *
import onnxruntime as ort
so=ort.SessionOptions(); so.intra_op_num_threads=4; so.log_severity_level=3
face.det=ort.InferenceSession('작업/모델/buffalo_l/det_10g.onnx',so,providers=['CPUExecutionProvider']); face.DIN=face.det.get_inputs()[0].name
src='작업/컷v7/컷_v9.mp4'; FPS=30000/1001
# (시작초, 끝초, x1,y1,x2,y2 영역, 점수 기준, 최소 프레임 수, 타일 수)
WIN=json.load(open(sys.argv[1])); out=[]; rep=[]
def iou(a,b):
    x1,y1,x2,y2=max(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),min(a[3],b[3]); i=max(0,x2-x1)*max(0,y2-y1)
    return i/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i+1e-6)
cap=cv2.VideoCapture(src)
for t0,t1,X1,Y1,X2,Y2,thr,minn,nt in WIN:
    f0,f1=int(round(t0*FPS)),int(round(t1*FPS))-1; cap.set(1,f0); tracks=[]; live=[]
    for fi in range(f0,f1+1):
        ok,im=cap.read(); ds=[]
        tw,th=(X2-X1)/nt,(Y2-Y1)/nt
        for ty in range(nt):
            for tx in range(nt):
                # 타일끼리 조금 겹치게 잘라 경계에 걸린 얼굴도 잡는다
                a=int(max(X1,X1+tx*tw-40)); b=int(max(Y1,Y1+ty*th-40)); c=int(min(X2,X1+(tx+1)*tw+40)); d=int(min(Y2,Y1+(ty+1)*th+40))
                crop=im[b:d,a:c]; s=1280/max(crop.shape[:2]); big=cv2.resize(crop,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
                for sc,bb,k in detect(big,1280,thr): ds.append((sc,[bb[0]/s+a,bb[1]/s+b,bb[2]/s+a,bb[3]/s+b]))
        ds.sort(key=lambda x:-x[0]); kept=[]
        for sc,bb in ds:
            if all(iou(bb,k[1])<0.3 for k in kept): kept.append((sc,bb))
        live=[t for t in live if fi-t['f'][-1]<=15]
        for sc,bb in kept:
            best=None;bi=0.05
            for t in live:
                # 화면이 움직여도 같은 얼굴로 잇도록 상자를 넉넉히 키워서 비교
                g=t['b'][-1]; w=g[2]-g[0]; h=g[3]-g[1]; v=iou([g[0]-w,g[1]-h,g[2]+w,g[3]+h],bb)
                if v>bi and t['f'][-1]<fi: best,bi=t,v
            if best is None: best={'f':[],'b':[],'c':[]}; tracks.append(best); live.append(best)
            best['f'].append(fi); best['b'].append(bb); best['c'].append(sc)
    for t in tracks:
        ok=len(t['f'])>=minn and np.median(t['c'])>=thr+0.05
        rep.append([t['f'][0]/FPS,t['f'][-1]/FPS,len(t['f']),float(np.median(t['c'])),float(np.median([b[2]-b[0] for b in t['b']])),bool(ok),[float(v) for v in t['b'][len(t['b'])//2]],t['f'][len(t['f'])//2]])
        if not ok: continue
        f=t['f']; b=np.array(t['b'])
        for fi in range(max(f0,f[0]-8),min(f1,f[-1]+8)+1):
            x1,y1,x2,y2=[np.interp(fi,f,b[:,j]) for j in range(4)]; w,h=x2-x1,y2-y1
            out.append([(fi+0.5)/FPS,(fi+0.5)/FPS,int(max(0,x1-0.3*w)),int(max(0,y1-0.35*h)),int(min(1920,x2+0.3*w)),int(min(1080,y2+0.25*h))])
    print('win',t0,t1,'tracks',len(tracks),flush=True)
json.dump(out,open(sys.argv[2],'w')); json.dump(rep,open(sys.argv[2]+'.rep.json','w'))
