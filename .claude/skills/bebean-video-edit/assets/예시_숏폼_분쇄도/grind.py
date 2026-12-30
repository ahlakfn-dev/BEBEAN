# 사용: grind.py A|B pipe 시작 끝   /   grind.py A|B still t1 t2 ...
import sys,json,math,random,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
D='작업/03_그래픽/'; W,H,FPS=1080,1920,30
FD='/usr/local/share/fonts/pretendard/Pretendard-'
F=lambda w,s,c={}: c.setdefault((w,s),ImageFont.truetype(FD+w+'.otf',s))
BG=(255,255,255);INK=(17,17,17);GRAY=(110,110,108);LG=(205,205,201)
NOTCH=[2,2.5,3,3.5,4]; SEC=[36,31,27,22,18]          # 사용자가 준 값
TX=[156,352,548,744,940]                              # 눈금 화면 x
STOP=[168,348,533,738,952]                            # 손가락이 멈추는 x
fin={int(k):v for k,v in json.load(open(D+'finger.json')).items()}
fin={k:v for k,v in fin.items() if v[1]<1116}         # 눈금에 닿아 있을 때만
T0=5.0
def build():
    v,out=3.0,[]
    for f in range(1366):
        if f in fin: v=float(np.interp(fin[f][0],STOP,NOTCH))
        else: v=min(NOTCH,key=lambda n:abs(n-v))
        for n in NOTCH:
            if abs(v-n)<0.05: v=n
        out.append(v)
    a=np.array(out); return np.convolve(np.pad(a,2,mode='edge'),np.ones(5)/5,'valid')
VAL=build()
random.seed(7)
def grains():
    S=1400; im=Image.new('L',(S,S),255); d=ImageDraw.Draw(im)
    for j in range(-1,36):
        for i in range(-1,36):
            x=i*40+(20 if j%2 else 0)+random.uniform(-5,5); y=j*40+random.uniform(-5,5)
            r=random.uniform(13,19); k=random.randint(6,8); o=random.random()*6
            d.polygon([(x+r*random.uniform(.8,1.1)*math.cos(o+2*math.pi*q/k),y+r*random.uniform(.8,1.1)*math.sin(o+2*math.pi*q/k)) for q in range(k)],fill=random.choice([17,40,60]))
    return im
GR=grains()
def ease(p): p=max(0,min(1,p)); return 1-(1-p)**3
def ctext(d,x,y,s,f,c): d.text((x,y),s,font=f,fill=c,anchor='mm')
def slider(d,v,a):
    d.rounded_rectangle((56,1022,1024,1096),14,fill=BG)
    d.line((TX[0],1088,TX[-1],1088),fill=INK,width=4)
    ctext(d,99,1051,'곱게',F('SemiBold',30),INK); ctext(d,985,1051,'굵게',F('SemiBold',30),INK)
    for n,x in zip(NOTCH,TX):
        near=max(0,1-abs(v-n)/0.25)
        d.line((x,1076,x,1088),fill=INK,width=4)
        ctext(d,x,1051,f'{n:g}',F('ExtraBold' if near>.5 else 'Medium',46 if near>.5 else 36),INK if near>.5 else GRAY)
    kx=float(np.interp(v,NOTCH,TX)); d.ellipse((kx-15,1073,kx+15,1103),fill=INK,outline=BG,width=4)
def grain_box(im,v,box):
    x0,y0,x1,y1=box; w=x1-x0; h=y1-y0
    z=0.30+(v-2)/2*1.0                                # 굵을수록 알갱이가 커짐
    cw,ch=w/z,h/z
    c=GR.resize((w,h),Image.LANCZOS,box=(700-cw/2,700-ch/2,700+cw/2,700+ch/2)) if cw<=1400 else GR.resize((w,h))
    m=Image.new('L',(w*2,h*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),36,fill=255); m=m.resize((w,h))
    im.paste(Image.merge('RGBA',(c,c,c,Image.new('L',(w,h),255))),(x0,y0),m)
def panelA(im,d,v):
    s=round(float(np.interp(v,NOTCH,SEC)))
    d.rounded_rectangle((90,240,990,530),24,fill=BG)
    d.text((140,275),'추출시간',font=F('SemiBold',42),fill=GRAY)
    t=str(s); d.text((132,508),t,font=F('Black',190),fill=INK,anchor='ls')
    d.text((132+F('Black',190).getlength(t)+12,508),'초',font=F('Bold',76),fill=INK,anchor='ls')
    ctext(d,805,298,f'분쇄도 {min(NOTCH,key=lambda n:abs(n-v)):g}',F('Bold',46),INK)
    grain_box(im,v,(660,335,950,500))
def panelB(im,d,v,p):
    d.rounded_rectangle((56,200,1024,560),24,fill=BG)
    d.text((988,228),'분쇄도별 추출시간',font=F('SemiBold',38),fill=GRAY,anchor='ra')
    base=536
    for n,x,s in zip(NOTCH,TX,SEC):
        on=abs(v-n)<0.25; h=s/36*200*ease(p*1.6-(n-2)*.3)
        d.rounded_rectangle((x-54,base-h,x+54,base),8,fill=INK if on else LG)
        ctext(d,x,base-h-32,f'{s}초',F('ExtraBold' if on else 'Medium',58 if on else 38),INK if on else GRAY)
def frame(style,t):
    im=Image.new('RGBA',(W,H),(0,0,0,0))
    if t<T0: return im
    v=float(VAL[min(1365,round(t*FPS))]); p=(t-T0)/.3
    d=ImageDraw.Draw(im); slider(d,v,1)
    (panelA(im,d,v) if style=='A' else panelB(im,d,v,(t-T0)/.5))
    if p<1:
        e=ease(p); a=np.array(im); a[...,3]=(a[...,3]*e).astype(np.uint8)
        im=Image.fromarray(np.roll(a,int(24*(1-e)),0))
    return im
if __name__=='__main__':
    st,mode=sys.argv[1:3]; ts=list(map(float,sys.argv[3:]))
    if mode=='pipe':
        for f in range(round(ts[0]*FPS),round(ts[1]*FPS)): sys.stdout.buffer.write(frame(st,f/FPS).tobytes())
    else:
        for t in ts:
            p=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i','작업/00_프록시/바탕_1080x1920.mp4','-frames:v','1','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout
            import io; b=Image.open(io.BytesIO(p)).convert('RGBA'); b.alpha_composite(frame(st,t)); b.convert('RGB').save(f'{D}still_{st}_{t:05.2f}.png')
