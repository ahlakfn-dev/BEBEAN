# 처음 2분 그래픽·자막 레이어를 프레임마다 그려 ffmpeg로 바탕 영상 위에 얹는다
import sys,subprocess,math
from PIL import Image,ImageDraw,ImageFont,ImageOps
W,H,FPS=1920,1080,30
import os; NOSUB=os.environ.get("NOSUB")=="1"
B="/home/user/BEBEAN/"; FD="/usr/local/share/fonts/pretendard/Pretendard-"
from functools import lru_cache
@lru_cache(None)
def font(w,s): return ImageFont.truetype(f"{FD}{w}.otf",s)
BG=(246,245,241,255); INK=(17,17,17,255); GRAY=(128,128,126,255); LG=(200,200,196,255)
PH=B+"작업/사진자료/1920/"
def cover(fn,w,h):
    im=Image.open(PH+fn).convert("RGBA"); return ImageOps.fit(im,(w,h),Image.LANCZOS,centering=(0.5,0.5))
P1="메도브(26.8)__DSC03929.JPG";P2="메도브(26.8)__DSC03936.JPG";P14="아케인아르카(26.4)__DSC02548.JPG";P6="밀몽(26.11)__DSC04746.JPG";P13="밀몽(26.11)__DSC04604.JPG"
IMG={"s2":cover(P1,520,700),"c1":cover(P1,340,300),"c2":cover(P2,340,300),"c3":cover(P14,340,300),"c4":cover(P6,340,300),"s10a":cover(P1,440,620),"s10b":cover(P13,440,620)}
logo=Image.open(B+"작업/브랜드/로고_투명.png").convert("RGBA"); lh=50; logo=logo.resize((round(logo.width*lh/logo.height),lh),Image.LANCZOS)
cues=[(float(a),float(b),t) for a,b,t in (l.split("|") for l in open(B+"작업/05_전체완성/cues_final.txt").read().split("\n"))]
END=float(sys.argv[2]) if len(sys.argv)>2 else 526.93
def ease(t0,t,d=0.3):
    p=max(0,min(1,(t-t0)/d)); return 1-(1-p)**3
class Cv:
    def __init__(s,base): s.im=base; s.d=ImageDraw.Draw(s.im)
    def text(s,xy,txt,f,fill=INK,a=1.0,anchor="la",dy=0):
        if a<=0: return
        l,tp,r,bm=f.getbbox(txt,anchor=anchor); x,y=int(xy[0]+l)-2,int(xy[1]+dy+tp)-2
        lay=Image.new("RGBA",(r-l+4,bm-tp+4),(0,0,0,0)); ImageDraw.Draw(lay).text((xy[0]-x,xy[1]+dy-y),txt,font=f,fill=fill,anchor=anchor)
        if a<1: lay.putalpha(lay.getchannel("A").point(lambda v:int(v*a)))
        s.im.alpha_composite(lay,(max(0,x),max(0,y)))
    def pop(s,t0,t,xy,txt,f,fill=INK,anchor="la"):
        if t<t0: return
        e=ease(t0,t); s.text(xy,txt,f,fill,e,anchor,dy=round(24*(1-e)))
    def rect(s,box,fill,r=0): s.d.rounded_rectangle(box,r,fill=fill) if r else s.d.rectangle(box,fill=fill)
    def paste(s,img,xy,t0=None,t=None):
        if t0 is not None:
            if t<t0: return
            e=ease(t0,t); img=img.copy(); img.putalpha(img.getchannel("A").point(lambda v:int(v*e))); xy=(xy[0],xy[1]+round(24*(1-e)))
        s.im.alpha_composite(img,xy)
def bgimg(): return Image.new("RGBA",(W,H),BG)
def title(c,t,t0,txt): c.pop(t0,t,(W//2,150),txt,font("ExtraBold",54),anchor="mm")

def s2(c,t):
    c.paste(IMG["s2"],(230,170))
    x=880
    c.pop(10.99,t,(x,250),"월매출",font("Medium",40),GRAY); c.pop(10.99,t,(x,300),"1,100만 원",font("ExtraBold",112))
    c.pop(13.63,t,(x,480),"사장님 손에 남는 돈",font("Medium",40),GRAY); c.pop(15.79,t,(x,530),"약 9만 원",font("ExtraBold",150))
    if t>=16.79:
        e=ease(16.79,t); c.pop(16.79,t,(x,740),"매출의 1% 미만",font("Bold",48))
        c.rect((x,808,x+int(350*e),814),INK)
WF=[("매출",1144,19.24,"1,144만"),("부가세",104,20.94,"−104만"),("재료비",495,22.31,"−495만"),("카드 수수료 등",6,24.50,"−6만"),("고정비",530,26.37,"−530만"),("소득세",0,29.10,"0"),("남는 돈",9,33.58,"9만 원")]
def s3(c,t):
    title(c,t,18.4,"월매출 1,144만 원에서 빠지는 돈")
    base=800; sc=520/1144; x0=250; cw=150; gap=55; run=0
    c.rect((x0-30,base,x0+7*(cw+gap)-gap+30,base+3),LG)
    for i,(nm,v,t0,lab) in enumerate(WF):
        x=x0+i*(cw+gap)
        if t<t0: 
            if i==0: pass
            continue
        e=ease(t0,t,0.4)
        if i==0: top,bot,col=base-v*sc,base,INK; run=v
        elif nm=="남는 돈": top,bot,col=base-v*sc,base,INK
        else: top,bot,col=base-run*sc,base-(run-v)*sc,(189,189,186,255); run-=v
        if v>0:
            yb=top+(bot-top)*(1-e) if i>0 and nm!="남는 돈" else bot-(bot-top)*e
            if i==0 or nm=="남는 돈": c.rect((x,min(yb,bot-1),x+cw,bot),col)
            else: c.rect((x,top,x+cw,max(top+1,top+(bot-top)*e)),col)
        big=nm=="남는 돈"
        c.pop(t0,t,(x+cw//2,(top if v>0 else base)-(24 if not big else 30)),lab,font("ExtraBold",64 if big else 38),anchor="ms")
        c.text((x+cw//2,base+22),nm,font("SemiBold",28),INK if big else (90,90,88,255),ease(t0,t),"ma")
        if big and t>=t0: c.rect((x-6,base+64,x+cw+6,base+70),INK)
def memo(c,t,t0,t1,lines):
    if not(t0<=t<t1): return
    e=ease(t0,t,0.25); hgt=50+len(lines)*72
    card=Image.new("RGBA",(600,hgt),(0,0,0,0)); d=ImageDraw.Draw(card); d.rounded_rectangle((0,0,599,hgt-1),18,fill=(255,255,255,int(238*e)))
    c.im.alpha_composite(card,(70,300))
    for k,(tt,txt,f,col) in enumerate(lines):
        if t<tt: continue
        y=330+k*72; c.pop(tt,t,(110,y),txt,f,col)
        if col==INK and t>=tt: c.rect((92,y+16,100,y+24),INK)
def s5(c,t):
    c.pop(42.95,t,(W//2,500),"자세한 계산",font("ExtraBold",110),anchor="mm")
    e=ease(43.1,t,0.5); c.rect((W//2-int(260*e),585,W//2+int(260*e),591),INK)
CARDS=[("c1","아메리카노","60잔",52.02),("c2","라떼·스무디 등","40잔",54.30),("c3","디저트","30개",55.71),("c4","케이크","15조각",56.83)]
def s6(c,t):
    title(c,t,51.0,"아메리카노 2,000원 매장의 하루")
    for i,(k,nm,v,t0) in enumerate(CARDS):
        x=170+i*(340+50); y=230
        if t<t0: continue
        c.paste(IMG[k],(x,y),t0,t)
        c.pop(t0,t,(x+170,y+330),nm,font("SemiBold",32),(70,70,68,255),"ma"); c.pop(t0+0.1,t,(x+170,y+378),v,font("ExtraBold",60),INK,"ma")
    if t>=60.07:
        e=ease(60.07,t,0.35); x1,x2=170,170+340+50+340; y=730
        c.rect((x1,y,x1+int((x2-x1)*e),y+5),INK); c.rect((x1,y-18,x1+5,y+5),INK)
        if e>0.99: c.rect((x2-5,y-18,x2,y+5),INK)
        c.pop(60.07,t,((x1+x2)//2,y+26),"음료 하루 100잔",font("Bold",44),anchor="ma")
def s7(c,t):
    c.pop(61.83,t,(W//2,280),"하루 매출 44만 원",font("Bold",64),anchor="mm")
    c.pop(63.35,t,(W//2,390),"× 26일 영업",font("Bold",56),GRAY,"mm")
    if t>=64.9: e=ease(64.9,t); c.rect((W//2-int(330*e),455,W//2+int(330*e),460),INK)
    c.pop(64.9,t,(W//2,570),"월 1,144만 원",font("ExtraBold",124),anchor="mm")
    c.pop(67.97,t,(W//2,710),"사장님 + 직원 1명 운영",font("Medium",40),GRAY,"mm")
def s8(c,t):
    title(c,t,73.13,"첫 번째로 빠지는 돈 · 부가세")
    if t<81.58:
        c.pop(73.6,t,(360,330),"아메리카노 한 잔  2,000원",font("SemiBold",40))
        if t>=73.6:
            e=ease(73.6,t,0.4); L=1200; cut=round(L*182/2000); x0=360; y=410
            c.rect((x0,y,x0+int((L-cut)*e),y+110),INK)
            if t<78.98: c.rect((x0+L-cut,y,x0+int(L*e),y+110),INK) if e>(L-cut)/L else None
            else:
                d=ease(78.98,t,0.45); yy=y+round(150*d)
                c.rect((x0+L-cut+round(20*d),yy,x0+L+round(20*d),yy+110),(150,150,147,255))
                c.pop(79.1,t,(x0+L-cut//2+20,yy+140),"부가세 182원",font("ExtraBold",50),anchor="ma")
                c.pop(79.4,t,(x0+L-cut//2+20,yy+205),"2,000원 ÷ 11",font("Medium",34),GRAY,"ma")
    elif t<89.45:
        c.pop(81.7,t,(W//2,330),"월 매출 1,144만 원 ÷ 11",font("Bold",64),anchor="mm")
        c.pop(83.74,t,(W//2,520),"부가세 104만 원",font("ExtraBold",120),anchor="mm")
        c.pop(85.3,t,(W//2,680),"나중에 나라에 낼 돈",font("Medium",42),GRAY,"mm")
    else:
        c.pop(89.45,t,(W//2,360),"1,144만 − 104만",font("Bold",56),GRAY,"mm")
        c.pop(89.99,t,(W//2,500),"실제 매출",font("Bold",54),anchor="mm")
        c.pop(90.5,t,(W//2,640),"1,040만 원",font("ExtraBold",150),anchor="mm")
SEG=[("원두",560,111.80,INK,"(1kg 28,000원 ÷ 50잔)"),("컵·뚜껑·빨대",150,114.45,(105,105,103,255),""),("얼음·물",40,116.53,(160,160,157,255),""),("캐리어·냅킨 등 소모품",50,118.97,(205,205,201,255),"")]
def s10(c,t):
    title(c,t,101.95,"두 번째로 빠지는 돈 · 재료비")
    c.paste(IMG["s10b"] if 106.35<=t<113.0 else IMG["s10a"],(200,230))
    if 106.35<=t<113.0: c.text((420,870),"원두",font("SemiBold",30),GRAY,1,"ma")
    x0=760
    c.pop(104.03,t,(x0,250),"아이스 아메리카노 한 잔 재료비",font("Medium",38),GRAY)
    c.pop(105.41,t,(x0,300),"800원",font("ExtraBold",120))
    bx=x0; Lp=940; y=490
    c.rect((bx,y,bx+Lp,y+90),(232,231,227,255),8)
    acc=0
    for k,(nm,v,t0,col,note) in enumerate(SEG):
        w=round(Lp*v/800)
        yy=620+k*62
        if k==0 and 106.93<=t<t0:
            c.rect((x0,yy+8,x0+26,yy+34),col); c.pop(106.93,t,(x0+44,yy),nm,font("Bold",40)); c.pop(106.93,t,(x0+44+400,yy+6),"(1kg 28,000원 ÷ 50잔)",font("Medium",32),GRAY)
        if t>=t0:
            e=ease(t0,t,0.4); c.rect((bx+acc,y,bx+acc+max(1,int(w*e)),y+90),col)
            c.rect((x0,yy+8,x0+26,yy+34),col)
            c.pop(t0 if k else 0,t,(x0+44,yy),f"{nm}  {v}원",font("Bold",40)) 
            if note: c.pop(0,t,(x0+44+400,yy+6),note,font("Medium",32),GRAY)
        acc+=w
exec(open(B+'작업/05_전체완성/scenes2.py').read())
SCENES=[(10.35,18.45,s2),(18.45,35.05,s3),(42.95,44.65,s5),(51.00,61.10,s6),(61.10,69.60,s7),(72.90,91.89,s8),(101.71,119.93,s10)]+SCENES2
def tag(c,t):
    txt="월매출 1,100만 원 저가커피 · "+("요약" if t<42.95 else "자세한 계산")
    f=font("SemiBold",26); w=c.d.textlength(txt,font=f)
    c.rect((40,38,40+int(w)+56,92),(255,255,255,230),10); c.rect((56,52,62,78),INK); c.text((78,50),txt,f)
def brand(c):
    pw,ph=logo.width+36,logo.height+26; x=W-40-pw; y=38
    c.rect((x,y,x+pw,y+ph),(255,255,255,230),10); c.im.alpha_composite(logo,(x+18,y+13))
def sub(c,t):
    for a,b,txt in cues:
        if a<=t<b:
            f=font("Bold",44); w=c.d.textlength(txt,font=f); bw=max(760,int(w)+120); x=(W-bw)//2; y=H-60-76
            c.rect((x,y,x+bw,y+76),(255,255,255,240),12); c.d.rounded_rectangle((x,y,x+bw,y+76),12,outline=(210,210,206,255),width=2)
            c.rect((x+22,y+20,x+28,y+56),INK); c.text((W//2,y+38),txt,f,anchor="mm"); return
def frame(t):
    sc=next((s for s in SCENES if s[0]<=t<s[1]),None)
    c=Cv(bgimg() if sc else Image.new("RGBA",(W,H),(0,0,0,0)))
    if sc: sc[2](c,t)
    memo(c,t,35.11,41.87,[(35.55,"아메리카노 2,000원",font("Bold",42),INK),(37.13,"하루 음료 100잔",font("Bold",42),INK),(38.83,"사장님 + 직원 1명",font("Bold",42),INK)])
    memo(c,t,91.89,101.71,[(92.47,"연매출 1억 400만 원 이상",font("Medium",34),GRAY),(93.77,"일반과세자 기준",font("Bold",42),INK),(98.93,"이후 비용은 부가세 뺀 금액",font("Bold",38),INK)])
    memos2(c,t)
    tag(c,t); brand(c)
    if not NOSUB: sub(c,t)
    return c.im
if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="still":
        for ts in sys.argv[3:]: frame(float(ts)).save(f"/tmp/claude-0/s/965282463330/scratchpad/ov_{ts}.png")
    else:
        n=round(END*FPS); p=sys.stdout.buffer
        for i in range(n): p.write(frame(i/FPS).tobytes())
