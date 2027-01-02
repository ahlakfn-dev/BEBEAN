# 왼쪽 위 진행순서 줄과, 순서가 바뀔 때 가운데 크게 뜨는 제목(어두운 배경 + 흰 글자, 움직임 없음). YUV 프레임에 바로 그린다.
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
P='/usr/local/share/fonts/pretendard/Pretendard-'
# (제목 시작 초, 제목 끝 초, 글자)  끝 초까지 어두운 화면이 걷힌다
SEC=[(9.6000,11.6000,'1. 네 가지 요소'),(109.0000,111.0000,'2. 추출 세팅이란'),(278.0667,280.2000,'3. 바스켓 용량'),(373.5667,375.7667,'4. 추출하고 맛보기'),(587.5333,589.6667,'5. 분쇄도 조절'),(872.7333,874.9000,'6. 버튼 세팅'),(1136.2667,1138.4000,'7. 정리')]
SEC=[(round(a*30),round(b*30),t) for a,b,t in SEC]
LOW={0:130,6:130}
DIM=.6;IN=8;OUT=8
BX,BY,BH=30,16,54   # 진행순서 줄 자리
# 얼굴이 줄 자리까지 오는 장면(컷에서 컷까지)은 지금 순서 이름만 보여 준다
SHORT=[]
def bar(cur,only=False):
    fb=ImageFont.truetype(P+'Bold.otf',27);fm=ImageFont.truetype(P+'SemiBold.otf',25);K=4
    im=Image.new('RGBA',(1920,80));d=ImageDraw.Draw(im);x=BX+8;it=[]
    for i,(_,_,t) in enumerate(SEC):
        f=fb if i==cur else fm;w=d.textlength(t,font=f);p=12 if i==cur else 3
        if only and i!=cur:continue
        it.append((x,w+2*p,t,f,i==cur));x+=w+2*p
        if i<len(SEC)-1 and not only:it.append((x,20,'>',fm,None));x+=20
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
from functools import lru_cache
@lru_cache(8)
def title(t):
    # 움직이지 않는 제목(꿈틀거림은 "그냥 꿈틀거리지 않게 해"로 뺌)
    g=Image.new('L',(1920,TH));ImageDraw.Draw(g).text((960,TH/2),t,font=TF,fill=255,anchor='mm')
    return np.asarray(g).astype(np.float32)/255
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
        m=title(t)*min(1,(k+1)/4,(b0-f)/OUT);ty=TY+LOW.get(i,0);blend(Y,m,235,0,ty);h=half(m);blend(U,h,128,0,ty//2);blend(V,h,128,0,ty//2)
    im=now(f)[0];al=im[...,3]/255*(min(1,(f-a0+1)/10) if i==0 else 1)
    blend(Y,al,16+im[...,0]*219/255);h=half(al);blend(U,h,128);blend(V,h,128)
    return b.tobytes()
