# 바탕 영상 + 얼굴 목록 + 가릴 곳 + 자막 → 완성 영상 (한 번에 읽고 한 번에 씀)
# 사용: render_final.py 바탕.mp4 얼굴.json 상호.json 자막.json 출력.mp4 [시작초 길이초]
import json,sys,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
src,fj,bj,sj,out=sys.argv[1:6]; ss=float(sys.argv[6]) if len(sys.argv)>6 else 0; dur=float(sys.argv[7]) if len(sys.argv)>7 else None
FPS=30000/1001; W,H=1920,1080
FB='/usr/local/share/fonts/pretendard/Pretendard-Bold.otf'; FK='/usr/local/share/fonts/pretendard/Pretendard-Black.otf'
# ---- 얼굴: 사람별로 묶어서 대표가 아닌 사람만 ----
D=json.load(open(fj)); N=D['frames']; sx=W/D['W']
def iou(a,b):
    i=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    return i/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i+1e-9)
byf={}
for fr,bb,sc,sim in D['faces']: byf.setdefault(fr,[]).append(([v*sx for v in bb],sc,sim))
cutf=set(json.load(open(D['cuts']))) if 'cuts' in D else set()   # 컷이 바뀌는 프레임: 사람 묶음을 끊음
tracks=[]; act=[]
for fr in sorted(byf):
    act=[t for t in act if fr-t['f'][-1]<=12 and not any(t['f'][-1]<c<=fr for c in cutf)]
    for bb,sc,sim in byf[fr]:
        best=max(act,key=lambda t:iou(t['b'][-1],bb),default=None)
        if best and iou(best['b'][-1],bb)>0.15 and best['f'][-1]!=fr:
            best['f'].append(fr); best['b'].append(bb); best['s'].append(sim); best['c'].append(sc)
        else:
            t={'f':[fr],'b':[bb],'s':[sim],'c':[sc]}; tracks.append(t); act.append(t)
boxes=[[] for _ in range(N)]; mine=[[] for _ in range(N)]; nme=nother=0
for t in tracks:
    s=np.array(t['s']); me=np.median(s)>=0.28 or (s>=0.40).mean()>=0.3
    if me:
        nme+=1; F=t['f']; B=np.array(t['b'])
        lo=max([c for c in cutf if c<=F[0]],default=0); hi=min([c for c in cutf if c>F[-1]],default=N)
        for fr in range(max(lo,F[0]-4),min(hi,F[-1]+5)):
            k=np.interp(fr,F,np.arange(len(F))); a_=int(np.floor(k)); b_=min(a_+1,len(F)-1); r=k-a_
            mine[fr].append(B[a_]*(1-r)+B[b_]*r)
        continue
    if len(t['f'])==1 and t['c'][0]<0.6: continue
    nother+=1; F=t['f']; B=np.array(t['b'])
    lo=max([c for c in cutf if c<=F[0]],default=0); hi=min([c for c in cutf if c>F[-1]],default=N)
    for fr in range(max(lo,F[0]-6),min(hi,F[-1]+7)):
        k=np.interp(fr,F,np.arange(len(F))); a=int(np.floor(k)); b=min(a+1,len(F)-1); r=k-a
        boxes[fr].append(('m',B[a]*(1-r)+B[b]*r))
print('사람 묶음',len(tracks),'대표',nme,'가린 사람',nother,flush=True)
BG=[tuple(x) for x in json.load(open(sys.argv[9]))] if len(sys.argv)>9 else []
# ---- 상호: 프레임 구간마다 상자(움직이면 키프레임 여러 개) ----
for e in json.load(open(bj)) if bj!='-' else []:
    K=e['keys']   # [[프레임,x1,y1,x2,y2],...]
    for fr in range(e['from'],min(N,e['to']+1)):
        fs=[k[0] for k in K]; bb=np.array([np.interp(fr,fs,[k[i] for k in K]) for i in range(1,5)])
        boxes[fr].append(('b',bb))
# ---- 자막 그림 미리 만들기 (워크맨식, 2026-12-19) ----
# 나: 검정 상자 위 흰 글자 / 다른 사람: [대괄호] 노란 글자+검정 테두리 / 예능: (괄호) 큰 글자+굵은 검정 테두리, 색 지정 가능
FD='/usr/local/share/fonts/pretendard/'
COL={'white':(255,255,255),'yellow':(255,228,0),'green':(60,235,60),'red':(235,30,35),'sky':(90,200,255)}
def textimg(text,size,font,fill,stroke=0,sfill=(0,0,0),box=None,pad=(16,8)):
    f=ImageFont.truetype(font,size); d=ImageDraw.Draw(Image.new('RGBA',(10,10)))
    x0,y0,x1,y1=d.textbbox((0,0),text,font=f,stroke_width=stroke)
    asc,desc=f.getmetrics()   # 상자 높이를 글자마다 달라지지 않게 글꼴 높이로
    if box:
        w=x1-x0+2*pad[0]; h=int(size*1.0)+2*pad[1]
        im=Image.new('RGBA',(w,h),box+(255,)); ty=(h-(asc+desc))//2+int(size*0.04)
        ImageDraw.Draw(im).text((pad[0]-x0,ty),text,font=f,fill=fill+(255,))
    else:
        im=Image.new('RGBA',(x1-x0+8,y1-y0+8),(0,0,0,0))
        ImageDraw.Draw(im).text((4-x0,4-y0),text,font=f,fill=fill+(255,),stroke_width=stroke,stroke_fill=sfill+(255,))
    return np.array(im)
S=json.load(open(sj)) if sj!='-' else []
fb={}   # 프레임별 얼굴 상자(대표 포함) — 말 자막이 턱에 닿으면 자막을 아래로 내림
for fr,bb,sc,sim in D['faces']: fb.setdefault(fr,[]).append([v*sx for v in bb])
def touches(c,img,cy):
    h,w=img.shape[:2]; x1,x2,y1=W/2-w/2,W/2+w/2,cy-h/2
    return any(b[3]>y1-6 and b[2]>x1 and b[0]<x2 for fr in range(round(c['t0']*FPS),round(c['t1']*FPS)) for b in fb.get(fr,[]))
items=[]
for c in S:
    if c['kind']=='말' and c.get('who','나')=='나':
        img=textimg(c['text'],60,FD+'Pretendard-SemiBold.otf',(255,255,255),box=(0,0,0)); cx,cy=W//2,910
        if touches(c,img,cy): cy=985
    elif c['kind']=='말':   # 내 말과 동시에 나오면 워크맨처럼 그 위에 작게 띄움
        img=textimg('['+c['text']+']',52,FD+'Pretendard-Bold.otf',COL[c.get('color','yellow')],stroke=4); cx,cy=W//2,910
        if any(d['kind']=='말' and d.get('who','나')=='나' and d['t0']<c['t1'] and c['t0']<d['t1'] for d in S): cy=832
        if touches(c,img,cy): cy=cy+75
    else:
        img=textimg('('+c['text']+')',c.get('size',100),FD+'Pretendard-ExtraBold.otf',COL[c.get('color','white')],stroke=9); cx,cy=c['x'],c['y']
    if c['kind']=='말': c['_y']=cy
    items.append((round(c['t0']*FPS),round(c['t1']*FPS),img,cx,cy,c['kind']))
print('아래로 내린 말 자막',sum(1 for c in S if c.get('_y',0) in (985,907,982)),flush=True)
json.dump([c for c in S],open(out+'.자막위치.json','w'),ensure_ascii=False)
def paste(im,img,cx,cy,scale=1.0):
    if scale!=1.0: img=cv2.resize(img,(max(1,int(img.shape[1]*scale)),max(1,int(img.shape[0]*scale))),interpolation=cv2.INTER_LINEAR)
    h,w=img.shape[:2]; x=int(cx-w/2); y=int(cy-h/2)
    X1,Y1,X2,Y2=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if X2<=X1 or Y2<=Y1: return
    a=img[Y1-y:Y2-y,X1-x:X2-x,3:4]/255.0; rgb=img[Y1-y:Y2-y,X1-x:X2-x,:3][:,:,::-1]
    im[Y1:Y2,X1:X2]=(im[Y1:Y2,X1:X2]*(1-a)+rgb*a).astype(np.uint8)
f0=round(ss*FPS); f1=N if dur is None else min(N,f0+round(dur*FPS))
dec=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{ss:.4f}','-i',src]+(['-t',f'{dur:.4f}'] if dur else [])+['-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30000/1001','-i','-','-ss',f'{ss:.4f}']+(['-t',f'{dur:.4f}'] if dur else [])+['-i',sys.argv[8] if len(sys.argv)>8 else src,'-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
for fr in range(f0,f1):
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    im=np.frombuffer(b,np.uint8).reshape(H,W,3).copy()
    orig=im.copy()
    def mebox(bb,ex=(0.75,0.9,0.75,0.45)):   # 내 머리(머리카락·안경 포함) 영역
        x1,y1,x2,y2=bb; w,h=x2-x1,y2-y1
        return [int(max(0,x1-w*ex[0])),int(max(0,y1-h*ex[1])),int(min(W,x2+w*ex[2])),int(min(H,y2+h*ex[3]))]
    if any(a<=fr<b for a,b in BG):   # 배경 흐림: 내 몸은 남김
        bl=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),5.5),(W,H))
        keep=np.zeros((H,W),np.float32)
        for bb in mine[fr]:
            x1,y1,x2,y2=bb; w,h=x2-x1,y2-y1
            cv2.ellipse(keep,(int((x1+x2)/2),int(y1+h*0.45)),(int(w*1.25),int(h*1.35)),0,0,360,1,-1)
            cv2.rectangle(keep,(int(x1-w*1.6),int(y2+h*0.2)),(int(x2+w*1.6),H),1,-1)
        keep=cv2.GaussianBlur(keep,(0,0),25)[:,:,None]
        im=(im*keep+bl*(1-keep)).astype(np.uint8)
    for kind,(x1,y1,x2,y2) in sorted(boxes[fr],key=lambda k:k[0]=='m'):
        g=1.45 if kind=='m' else 1.0
        cx,cy,bw,bh=(x1+x2)/2,(y1+y2)/2,(x2-x1)*g,(y2-y1)*g
        X1,Y1,X2,Y2=[int(v) for v in (max(0,cx-bw/2),max(0,cy-bh/2),min(W,cx+bw/2),min(H,cy+bh/2))]
        if X2-X1<4 or Y2-Y1<4: continue
        roi=im[Y1:Y2,X1:X2]
        if kind=='m':
            blk=max(6,min(X2-X1,Y2-Y1)/7); sm=cv2.resize(roi,(max(2,int((X2-X1)/blk)),max(2,int((Y2-Y1)/blk))),interpolation=cv2.INTER_AREA)
            im[Y1:Y2,X1:X2]=cv2.resize(sm,(X2-X1,Y2-Y1),interpolation=cv2.INTER_NEAREST)
        else:
            sg=max(8,(Y2-Y1)/6); q=max(1,int(sg/6))   # 빠르게: 줄여서 흐리고 다시 키움(같은 모양)
            sm=cv2.resize(roi,(max(2,(X2-X1)//q),max(2,(Y2-Y1)//q)),interpolation=cv2.INTER_AREA)
            im[Y1:Y2,X1:X2]=cv2.resize(cv2.GaussianBlur(sm,(0,0),sg/q),(X2-X1,Y2-Y1),interpolation=cv2.INTER_LINEAR)
            for bb in mine[fr]:   # 상호 가림이 내 얼굴을 덮지 않게
                p1,q1,p2,q2=mebox(bb)
                if p1<X2 and X1<p2 and q1<Y2 and Y1<q2:
                    u1,v1,u2,v2=max(p1,X1),max(q1,Y1),min(p2,X2),min(q2,Y2); im[v1:v2,u1:u2]=orig[v1:v2,u1:u2]
    for a,b2,img,cx,cy,kind in items:
        if a<=fr<b2:
            k=fr-a; sc=1.0
            if kind!='말': sc=[0.6,0.9,1.12,1.08,1.02][k] if k<5 else 1.0   # 톡 튀어나오기
            paste(im,img,cx,cy,sc)
    enc.stdin.write(im.tobytes())
enc.stdin.close(); enc.wait(); print('끝',out)
