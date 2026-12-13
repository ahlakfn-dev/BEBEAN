# 컷 영상 위에 방문 수 표시(왼쪽 아래 점 10개), 도착 시각 표시, 자막, 끝 화면을 얹는다.
# 흰 바탕·검정 글자·Pretendard만 쓴다. 쓰기: python3 graphics.py <src.mp4> <out.mp4> <자막.json> [시작초 끝초]
import cv2, numpy as np, sys, json, subprocess
from PIL import Image, ImageDraw, ImageFont
FPS=30000/1001; W,H=1920,1080; SS=2
FD='/usr/local/share/fonts/pretendard/Pretendard-%s.otf'
_f={}
def F(w,s):
    if (w,s) not in _f: _f[(w,s)]=ImageFont.truetype(FD%w,s*SS)
    return _f[(w,s)]
def tw(t,f): return f.getlength(t)/SS
def fin(im): return np.asarray(im.resize((im.width//SS,im.height//SS),Image.LANCZOS))
def label(parts,h=64,pad=24):
    # parts=[(글,굵기,크기)] → 흰 상자에 검정 글자
    w=int(sum(tw(t,F(wt,s)) for t,wt,s in parts)+pad*2+0.5)
    im=Image.new('RGBA',(w*SS,h*SS),(255,255,255,255)); d=ImageDraw.Draw(im); x=pad*SS
    for t,wt,s in parts:
        d.text((x,h*SS/2),t,font=F(wt,s),fill=(0,0,0,255),anchor='lm'); x+=F(wt,s).getlength(t)
    return fin(im)
# ── 이야기 시각표(영상 속 초). 시각은 원본 파일 이름의 촬영 시각 ──
ARR=[35.10,73.77,172.74,211.58,232.53,253.62]      # 카페에 들어선 순간(방문 수 +1)
COLD=3.937                                           # 여기까지는 오후 4시 27분 장면(5곳째 뒤)
STAMPS=[(0.3,3.6,'오후 4:27',''),(4.4,9.1,'미션','오후 12시~6시 · 카페 10곳'),
 (35.3,38.0,'오후 12:34','첫 번째 · 카페 웨인'),(73.97,77.6,'오후 2:00','두 번째 · 앙트레'),
 (136.2,139.6,'오후 2:41','전화 상담'),(172.94,176.5,'오후 2:55','세 번째 카페'),
 (211.78,213.9,'오후 3:14','네 번째 · 행집'),(232.73,236.3,'오후 4:06','다섯 번째 · 레온'),
 (253.82,257.4,'오후 5:08','여섯 번째 카페')]
# 말만 이어지는 긴 구간에 끼워 넣는 장면(소리는 그대로, 화면만 바꿈): (시작초, 끝초, 파일)
import os
KD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'끼움')
CUTAWAYS=[(20.12,26.22,'0007.mp4'),(56.59,63.0,'0032.mp4'),(199.6,203.3,'0041.mp4')]
HX,HY,HH=48,952,64; SY=HY-12-64; SUBCY=984; SUBF=50
# 세로 쇼츠 등 다른 판은 설정 파일(GFX_CFG)로 위 값을 바꾼다
if os.environ.get('GFX_CFG'): globals().update(json.load(open(os.environ['GFX_CFG'])))
ease=lambda x:1-(1-min(1,max(0,x)))**3
def hud(fill):
    # fill: 점 10개의 채움 정도(0~1.3). 1보다 크면 '톡' 커지는 중
    r,sp,pad=10,30,24; n=sum(1 for v in fill if v>=0.5); txt=f'{n}/10'; f=F('SemiBold',34)
    w=int(pad*2+sp*9+2*r+18+tw('10/10',f)); im=Image.new('RGBA',(w*SS,HH*SS),(255,255,255,255)); d=ImageDraw.Draw(im)
    for i,v in enumerate(fill):
        cx=(pad+r+sp*i)*SS; cy=HH*SS/2
        d.ellipse((cx-r*SS,cy-r*SS,cx+r*SS,cy+r*SS),outline=(0,0,0,255),width=int(2*SS))
        if v>0: rr=r*SS*v; d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),fill=(0,0,0,255))
    d.text(((pad+sp*9+2*r+18)*SS,HH*SS/2),txt,font=f,fill=(0,0,0,255),anchor='lm')
    return fin(im)
_c={}
def cached(k,fn):
    if k not in _c: _c[k]=fn()
    return _c[k]
def fill_at(t):
    if t<COLD: return [1]*5+[0]*5
    if t<COLD+0.5:                       # 되감기: 5개가 뒤에서부터 비워진다
        x=(t-COLD)/0.5*5; return [max(0,min(1,(5-i)-x)) for i in range(5)]+[0]*5
    fl=[0.0]*10
    for i,a in enumerate(ARR):
        if t>=a+0.2:
            x=(t-a-0.2)*FPS/10          # 10프레임 동안 커졌다가 제자리
            fl[i]=1 if x>=1 else (1.35*ease(x/0.6) if x<0.6 else 1.35-0.35*(x-0.6)/0.4)
    return fl
def elements(fi,subs,N):
    # 이 프레임에 그릴 것들: (이름, 그림, x, y, 투명도)
    t=fi/FPS; out=[]
    fl=fill_at(t); key=tuple(round(v,2) for v in fl)
    out.append(('hud',cached(('h',key),lambda:hud(fl)),HX,HY,1.0))
    for a,b,t1,t2 in STAMPS:
        if a<=t<b:
            parts=[(t1,'Bold',34)]+([('   '+t2,'Medium',34)] if t2 else [])
            im=cached(('s',t1,t2),lambda:label(parts))
            k=min(ease((t-a)*FPS/8),ease((b-t)*FPS/6))
            out.append(('stamp',im,int(HX-24*(1-k)),SY,k))
    for a,b,c in subs:
        if a<=fi<b:
            im=cached(('c',c),lambda:label([(c,'SemiBold',SUBF)],h=int(SUBF*1.56),pad=28))
            out.append(('sub',im,(W-im.shape[1])//2,SUBCY-int(SUBF*0.78),1.0))
    return out
def endcard(k):
    # 끝 화면: 흰 바탕에 점 10개 중 6개가 차례로 채워지고, 결과 글이 뜬다. k=끝 화면 안의 프레임 번호
    im=Image.new('RGB',(W*SS,H*SS),(255,255,255)); d=ImageDraw.Draw(im); r=30; sp=min(104,(W-140)/9.5); x0=W/2-sp*4.5; cy=H/2-140
    for i in range(10):
        cx=(x0+sp*i)*SS
        d.ellipse((cx-r*SS,cy*SS-r*SS,cx+r*SS,cy*SS+r*SS),outline=(0,0,0),width=4*SS)
        if i<6:
            x=(k-10-i*6)/10
            if x>0:
                v=1 if x>=1 else (1.3*ease(x/0.6) if x<0.6 else 1.3-0.3*(x-0.6)/0.4); rr=r*SS*v
                d.ellipse((cx-rr,cy*SS-rr,cx+rr,cy*SS+rr),fill=(0,0,0))
    e=ease((k-52)/10)
    if k>=52:
        g=int(255*(1-e)); off=(1-e)*16*SS
        d.text((W*SS/2,(H/2+50)*SS+off),'10곳 중 6곳',font=F('Bold',140),fill=(g,g,g),anchor='mm')
        d.text((W*SS/2,(H/2+190)*SS+off),'오후 6시 · 미션 실패',font=F('Medium',46),fill=(g,g,g),anchor='mm')
    return np.asarray(im.resize((W,H),Image.LANCZOS))[:,:,::-1]
def blend(fr,im,x,y,a):
    h,w=im.shape[:2]; x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    src=im[y0-y:y1-y,x0-x:x1-x]; al=(src[:,:,3:4].astype(np.float32)/255)*a
    reg=fr[y0:y1,x0:x1].astype(np.float32); fr[y0:y1,x0:x1]=(reg*(1-al)+src[:,:,2::-1].astype(np.float32)*al).astype(np.uint8)
if __name__=='__main__':
    src,out,sj=sys.argv[1:4]; subs=json.load(open(sj))
    cap=cv2.VideoCapture(src); N=int(cap.get(7))
    t0,t1=(float(sys.argv[4]),float(sys.argv[5])) if len(sys.argv)>5 else (0,None)
    f0=round(t0*FPS); END=105; f1=N+END if t1 is None else round(t1*FPS)
    cap.set(1,f0)
    ain=['-ss',f'{f0/FPS:.4f}','-t',f'{(min(f1,N)-f0)/FPS:.4f}','-i',src] if f0<N else ['-f','lavfi','-t','0.1','-i','anullsrc=r=48000:cl=stereo']
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30000/1001','-i','-']+ain+
        ['-map','0:v','-map','1:a','-af',f'apad=whole_dur={(f1-f0)/FPS:.4f}','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',
         '-c:a','aac','-b:a','192k','-video_track_timescale','30000','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for fi in range(f0,f1):
        if fi<N:
            ok,fr=cap.read()
            if not ok: fr=np.zeros((H,W,3),np.uint8)
            for a_,b_,fn in CUTAWAYS:
                if round(a_*FPS)<=fi<round(b_*FPS):
                    if fn not in _c: _c[fn]=cv2.VideoCapture(os.path.join(KD,fn)); _c[fn].set(1,max(0,fi-round(a_*FPS)))
                    ok2,k=_c[fn].read()
                    if ok2: fr=k
            for name,im,x,y,a in elements(fi,subs,N): blend(fr,im,x,y,a)
        else: fr=endcard(fi-N)
        ff.stdin.write(np.ascontiguousarray(fr).tobytes())
    ff.stdin.close(); ff.wait(); print('DONE',out,f1-f0)
