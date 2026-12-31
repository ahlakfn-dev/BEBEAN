# 왼쪽 위 진행순서 줄과, 순서가 바뀔 때 가운데 크게 뜨는 제목(어두운 배경 + 꿈틀거리는 글자). YUV 프레임에 바로 그린다.
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
P='/usr/local/share/fonts/pretendard/Pretendard-'
# (제목 시작 초, 제목 끝 초, 글자)  끝 초까지 어두운 화면이 걷힌다
SEC=[(6.2,8.4,'유의사항'),(122.9,125.2667,'전체 추출루틴'),(252.7333,254.9333,'1. 포터필터'),(400.0333,402.2333,'2. 도징'),(964.4667,966.6667,'3. 포터필터 vs 도징컵'),(1144.9,1147.1,'4. 장착&추출'),(1393.7667,1395.4667,'5. 마무리')]
SEC=[(round(a*30),round(b*30),t) for a,b,t in SEC]
DIM=.6;IN=8;OUT=8
BX,BY,BH=30,18,48   # 진행순서 줄 자리
# 얼굴이 줄 자리까지 오는 장면(컷에서 컷까지)은 지금 순서 이름만 보여 준다
SHORT=[(301.4333,318.4),(704.5667,738.5667),(951.5,964.4667),(1430.8,1440.2333)]
def bar(cur,only=False):
    fb=ImageFont.truetype(P+'Bold.otf',24);fm=ImageFont.truetype(P+'SemiBold.otf',22);K=4
    im=Image.new('RGBA',(1920,80));d=ImageDraw.Draw(im);x=BX+8;it=[]
    for i,(_,_,t) in enumerate(SEC):
        f=fb if i==cur else fm;w=d.textlength(t,font=f);p=12 if i==cur else 3
        if only and i!=cur:continue
        it.append((x,w+2*p,t,f,i==cur));x+=w+2*p
        if i<len(SEC)-1 and not only:it.append((x,24,'>',fm,None));x+=24
    m=Image.new('L',(1920*K,80*K));md=ImageDraw.Draw(m);md.rounded_rectangle((BX*K,BY*K,(x+8)*K,(BY+BH)*K),12*K,fill=240)
    im.paste((255,255,255,255),(0,0),m.resize((1920,80),Image.LANCZOS))
    im.putalpha(m.resize((1920,80),Image.LANCZOS));o=Image.new('RGBA',im.size)
    for x0,w,t,f,c in it:
        if c:
            m2=Image.new('L',(1920*K,80*K));ImageDraw.Draw(m2).rounded_rectangle((x0*K,(BY+6)*K,(x0+w)*K,(BY+BH-6)*K),8*K,fill=255);im.paste((17,17,17,255),(0,0),m2.resize((1920,80),Image.LANCZOS))
    d=ImageDraw.Draw(im)
    for x0,w,t,f,c in it:d.text((x0+w/2,BY+BH/2),t,font=f,fill=(255,255,255,255) if c else (110,110,110,255) if c is False else (165,165,165,255),anchor='mm')
    return np.asarray(im).astype(np.float32),x+8
BAR=[(bar(i),bar(i,True)) for i in range(len(SEC))]
short=lambda f:any(round(a*30)<=f<round(b*30) for a,b in SHORT)
def now(f):
    c=[i for i,q in enumerate(SEC) if q[0]<=f]
    return BAR[c[-1]][short(f)] if c else None
TF=ImageFont.truetype(P+'ExtraBold.otf',132);TH,TY=360,360
def title(t,k):
    # 글자마다 따로 기울고 오르내리며, 획도 물결처럼 휜다
    W=ImageDraw.Draw(Image.new('L',(8,8))).textlength(t,font=TF);x=960-W/2;L=np.zeros((TH,1920),np.float32);s=k/30
    pop=1 if k>=IN else .82+.18*(1-(1-k/IN)**3)
    for i,ch in enumerate(t):
        w=TF.getlength(t[:i+1])-TF.getlength(t[:i]);g=Image.new('L',(1920,TH))
        if ch!=' ':
            ImageDraw.Draw(g).text((x,TH/2),ch,font=TF,fill=255,anchor='lm')
            a=5*np.sin(2*np.pi*1.5*s+i*2.1);dy=9*np.sin(2*np.pi*1.8*s+i*1.3);z=1+.05*np.sin(2*np.pi*2.1*s+i*2.7)
            M=cv2.getRotationMatrix2D((x+w/2,TH/2),a,z);M[1,2]+=dy
            L=np.maximum(L,cv2.warpAffine(np.asarray(g),M,(1920,TH),flags=cv2.INTER_CUBIC))
        x+=w
    Y,X=np.mgrid[0:TH,0:1920].astype(np.float32);p=2*np.pi
    dx=4.5*np.sin(p*(Y/70+1.6*s))+3*np.sin(p*(X/95-1.1*s+Y/150));dy=4.5*np.sin(p*(X/80+1.4*s))+2.5*np.sin(p*(Y/60-1.7*s))
    cx=(X-960)/pop+960;cy=(Y-TH/2)/pop+TH/2
    return np.clip(cv2.remap(L,(cx+dx).astype(np.float32),(cy+dy).astype(np.float32),cv2.INTER_LINEAR),0,255)/255
def blend(p,a,v,x=0,y=0):
    h,w=a.shape;r=p[y:y+h,x:x+w];q=r.astype(np.float32);r[:]=np.clip(q+(v-q)*a+.5,0,255).astype(np.uint8)
half=lambda a:cv2.resize(a,(a.shape[1]//2,a.shape[0]//2),interpolation=cv2.INTER_AREA)
def draw(buf,f):
    cur=[i for i,q in enumerate(SEC) if q[0]<=f]
    if not cur:return buf
    i=cur[-1];a0,b0,t=SEC[i];b=np.frombuffer(bytearray(buf),np.uint8);N=1920*1080
    Y=b[:N].reshape(1080,1920);U=b[N:N*5//4].reshape(540,960);V=b[N*5//4:].reshape(540,960)
    if f<b0:
        k=f-a0;e=min(1,(k+1)/IN,(b0-f)/OUT);dm=DIM*e
        lut=lambda c:np.clip(c+(np.arange(256)-c)*(1-dm)+.5,0,255).astype(np.uint8)
        Y[:]=lut(16)[Y];U[:]=lut(128)[U];V[:]=lut(128)[V]
        m=title(t,k)*min(1,(k+1)/4,(b0-f)/OUT);blend(Y,m,235,0,TY);h=half(m);blend(U,h,128,0,TY//2);blend(V,h,128,0,TY//2)
    im=now(f)[0];al=im[...,3]/255*(min(1,(f-a0+1)/10) if i==0 else 1)
    blend(Y,al,16+im[...,0]*219/255);h=half(al);blend(U,h,128);blend(V,h,128)
    return b.tobytes()
