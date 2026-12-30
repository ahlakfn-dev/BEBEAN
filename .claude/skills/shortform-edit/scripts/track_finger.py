# 검지 끝 위치를 프레임마다 잰다 -> finger.json  (사용: track_finger.py 영상 hand.task 출력)
import sys,json,cv2,numpy as np,mediapipe as mp
from multiprocessing import Pool
from mediapipe.tasks.python import vision,BaseOptions
V,M,O=sys.argv[1:4]
def run(r):
    c=cv2.VideoCapture(V);c.set(cv2.CAP_PROP_POS_FRAMES,r[0])
    L=vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(base_options=BaseOptions(model_asset_path=M),num_hands=2,min_hand_detection_confidence=.3,min_hand_presence_confidence=.3))
    out=[]
    for i in range(*r):
        ok,f=c.read()
        if not ok:break
        h,w=f.shape[:2]
        crop=f[int(h*.4):int(h*.9)].copy()
        res=L.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(crop,cv2.COLOR_BGR2RGB)))
        hs=[]
        for lm,hd in zip(res.hand_landmarks,res.handedness):
            p=np.array([[q.x*w,q.y*crop.shape[0]+int(h*.4)] for q in lm])
            d=lambda a,b:float(np.linalg.norm(p[a]-p[b]))
            # 검지만 편 손: 검지는 길고 중지는 접힘
            hs.append(dict(x=float(p[8,0]),y=float(p[8,1]),idx=d(8,0)/d(5,0),mid=d(12,0)/d(9,0),side=hd[0].category_name,s=hd[0].score))
        out.append((i,hs))
    return out
if __name__=='__main__':
    n=int(cv2.VideoCapture(V).get(7));k=4
    e=np.linspace(0,n,k+1).astype(int)
    with Pool(k) as p:r=sum(p.map(run,[(int(a),int(b)) for a,b in zip(e,e[1:])]),[])
    json.dump(r,open(O,'w'))
    print(n,len(r))
