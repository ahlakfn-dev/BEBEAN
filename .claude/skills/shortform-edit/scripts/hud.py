#!/usr/bin/env python3
"""숏폼 편집 그래픽: 손가락을 따라가는 별 말 + 슬롯처럼 도는 숫자칸.
사용:
  hud.py still 설정.json 디자인 초 출력.png            (투명 배경 한 장)
  hud.py pipe  설정.json 디자인 시작프레임 끝프레임 [배율1|2] > rgba   (배율 2 = 4K 원본용)
  hud.py log   설정.json                               (프레임별 별 위치·숫자)
디자인: A~F
숫자는 '별의 위치'에서만 계산한다. 별이 목표에 닿기 전에는 숫자도 목표에 닿지 않는다.
"""
import json,sys,math,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
HERE=os.path.dirname(os.path.abspath(__file__));FD=HERE+'/../assets/fonts/';PD='/usr/local/share/fonts/pretendard/Pretendard-'
W=1080;S=2;FPS=30

# ---------- 디자인 6종 ----------
W_=(255,255,255,255);K=(17,17,17,255)
T={
 'A':dict(name='깔끔한 흰 칸',font=PD+'Bold.otf',num=PD+'ExtraBold.otf',size=50,nsize=54,text=W_,shadow=1,box=(255,255,255,255),boxtext=K,r=12,label=W_,lfont=PD+'Bold.otf',line=(255,255,255,150)),
 'B':dict(name='자막과 한 세트',font=PD+'SemiBold.otf',num=PD+'Bold.otf',size=48,nsize=52,text=K,bar=(205,205,208,215),box=(255,255,255,255),boxtext=K,r=12,label=W_,lfont=PD+'SemiBold.otf',line=(205,205,208,170)),
 'C':dict(name='777 슬롯머신',font=FD+'black-han-sans.ttf',num=FD+'black-han-sans.ttf',size=54,nsize=60,text=(255,222,130,255),stroke=(40,22,0,255),box=(250,246,235,255),boxtext=(190,20,24,255),r=10,frame='gold',reel=1,label=(255,222,130,255),lfont=FD+'black-han-sans.ttf',line=(230,180,70,190)),
 'D':dict(name='커피 저울 화면',font=PD+'SemiBold.otf',num=FD+'DSEG7Classic-Bold.ttf',unit=PD+'Bold.otf',size=48,nsize=42,text=W_,shadow=1,box=(8,12,14,245),boxtext=(120,240,255,255),glow=1,r=10,edge=(90,100,108,255),label=(190,245,255,255),lfont=PD+'SemiBold.otf',line=(120,240,255,130)),
 'E':dict(name='고급 카페 명조',font=FD+'gowun-batang.ttf',num=FD+'gowun-batang.ttf',size=50,nsize=54,text=(247,238,220,255),shadow=1,box=(20,16,14,150),boxtext=(247,238,220,255),r=2,edge=(214,190,148,255),label=(247,238,220,255),lfont=FD+'gowun-batang.ttf',line=(214,190,148,170)),
 'F':dict(name='보드게임 말판',font=FD+'jua.ttf',num=FD+'jua.ttf',size=54,nsize=58,text=W_,stroke=(35,30,60,255),box=(255,214,64,255),boxtext=(35,30,60,255),r=20,edge=(35,30,60,255),ew=5,drop=1,label=W_,lfont=FD+'jua.ttf',line=(255,255,255,230),dash=1),
}
_fc={}
def F(p,s):
    k=(p,s)
    if k not in _fc:_fc[k]=ImageFont.truetype(p,int(s*S))
    return _fc[k]
def smooth(x):return x*x*(3-2*x)

# ---------- 움직임 ----------
class Motion:
    def __init__(s,c):
        s.c=c;fg={i:h for i,h in json.load(open(c['finger']))}
        st=c['stops'];s.G=[a['v'] for a in st];s.X=[a['x'] for a in st];s.Sec=[a.get('sec') for a in st]
        X=dict(zip(s.G,s.X));n=max(fg)+1;s.x=np.full(n,float(X[c['start']]))
        s.seg=c['moves'];s.steps=[] # 숫자 굴림: 지나온 칸
        for m in s.seg:
            a,b=X[m['from']],X[m['to']];sg=1 if b>a else -1;f0,f1=m['f0'],m['f1']
            raw=[]
            for f in range(f0,f1+1):
                p=[h['x'] for h in fg[f] if h['idx']>1.35 and h['y']<1300]
                raw.append(min(p,key=lambda q:abs(q-(raw[-1] if raw and not np.isnan(raw[-1]) else a))) if p else np.nan)
            raw=np.array(raw);ok=~np.isnan(raw);raw=np.interp(np.arange(len(raw)),np.where(ok)[0],raw[ok])
            pad=np.pad(raw,2,mode='edge');raw=np.convolve(pad,[.1,.2,.4,.2,.1],'valid') # 떨림만 살짝 다듬음(앞뒤 대칭이라 늦어지지 않음)
            cur=a
            for i,f in enumerate(range(f0,f1+1)):
                q=min(max(raw[i],min(a,b)),max(a,b));cur=max(cur,q) if sg>0 else min(cur,q)
                if abs(cur-b)<3:cur=b
                s.x[f]=cur
            if abs(s.x[f1]-b)>=3:print('경고: 별이 목표에 못 닿음',m,s.x[f1],file=sys.stderr)
            s.x[f1:]=b
    def g(s,f):return float(np.interp(s.x[f],s.X,s.G))
    def sec(s,f):return float(np.interp(s.x[f],s.X,s.Sec)) if s.Sec[0] is not None else None
    def dirn(s,f):
        d=-1
        for m in s.seg:
            if f>=m['f0']:d=1 if m['to']>m['from'] else -1
        return d
def reel(v,d):
    """v=지금 값, d=방향 -> (내려가는 숫자, 위에서 나오는 숫자, 진행 0~1)"""
    k=math.floor(v+1e-6) if d>0 else math.ceil(v-1e-6);p=abs(v-k)
    return k,k+d,smooth(min(1,max(0,p)))

# ---------- 그리기 ----------
def rr(d,b,r,**k):d.rounded_rectangle([q*S for q in b],r*S,**k)
DOT=11 # 소수점 자리 폭. 설정에 "div":10 이면 값은 10배 정수(25)로 적고 화면엔 2.5로 보인다
class Hud:
    def __init__(s,c,key,out=1):
        s.out=out;s.c=c;s.t=T[key];s.y0=c['band'][0];s.H=c['band'][1];s.m=Motion(c)
        t=s.t;f=F(t['font'],t['size']);nf=F(t['num'],t['nsize']);uf=F(t.get('unit',t['num']),t['nsize']*(.95 if 'unit' in t else 1))
        L=lambda x,ff:ff.getlength(x)/S
        s.nf,s.uf=nf,uf;s.items=[];x=0;gap=16;padx=16
        s.dw=max(L(q,nf) for q in '0123456789')
        for kind,val in c['row']:
            if kind=='gap':x+=val;continue
            if kind=='text':w=L(val,f);s.items.append((kind,val,x,w))
            else:w=s.dw*2+(DOT if kind=='main' and c.get('div') else 0)+L(val[-1] if kind=='fixed' else val,uf)+4+padx*2;s.items.append((kind,val,x,w))
            x+=w+gap
        tot=x-gap;ox=c.get('row_cx',540)-tot/2;s.items=[(a,b,q+ox,w) for a,b,q,w in s.items];s.row=(ox,ox+tot)
        s.cy=c['row_y']-s.y0;s.bh=c.get('box_h',74);s.base=s.static();s.star=s.mkstar();s.notes=s.mknotes()
    def new(s):return Image.new('RGBA',(W*S,s.H*S),(0,0,0,0))
    def txt(s,im,xy,tx,ff,fill,anchor,big=1):
        t=s.t;xy=(xy[0]*S,xy[1]*S)
        if t.get('shadow') or (t.get('bar') and not big):
            sh=s.new();ImageDraw.Draw(sh).text((xy[0],xy[1]+2*S),tx,font=ff,fill=(0,0,0,230),anchor=anchor,stroke_width=2*S)
            im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4*S)))
        sw=5*S if t.get('stroke') else 0
        ImageDraw.Draw(im).text(xy,tx,font=ff,fill=fill,anchor=anchor,stroke_width=sw if big else int(sw*.8),stroke_fill=t.get('stroke'))
    def static(s):
        t=s.t;im=s.new();d=ImageDraw.Draw(im);cy=s.cy;h=s.bh/2
        if t.get('bar'):rr(d,(s.row[0]-22,cy-h-9,s.row[1]+22,cy+h+9),18,fill=t['bar'])
        f=F(t['font'],t['size'])
        for k,v,x,w in s.items:
            if k=='text':s.txt(im,(x,cy),v,f,t['text'],'lm')
            else:
                b=(x,cy-h,x+w,cy+h)
                if t.get('drop'):rr(ImageDraw.Draw(im),(x,cy-h+7,x+w,cy+h+7),t['r'],fill=(35,30,60,255))
                if t.get('frame')=='gold':
                    g=np.linspace(0,1,s.H*S);col=np.stack([np.interp(g*s.H,[cy-h-7,cy-8,cy+4,cy+h+7],q) for q in ([255,214,150,240],[236,160,96,196],[170,60,24,90])],-1)
                    G=Image.fromarray(np.dstack([np.repeat(col[:,None],W*S,1),np.full((s.H*S,W*S),255)]).astype('uint8'),'RGBA')
                    M=Image.new('L',im.size,0);ImageDraw.Draw(M).rounded_rectangle([q*S for q in (x-7,cy-h-7,x+w+7,cy+h+7)],16*S,fill=255);im.paste(G,(0,0),M)
                rr(ImageDraw.Draw(im),b,t['r'],fill=t['box'],outline=t.get('edge'),width=t.get('ew',2)*S if t.get('edge') else 0)
        # 말판: 선 + 점 + 값
        X=s.m.X;ty=s.c['track_y']-s.y0;d=ImageDraw.Draw(im)
        if t.get('dash'):
            for q in np.arange(X[0],X[-1],22):d.line([q*S,ty*S,min(q+11,X[-1])*S,ty*S],fill=t['line'],width=5*S)
        else:d.line([X[0]*S,ty*S,X[-1]*S,ty*S],fill=t['line'],width=3*S)
        lf=F(t['lfont'],s.c.get('label_size',36))
        for x,g in zip(X,s.m.G):
            r=11;sh=s.new();ImageDraw.Draw(sh).ellipse([(x-r-2)*S,(ty-r)*S,(x+r+2)*S,(ty+r+4)*S],fill=(0,0,0,170));im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3*S)))
            ImageDraw.Draw(im).ellipse([(x-r)*S,(ty-r)*S,(x+r)*S,(ty+r)*S],fill=t['label'],outline=t.get('stroke') or (0,0,0,120),width=2*S)
            s.txt(im,(x,s.c['label_y']-s.y0),f"{g/s.c.get('div',1):g}{s.c['unit']}",lf,t['label'],'mm',0)
        return im
    def mkstar(s):
        n=150*S;c=n/2;R=30*S;im=Image.new('RGBA',(n,n),(0,0,0,0))
        pts=[(c+(R if i%2==0 else R*.5)*math.sin(i*math.pi/5),c-(R if i%2==0 else R*.5)*math.cos(i*math.pi/5)) for i in range(10)]
        m=Image.new('L',(n,n),0);dm=ImageDraw.Draw(m);dm.polygon(pts,fill=255);dm.line(pts+pts[:2],fill=255,width=7*S,joint='curve')
        yy,xx=np.mgrid[0:n,0:n];rad=np.hypot(xx-c,yy-c)/S
        a=np.clip(1-rad/72,0,1)**2.1*215;glow=np.dstack([np.full((n,n),255),np.full((n,n),196),np.full((n,n),60),a]).astype('uint8')
        g=(yy-c+R)/(2*R);g=np.clip(g,0,1);body=np.dstack([np.full((n,n),255),252-g*62,205-g*165,np.asarray(m)]).astype('uint8')
        body=Image.fromarray(body,'RGBA');dark=Image.new('RGBA',(n,n),(120,64,0,0));dark.putalpha(ImageChops.subtract(m.filter(ImageFilter.MaxFilter(5)),m));body.alpha_composite(dark)
        return Image.fromarray(glow,'RGBA'),body
    def mknotes(s):
        """값마다 특징 단어. 별이 칸에 닿은 프레임에 나타나고, 떠나기 시작하면 사라진다."""
        N=s.c.get('notes') or {};out=[];f=F(PD+'SemiBold.otf',s.c.get('note_size',37));h=s.c.get('note_h',60);px=17;gap=12;X=dict(zip(s.m.G,s.m.X))
        for i,m in enumerate(s.m.seg):
            ws=N.get(str(m['to']))
            if not ws:continue
            a=next(q for q in range(m['f0'],m['f1']+1) if s.m.x[q]==X[m['to']]);b=s.m.seg[i+1]['f0'] if i+1<len(s.m.seg) else len(s.m.x)+99
            W_s=[f.getlength(w)/S+2*px for w in ws];tot=sum(W_s)+gap*(len(ws)-1);x=540-tot/2;chips=[]
            assert tot<=1000,('특징 단어가 화면보다 넓음',ws,tot)
            for w,q in zip(ws,W_s):
                c=Image.new('RGBA',(int(q*S)+2,h*S+2),(0,0,0,0));d=ImageDraw.Draw(c);d.rounded_rectangle([0,0,int(q*S),h*S],10*S,fill=(8,12,14,225),outline=(90,100,108,255),width=2*S)
                d.text((q*S/2,h*S/2),w,font=f,fill=(255,255,255,255),anchor='mm');chips.append((c,x));x+=q+gap
            out.append((a,b,chips))
        return out
    def drawnotes(s,im,f):
        for a,b,chips in s.notes:
            if not a<=f<b+4:continue
            for i,(c,x) in enumerate(chips):
                k=min(1,max(0,(f-a-i*3+1)/7));k=1-(1-k)**3
                if f>=b:k=max(0,1-(f-b+1)/4)          # 별이 떠나면 0.13초 만에 사라짐
                if k<=0:continue
                q=c.copy();q.putalpha(q.getchannel('A').point(lambda z:int(z*k)))
                im.alpha_composite(q,(int(x*S),int((s.c['note_y']-s.y0-s.c.get('note_h',60)/2+(14*(1-k) if f<b else 0))*S)))
    def digits(s,im,f):
        t=s.t;h=s.bh/2;d=s.m.dirn(f)
        for k,v,x,w in s.items:
            if k=='text':continue
            if k=='fixed':val=prev=float(v[:-1]);v=v[-1]   # 안 바뀌는 값(예: 도징량 19g)
            else:
                q=max(0,f-1);val,prev=(s.m.g(f),s.m.g(q)) if k=='main' else (s.m.sec(f),s.m.sec(q))
            up=1 if k!='sub' or s.m.Sec[-1]>=s.m.Sec[0] else -1    # 값과 초가 반대로 가면(분쇄도) 굴림 방향도 반대
            dot=DOT if k=='main' and s.c.get('div') else 0
            a,b,p=reel(val,d*up)
            iw,ih=int(w*S),int((s.bh-6)*S);cell=Image.new('RGBA',(iw,ih),t['boxtext'][:3]+(0,));dc=ImageDraw.Draw(cell);nx=(16+s.dw*2+dot)*S;H=ih
            for num,off in ((a,p*H),(b,(p-1)*H)): # 아래로 내려가고 위에서 나온다
                for i,ch in enumerate(f'{num:02d}'):dc.text(((16+s.dw*(i+.5)+dot*i)*S,H/2+off),ch,font=s.nf,fill=t['boxtext'],anchor='mm')
            sp=abs(val-prev)*H                       # 손가락이 빠를수록 세로로 번짐
            if sp>.05*H:
                n=max(1,int(min(sp*.35,H*.22)));arr=np.asarray(cell).astype('float32');al=arr[...,3];acc=sum(np.roll(al,j-n//2,0) for j in range(0,n,2))/len(range(0,n,2));arr[...,3]=acc;cell=Image.fromarray(arr.astype('uint8'),'RGBA')
            if dot:q=16+s.dw+dot/2;y=H/2/S+t['nsize']/2-3;ImageDraw.Draw(cell).ellipse([(q-3.5)*S,(y-7)*S,(q+3.5)*S,y*S],fill=t['boxtext'])
            if t.get('unit'):ImageDraw.Draw(cell).text((nx+4*S,H/2+nudge(t,H)),v,font=s.uf,fill=t['boxtext'],anchor='lm')
            else:ImageDraw.Draw(cell).text((nx+4*S,H/2),v,font=s.uf,fill=t['boxtext'],anchor='lm')
            if t.get('glow'):
                g=cell.filter(ImageFilter.GaussianBlur(5*S));im.alpha_composite(g,(int(x*S),int((s.cy-h+3)*S)))
            im.alpha_composite(cell,(int(x*S),int((s.cy-h+3)*S)))
            if t.get('reel') or t.get('glow') is None and not t.get('edge'):
                k_=150 if t.get('reel') else 38;yy=np.abs(np.linspace(-1,1,ih));sh=np.zeros((ih,iw,4),'uint8');sh[...,3]=(np.clip((yy-.35)/.65,0,1)**2*k_)[:,None]
                sh=Image.fromarray(sh,'RGBA');m=Image.new('L',sh.size,0);ImageDraw.Draw(m).rounded_rectangle([0,0,iw-1,ih-1],t['r']*S,fill=255);sh.putalpha(ImageChops.multiply(sh.getchannel('A'),m));im.alpha_composite(sh,(int(x*S),int((s.cy-h+3)*S)))
    def intro(s,im,f):
        """첫 대사 뒤에 스르르 나타남: 숫자 줄(0.9초) -> 말판이 왼쪽부터 번지듯(1.1초) -> 별(0.7초). 돌려주는 값: 그림, 별의 진하기"""
        a=s.c.get('appear_frame',0);e=lambda q,n:smooth(min(1,max(0,(f-a-q+1)/n)))
        if not a or f>=a+60:return im,1
        k1,k2,k3=e(0,27),e(14,33),e(36,21);sp=int((s.c['row_y']+s.c.get('box_h',74)/2+3-s.y0)*S)
        arr=np.asarray(im).astype('float32');x=np.arange(W*S)/S
        arr[:sp,:,3]*=k1;arr[sp:,:,3]*=np.clip((k2*(W+260)-x)/260,0,1)[None]
        im=Image.fromarray(arr.astype('uint8'),'RGBA')
        return im,k3
    def frame(s,f):
        im=s.base.copy();s.digits(im,f);s.drawnotes(im,f);im,ks=s.intro(im,f);ty=s.c['track_y']-s.y0;gl,bd=s.star;n=gl.size[0]
        tt=f/FPS;x=s.m.x[f];v=s.m.x[f]-s.m.x[max(0,f-1)]
        for j in range(5,0,-1): # 지나온 자리에 빛 꼬리
            q=s.m.x[max(0,f-j)]
            if abs(q-x)>2 and ks==1:
                g=gl.copy();g.putalpha(g.getchannel('A').point(lambda z:int(z*(.42-.07*j))));im.alpha_composite(g,(int(q*S-n/2),int(ty*S-n/2)))
        pu=.8+.2*math.sin(tt*2*math.pi*1.1)
        g=gl.copy();g.putalpha(g.getchannel('A').point(lambda z:int(min(255,z*(pu+min(.2,abs(v)/60))))));p=(int(round(x*S-n/2)),int(ty*S-n/2))
        if ks<1:g,bd=[(lambda q:(q.putalpha(q.getchannel('A').point(lambda z:int(z*ks))),q)[1])(q.copy()) for q in (g,bd)]
        if ks>0:im.alpha_composite(g,p);im.alpha_composite(bd,p)
        im=im if s.out==S else im.resize((W*s.out,s.H*s.out),Image.LANCZOS)
        return im
def nudge(t,H):return 0
if __name__=='__main__':
    c=json.load(open(sys.argv[2]))
    if sys.argv[1]=='log':
        m=Motion(c)
        for f in range(len(m.x)):print(f,round(f/FPS,2),round(m.x[f],1),round(m.g(f),2),m.sec(f) and round(m.sec(f),2))
    elif sys.argv[1]=='still':Hud(c,sys.argv[3]).frame(int(float(sys.argv[4])*FPS)).save(sys.argv[5])
    else:
        h=Hud(c,sys.argv[3],int(sys.argv[6]) if len(sys.argv)>6 else 1)
        for f in range(int(sys.argv[4]),int(sys.argv[5])):sys.stdout.buffer.write(h.frame(min(f,len(h.m.x)-1)).tobytes())
