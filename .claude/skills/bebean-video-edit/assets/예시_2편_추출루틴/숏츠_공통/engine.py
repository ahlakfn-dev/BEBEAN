# 세로 숏츠 공통 엔진. 편마다 specs.py의 SEG(쓸 구간) V(화면) P(그림) 를 읽는다. 시각은 모두 가로 완성본의 초.
import sys,json,subprocess,os,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
R='/home/user/BEBEAN/';S='/tmp/claude-0/s/788038168476/scratchpad/';O=R+'원본/1231.mp4';HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);cv2.setNumThreads(1)
from specs import E
L=[];n=0
for a,b in json.load(open(R+'작업/02_컷/cuts.json')):
    a,b=round(a*30),round(b*30);L.append((n,n+b-a,a));n+=b-a
CUTS=sorted({l[0] for l in L}|set(json.load(open(HERE+'/cuts_1부.json'))));F=lambda s,z=56:ImageFont.truetype('/usr/local/share/fonts/pretendard/Pretendard-Bold.otf',z);SY=900
def voice():
    import soundfile as sf
    if not hasattr(voice,'v'):voice.v,voice.sr=sf.read(S+'full.wav',always_2d=True,dtype='float32')
    return voice.v,voice.sr
def quiet(t,w=.1):  # 그 둘레에서 가장 조용한 프레임으로 옮긴다
    c=min(CUTS,key=lambda c:abs(c-t*30))  # 3프레임 안에 컷이 있으면 그 자리(앞뒤 장면이 한 프레임 번쩍이지 않게)
    if abs(c-t*30)<=3.5:return c,0
    v,sr=voice();fs=range(round((t-w)*30),round((t+w)*30)+1);h=int(.012*sr);e=[float((v[max(0,f*1600-h):f*1600+h]**2).mean()) for f in fs];i=min(range(len(e)),key=lambda i:(round(10*np.log10(e[i]+1e-9)/3),abs(fs[i]/30-t)));return fs[i],10*np.log10(e[i]+1e-9)
class Ep:
    def __init__(s,k):
        s.k=k;e=E[k];s.no=e.get('no',f'{k:02d}');s.name=e['name'];s.D=S+f'sh/{k}/';os.makedirs(s.D,exist_ok=True);s.SEG=[];s.q=[]
        for a,b in e['SEG']:
            fa,qa=quiet(a);fb,qb=quiet(b);s.SEG.append((fa,fb));s.q+=[(a,round(fa/30-a,2),round(qa)),(b,round(fb/30-b,2),round(qb))]
        s.T=[f for a,b in s.SEG for f in range(a,b)];s.N=len(s.T);s.P=e.get('P',[])
        # 화면: 컷 바뀌는 자리가 0.5초 안에 있으면 거기 맞춘다
        sn=lambda f:min([c for c in CUTS if abs(c-f)<=15] or [f],key=lambda c:abs(c-f));V=[]
        for v in e['V']:V.append([sn(round(v[0]*30)),sn(round(v[1]*30))]+list(v[2:]))
        for x,y in zip(V,V[1:]):
            if abs(x[1]-y[0])<=20:x[1]=y[0]
        for q in s.P:  # 그림이 바뀌는 자리도 화면 컷에 맞춘다
            for z in 'ab':q[z]=sn(round(q[z]*30))/30
        FJ={round(float(a)*30):b for a,b in json.load(open(S+f'm/f{k}.json')).items()};s.V=[];s.warn=[]
        for v in V:
            a,b,kind=v[:3]
            if v[3]!='f':s.V.append(v);continue
            h=v[5] if len(v)>5 and v[5] else dict(full=1,split=.84,duo=.84)[kind];W=h*2160*(1080/1920 if kind=='full' else 1080/900)/3840
            off={'full':.16,'split':.22,'duo':.22}[kind]*W;cs=[a]+[c for c in CUTS if a<c<b]+[b];G=[]
            for c,d in zip(cs,cs[1:]):
                fb=[z for t,z in FJ.items() if c-3<=t<=d+3];G.append([c,d,fb])
            H=[];cur=None
            def ok(fb):
                if not fb:return True
                x0=min(z[0] for z in fb)-.02;x1=max(z[2] for z in fb)+.025;m=(x0+x1)/2-off;l=min(max(m-W/2,0),1-W);return x0>=l and x1<=l+W and (max((z[0]+z[2])/2 for z in fb)-min((z[0]+z[2])/2 for z in fb))<.3*W
            for c,d,fb in G:
                if cur and ok(cur[2]+fb) :cur[1]=d;cur[2]=cur[2]+fb
                else:
                    cur=[c,d,list(fb)];H.append(cur)
            for c,d,fb in H:
                if fb:m=(min(z[0] for z in fb)+max(z[2] for z in fb))/2+.002-off;y=max(z[3] for z in fb)
                else:m=(s.V[-1][3] if s.V else .6);y=0;s.warn.append(f'얼굴 못 찾음 {c/30:.1f}-{d/30:.1f}')
                yc=h/2;hh=h
                if fb and not ok(fb):  # 한 장면 안에서 얼굴이 많이 움직이면 천천히 따라간다
                    K=[(t,(z[0]+z[2])/2+.002-off) for t,z in sorted(FJ.items()) if z and c-3<=t<=d+3];T=np.arange(c,d+15,3);X=np.interp(T,[a for a,_ in K],[b for _,b in K]);w=np.hanning(17);X=np.convolve(np.pad(X,8,mode='edge'),w/w.sum(),'valid');m=[T.tolist(),X.tolist()];s.warn.append(f'따라가기 {c/30:.1f}-{d/30:.1f} {min(X):.2f}~{max(X):.2f}')
                if fb and kind=='full':
                    y=float(np.percentile([z[3] for z in fb],85));t0=min(z[1] for z in fb)
                    if y>.43:
                        hh=.86;yc=min(1-hh/2,y-.425*hh+hh/2)
                        if yc-hh/2>t0-.07:s.warn.append(f'머리 잘릴 수 있음 {c/30:.1f}-{d/30:.1f} 얼굴 {t0:.2f}~{y:.2f}')
                if kind!='full' and y>.92*h:s.warn.append(f'얼굴 낮음 {c/30:.1f}-{d/30:.1f} {y:.2f}')
                s.V.append([c,d,kind,m,yc,hh]+list(v[6:] if kind=='duo' else v[6:]))
        for t0,t1,y,h in e.get('RAMP',[]):  # 얼굴이 카메라로 다가올 때 자막에 안 닿게 천천히 올린다
            for v in s.V:
                if v[0]<=t0*30<v[1]:v[4]=[[t0*30,t1*30],[v[4],y]];v[5]=[[t0*30,t1*30],[v[5],h]]
        q=[l.rstrip('\n').split('|') for l in open(R+'작업/03_자막/cues_final.txt') if '|' in l]
        if k in(13,):q=[l.split('|') for l in e['CUE'].split('\n')]
        for o in e.get('SUB',[]):
            q=[c for c in q if not(o[0]-.3<float(c[0])<o[1]-.3)]+[[str(a),str(b),t] for a,b,t in o[2]];q.sort(key=lambda c:float(c[0]))
        s.C=[];n=0
        for a,b in s.SEG:
            for x,y,t in q:
                x,y=round(float(x)*30),round(float(y)*30);p,r=max(x,a),min(y,b)
                if r-p>.5*(y-x):s.C.append([n+p-a,n+r-a,t.strip()])
            n+=b-a
        for x,y in zip(s.C,s.C[1:]+[[s.N+2,0,'']]):
            g=y[0]-x[1]
            if g<32:x[1]=y[0]-2
            elif x[1]-x[0]<25:x[1]=min(x[0]+26,y[0]-2)
    def map(s,t):  # 완성본 시각 -> 숏츠 프레임(여러 번 나오면 모두)
        n=0;o=[];f=round(t*30)
        for a,b in s.SEG:
            if a<=f<b:o.append(n+f-a)
            n+=b-a
        return o
    def view(s,f):return next((v for v in s.V if v[0]<=f<v[1]),None) or min(s.V,key=lambda v:min(abs(v[0]-f),abs(v[1]-f)))
    def pane(s,f):
        t=f/30;i=next((i for i,p in enumerate(s.P) if p['a']-.02<=t<p['b']-.001),None)
        return i if i is not None else min(range(len(s.P)),key=lambda i:min(abs(s.P[i]['a']-t),abs(s.P[i]['b']-t)))
    def panes(s,ns):
        J=[];last=None;fn=[]
        for p in s.P:p['f']=0
        prev=None
        for n in range(s.N):  # 그림이 새로 나타나는 곳만 스르르
            sp=s.view(s.T[n])[2]=='split'
            if sp and not prev:s.P[s.pane(s.T[n])]['f']=1;fn.append(n)
            prev=sp
        for n in ns:
            if s.view(s.T[n])[2]=='split':J.append([s.pane(s.T[n]),s.T[n]/30,n])
        s.first=fn;json.dump(dict(P=s.P,F=J),open(s.D+f'j{ns[0]}.json','w'));
        if J:subprocess.run(['node',HERE+'/shot.js',s.D+f'j{ns[0]}.json',s.D+'pan'],check=True)
    def sub(s,n):
        i=next((i for i,(a,b,t) in enumerate(s.C) if a<=n<b),None)
        if i is None:return None
        if i not in s.__dict__.setdefault('sc',{}):
            x=s.C[i][2];z=56;d=ImageDraw.Draw(Image.new('L',(1,1)))
            while d.textlength(x,font=F(0,z))+96>1010:z-=1
            assert z>=48,(x,z);w=d.textlength(x,font=F(0,z));bw=int(max(560,w+96));im=Image.new('RGBA',(bw,104));d=ImageDraw.Draw(im);d.rounded_rectangle((0,0,bw-1,103),16,fill=(255,255,255,246),outline=(210,210,206,255),width=2);d.rectangle((22,30,29,74),fill=(17,17,17,255));d.text((bw//2+8,52),x,font=F(0,z),fill=(17,17,17,255),anchor='mm');s.sc[i]=np.array(im)
        return s.sc[i]
    def crop(s,im,cx,cy,h,W,H):
        ph=h*2160;pw=ph*W/H
        if pw>3840:pw=3840;ph=pw*H/W
        x=min(max(cx*3840-pw/2,0),3840-pw);y=min(max(cy*2160-ph/2,0),2160-ph)
        if pw>W*1.3:return cv2.resize(im[int(y):int(y+ph),int(x):int(x+pw)],(W,H),interpolation=cv2.INTER_AREA)
        return cv2.warpAffine(im,np.float32([[pw/W,0,x],[0,ph/H,y]]),(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    def comp(s,n,im):
        v=s.view(s.T[n]);k=v[2]
        v=[float(np.interp(s.T[n],*x)) if isinstance(x,list) else x for x in v]
        if k=='full':o=s.crop(im,*v[3:6],1080,1920).copy()
        else:
            o=np.zeros((1920,1080,3),np.uint8);o[:900]=s.crop(im,*v[3:6],1080,900)
            o[900:]=cv2.imread(s.D+f'pan/{n}.jpg') if k=='split' else s.crop(im,*v[6:9],1080,1020);o[896:904]=20
        if s.k==5 and k=='split':  # 촬영 화면의 저울 숫자를 펴서 그림 저울에 얹는다(숫자를 지어내지 않게)
            A=cv2.getAffineTransform(np.float32([[1862.5,1275],[2044.5,1195],[1877.5,1317]]),np.float32([[0,0],[430,0],[0,91]]));z=cv2.warpAffine(im,A,(430,91),flags=cv2.INTER_CUBIC)[...,0].astype(float)
            m=np.clip((z-165)/60,0,1)[...,None]*min(1,(n-s.first[0])/10);r=o[1540:1631,97:527];r[:]=(r*(1-m)+np.array([255,227,143.])*m).round()
        q=s.sub(n)
        if q is not None:
            h,w=q.shape[:2];x=540-w//2;y=SY-h//2;a=q[...,3:]/255.;o[y:y+h,x:x+w]=(o[y:y+h,x:x+w]*(1-a)+q[...,2::-1]*a).round()
        return o
def src(f):return next(o+f-a for a,b,o in L if a<=f<b)
def frames(s,ns):
    i=0
    while i<len(ns):
        j=i+1
        while j<len(ns) and src(s.T[ns[j]])==src(s.T[ns[j-1]])+1:j+=1
        o=src(s.T[ns[i]]);p=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-ss',f'{max(0,o/30-.004):.5f}','-i',O,'-frames:v',str(j-i),'-an','-vf','scale=in_color_matrix=bt709:in_range=tv,format=bgr24','-f','rawvideo','-'],stdout=-1)
        for k in range(i,j):yield ns[k],np.frombuffer(p.stdout.read(3840*2160*3),np.uint8).reshape(2160,3840,3)
        p.stdout.close();p.wait();i=j
def sheet(s,out,ns,c=9):
    from PIL import Image as I
    fs=F(0,26);W=I.new('RGB',(c*260,(len(ns)+c-1)//c*466),'black')
    for i,(n,im) in enumerate(frames(s,ns)):
        q=I.fromarray(s.comp(n,im)[...,::-1]).resize((256,455));d=ImageDraw.Draw(q);d.text((4,424),f'{n/30:.1f} | {s.T[n]/30:.1f}',font=F(0,22),fill='yellow',stroke_width=3,stroke_fill='black');W.paste(q,(i%c*260,i//c*466))
    W.save(out,quality=88)
if __name__=='__main__':
    m=sys.argv[1]
    for k in map(int,sys.argv[2].split(',')):
        s=Ep(k)
        if m=='info':
            print(f'== {k} {s.name} {s.N/30:.1f}초 자막 {len(s.C)}',s.warn);print('  자른 자리(요청,옮김,dB)',s.q)
            for a,b,t in s.C:
                l=sum(.5 if ord(c)<128 else 1 for c in t);r=len(t.replace(' ',''))/((b-a)/30)
                if b-a<25 or l>22 or r>12 or t[-1] in '.,':print('  자막 문제',round(a/30,1),t,b-a,l,round(r,1))
            for (x,y) in zip(s.V,s.V[1:]):
                if x[1]<y[0] and any(x[1]<=f<y[0] for f in s.T):print('  화면 빈 곳',x[1]/30,y[0]/30)
        if m=='sheet':
            st=sorted({n for v in s.V for n in s.map(v[0]/30+.3)+s.map((v[0]+v[1])/60)+s.map(v[1]/30-.3)})
            # 너무 붙은 것은 빼고, 4초 넘게 빈 곳은 채운다
            q=[]
            for n in st+[s.N-2]:
                while q and n-q[-1]>100:q.append(q[-1]+75)
                if not q or n-q[-1]>=22:q.append(n)
            s.panes(q);sheet(s,S+f'sh/s{k}.jpg',q)
        if m=='render':
            a,b,o=int(sys.argv[3]),min(s.N,int(sys.argv[4])),sys.argv[5];ns=list(range(a,b));s.panes(ns)
            e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-framerate','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','fast','-crf','17','-threads','2','-video_track_timescale','15360','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],stdin=-1)
            for n,im in frames(s,ns):e.stdin.write(s.comp(n,im).tobytes())
            e.stdin.close();e.wait()
