# 영상의 모든 프레임에서 얼굴을 찾아, 주인공이 아닌 얼굴만 모자이크한다.
# 1단계: 프레임마다 얼굴 찾기 → 2단계: 같은 얼굴끼리 이어서(트랙) 주인공인지 판정 → 3단계: 모자이크해서 다시 저장
import cv2, numpy as np, sys, json, subprocess, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from face import *
src,out=sys.argv[1],sys.argv[2]; REF=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ref.npy'))
cap=cv2.VideoCapture(src); fps=cap.get(5); N=int(cap.get(7)); W=int(cap.get(3)); H=int(cap.get(4))
DC=src+'.dets.json'
if os.path.exists(DC): dets=json.load(open(DC))
else:
    dets=[]
    for fi in range(N):
        ok,im=cap.read()
        if not ok: break
        fr=[]
        for sc,b,k in detect(im,960,0.35):
            e=embed(im,k); sim=float((REF@e).max()) if e is not None else 0.0
            fr.append([float(sc)]+[float(v) for v in b]+[sim])
        dets.append(fr)
        if fi%600==0: print('det',fi,N,flush=True)
    json.dump(dets,open(DC,'w'))
N=len(dets)
# 손으로 정한 예외: (시작초, 끝초, x최소, x최대) 안의 얼굴은 주인공으로 본다 (옆얼굴·숙인 얼굴이라 자동 구분이 틀린 곳)
OV=json.load(open(sys.argv[4])) if len(sys.argv)>4 else []
for t0,t1,xa,xb,ya,yb in OV:
    for fi in range(int(t0*fps),min(N,int(t1*fps)+1)):
        for d in dets[fi]:
            if xa<=(d[1]+d[3])/2<=xb and ya<=(d[2]+d[4])/2<=yb: d[5]=0.99

def iou(a,b):
    x1,y1,x2,y2=max(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),min(a[3],b[3]); i=max(0,x2-x1)*max(0,y2-y1)
    return i/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i+1e-6)
# 장면이 바뀌는 프레임(컷)에서는 트랙을 끊는다
# 장면이 바뀌는 프레임(컷)을 넘어서는 모자이크를 늘리지 않는다
cuts=set(round(x*fps) for x in json.load(open(sys.argv[3]))['starts'])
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
boxes=[[] for _ in range(N)]; rep=[]
VF=json.load(open(os.path.join(os.path.dirname(out),'verify2.json'))); assert len(VF)==len(tracks),(len(VF),len(tracks))
for t,v in zip(tracks,VF): t['v']=v['v']
# 진짜 얼굴만 남긴다: 더 정확한 모델(det_10g)로 다시 본 점수가 높은 것, 또는 그런 얼굴 바로 곁(같은 사람)의 것
for t in tracks: t['keep']=(t['v']>=0.5) or (t['v']>=0.4 and len(t['f'])>=2)
good=[t for t in tracks if t['keep']]
for t in tracks:
    if t['keep'] or t['v']<0.2: continue
    for g in good:
        if g['f'][0]-20<=t['f'][-1] and t['f'][0]<=g['f'][-1]+20:
            k=min(range(len(g['f'])),key=lambda i:abs(g['f'][i]-t['f'][0]))
            if iou(g['b'][k],t['b'][0])>0.2: t['keep']=True; break
for t in tracks:
    s_=np.array(t['s']); t['med']=float(np.median(s_)); t['p90']=float(np.percentile(s_,90))
    t['me']=(t['p90']>=0.40) or (t['med']>=0.28)
# 한 화면에 주인공은 한 명뿐: 같은 프레임에 '주인공' 후보가 둘이면 더 닮은 쪽만 남긴다
byf={}
for t in tracks:
    if t['me']:
        for f in t['f']: byf.setdefault(f,[]).append(t)
for f,ts in byf.items():
    if len(ts)>1:
        best=max(ts,key=lambda t:t['med'])
        for t in ts:
            if t is not best: t['me']=False
# 눈으로 확인해 손으로 넣은 얼굴(번호): 화면 가장자리에 걸리거나 흐려서 자동 점수가 낮게 나온 다른 사람 얼굴
FORCE=json.load(open(os.path.join(os.path.dirname(out),'얼굴추가.json'))) if os.path.exists(os.path.join(os.path.dirname(out),'얼굴추가.json')) else []
for i in FORCE: tracks[i]['keep']=True; tracks[i]['me']=False
# 눈으로 확인해 뺀 것(번호): 손·뒤통수·옷·기계처럼 얼굴이 아닌데 자동 점수가 높게 나온 자리
DP=os.path.join(os.path.dirname(out),'얼굴아님.json'); DROP=json.load(open(DP)) if os.path.exists(DP) else []
for i in DROP: tracks[i]['keep']=False
REDO=[(142.31,151.92)]
for t in tracks:
    rep.append((t['f'][0],t['f'][-1],round(t['med'],2),round(t['p90'],2),'me' if t['me'] else 'BLUR'))
    if t['me'] or not t['keep']: continue
    # 정밀 찾기로 통째로 다시 잡은 구간은 자동 결과를 쓰지 않는다
    if any(a<=t['f'][0]/fps<b for a,b in REDO): continue
    f=t['f']; b=np.array(t['b'])
    f0=max(0,f[0]-12); f1=min(N-1,f[-1]+12)
    for fi in range(f0,f1+1):
        if any(c for c in cuts if (fi<c<=f[0]) or (f[-1]<c<=fi)): continue
        bb=[np.interp(fi,f,b[:,j]) for j in range(4)]
        boxes[fi].append(bb)
json.dump([i for i,t in enumerate(tracks) if t['keep'] and not t['me'] and not any(a<=t['f'][0]/fps<b for a,b in REDO)],open(out+'.blur_ids.json','w'))
if '--list' in sys.argv: sys.exit()
json.dump(rep,open(out+'.tracks.json','w'))
# 손으로 정한 추가 가림 상자: (시작초, 끝초, x1,y1,x2,y2) — 화면 가장자리에 반쯤 걸려 자동으로 못 찾는 얼굴
RAW=[[] for _ in range(N)]
for t0,t1,x1,y1,x2,y2 in (json.load(open(sys.argv[5])) if len(sys.argv)>5 else []):
    for fi in range(int(t0*fps),min(N,int(t1*fps)+1)): RAW[fi].append((x1,y1,x2,y2))
print('tracks',len(tracks),'가림',sum(1 for t in tracks if t['keep'] and not t['me']),'뺀 것',sum(1 for t in tracks if not t['keep'] and not t['me']),flush=True)
cap=cv2.VideoCapture(src)
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30000/1001','-i','-','-i',src,
  '-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','copy',out],stdin=subprocess.PIPE)
for fi in range(N):
    ok,im=cap.read()
    if not ok: break
    exp=[]
    for x1,y1,x2,y2 in boxes[fi]:
        w,h=x2-x1,y2-y1; exp.append((int(max(0,x1-0.25*w)),int(max(0,y1-0.3*h)),int(min(W,x2+0.25*w)),int(min(H,y2+0.2*h))))
    for x1,y1,x2,y2 in exp+RAW[fi]:
        if x2-x1<4 or y2-y1<4: continue
        roi=im[y1:y2,x1:x2]; n=max(10,(x2-x1)//8)
        small=cv2.resize(roi,(max(1,(x2-x1)//n),max(1,(y2-y1)//n)),interpolation=cv2.INTER_AREA)
        im[y1:y2,x1:x2]=cv2.resize(small,(x2-x1,y2-y1),interpolation=cv2.INTER_NEAREST)
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait(); print('DONE')
