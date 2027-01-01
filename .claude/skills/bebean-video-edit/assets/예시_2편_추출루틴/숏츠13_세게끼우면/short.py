# 세로 숏츠 만들기. 원본 4K에서 바로 잘라 쓴다. short.py still 초... / render 시작 끝 출력 / sound 출력
import sys,json,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
R='/home/user/BEBEAN/';S='/tmp/claude-0/s/788038168476/scratchpad/';D=S+'s13/';O=R+'원본/1231.mp4';cv2.setNumThreads(1)
# 쓸 구간: 가로 완성본 시각(초)
SEG=[(1220.6667,1224.1667),(1236.9667,1239.3667),(1241.1667,1242.4667),(1242.4667,1286.8667)]
SEG=[(round(a*30),round(b*30)) for a,b in SEG];T=[f for a,b in SEG for f in range(a,b)];N=len(T)
def new(t):  # 완성본 시각 -> 숏츠 시각
    n=0
    for a,b in SEG:
        if a<=t*30+.5<b+1:return (n+t*30-a)/30
        n+=b-a
    raise ValueError(t)
# 화면 자리: (시작, 끝, 종류, 왼쪽, 위, 높이 비율)  full=세로 꽉, split=위 1080x900
V=[(1220.6,1224.3,'full',.55,0,1),(1236.9,1239.37,'full',.60,0,1),(1239.37,1242.467,'full',.455,.18,.62),(1242.467,1244.3333,'full',.58,0,1),
   (1244.3333,1249.3667,'split',.43,.40,.48),(1249.3667,1281.9,'split',.37,0,.84),(1281.9,1285.7,'full',.44,.2,.7),(1285.7,1287,'full',.57,0,1)]
V=[(round(a*30),round(b*30),*r) for a,b,*r in V]
CUE='''1220.667|1222.3|자 포터필터를 장착할 때는
1222.37|1224.1|굉장히 조심스럽게 해 줘야 됩니다
1236.97|1237.8|자 이때 하지 말아야 될
1237.87|1238.7|행동이 있습니다
1238.77|1241.4333|그게 뭐냐면
1242.533|1244.367|이렇게 엄청 세게 하는 건데요
1244.433|1245.3|이 커피 퍽은
1245.367|1247.167|조금의 충격이라도 가해지면
1247.233|1249.4|안쪽에 크랙이 생깁니다
1249.467|1251.1|커피 퍽 내부에 균열이 생기게 되면
1251.167|1253.867|물길이 다 그 균열 속으로만
1253.933|1254.867|흘러 들어가게 돼요
1254.933|1256.633|그래서 커피 퍽이
1256.7|1259.367|골고루 물기를 흡수하지 못하고
1259.433|1260.533|골고루 추출되지 못하고
1260.6|1263.6|균열이 된 부분 일부만
1263.667|1265.3|추출이 벌어지게 됩니다
1265.367|1267.267|그것을 채널링이라고 합니다
1267.333|1268.25|그렇게 되면
1268.317|1269.933|커피의 아주 일부분은
1270|1271.4|극단적인 추출이 일어나서
1271.467|1273.4|쓴맛이 나타나게 되고요
1273.467|1275.1|전체적으로 추출이 되지 않았기 때문에
1275.167|1277.067|연한 맛이 표현이 됩니다
1277.133|1278.933|그러니까 채널링이 생기면
1279|1281.933|연하고 쓴 커피가 만들어지는 거죠
1282|1284.067|장착할 때는 반드시 이렇게
1284.133|1286.867|살포시 하셔야 됩니다'''
C=[(round(new(float(a))*30),round(new(float(b))*30),t) for a,b,t in (l.split('|') for l in CUE.split('\n'))]
F=ImageFont.truetype('/usr/local/share/fonts/pretendard/Pretendard-Bold.otf',56);SY=900  # 자막 가운데 높이
def sub(n):
    x=next((t for a,b,t in C if a<=n<b),None)
    if not x:return None
    w=ImageDraw.Draw(Image.new('L',(1,1))).textlength(x,font=F);bw=int(max(560,w+96));assert bw<=980,(x,bw)
    im=Image.new('RGBA',(bw,104));d=ImageDraw.Draw(im);d.rounded_rectangle((0,0,bw-1,103),16,fill=(255,255,255,246),outline=(210,210,206,255),width=2);d.rectangle((22,30,29,74),fill=(17,17,17,255));d.text((bw//2+8,52),x,font=F,fill=(17,17,17,255),anchor='mm');return np.array(im)
L=[];n=0
for a,b in json.load(open(R+'작업/02_컷/cuts.json')):
    a,b=round(a*30),round(b*30);L.append((n,n+b-a,a));n+=b-a
def src(f):return next(o+f-a for a,b,o in L if a<=f<b)
def view(f):return next(v for v in V if v[0]<=f<v[1])
def frames(ns):
    i=0
    while i<len(ns):
        j=i+1
        while j<len(ns) and src(T[ns[j]])==src(T[ns[j-1]])+1:j+=1
        o=src(T[ns[i]]);p=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-ss',f'{max(0,o/30-.004):.5f}','-i',O,'-frames:v',str(j-i),'-an','-vf','scale=in_color_matrix=bt709:in_range=tv,format=bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE)
        for k in range(i,j):yield ns[k],np.frombuffer(p.stdout.read(3840*2160*3),np.uint8).reshape(2160,3840,3)
        p.stdout.close();p.wait();i=j
def comp(n,im):
    f=T[n];a,b,k,l,t,h=view(f);W,H=(1080,1920) if k=='full' else (1080,900)
    ph=h*2160;pw=ph*W/H;x=min(l*3840,3840-pw);y=min(t*2160,2160-ph);A=np.float32([[pw/W,0,x],[0,ph/H,y]])
    v=cv2.warpAffine(im,A,(W,H),flags=(cv2.INTER_LINEAR if pw>W*1.3 else cv2.INTER_CUBIC)|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    if pw>W*1.3:v=cv2.resize(im[int(y):int(y+ph),int(x):int(x+pw)],(W,H),interpolation=cv2.INTER_AREA)
    o=np.zeros((1920,1080,3),np.uint8);o[:H]=v
    if k=='split':o[900:]=cv2.imread(f'{D}pan/{f-37330:05d}.png');o[896:904]=20
    s=sub(n)
    if s is not None:
        h_,w_=s.shape[:2];x=540-w_//2;y=SY-h_//2;q=s[...,3:]/255.;o[y:y+h_,x:x+w_]=(o[y:y+h_,x:x+w_]*(1-q)+s[...,2::-1]*q).round()
    return o
if __name__=='__main__':
    m=sys.argv[1]
    if m=='info':print(N,N/30,len(C));[print(round(a/30,2),round(b/30,2),x,'짧음' if b-a<25 else '','빠름' if len(x.replace(' ',''))/((b-a)/30)>12 else '') for a,b,x in C];print('틈',[y[0]-x[1] for x,y in zip(C,C[1:])])
    if m=='still':
        for n,im in frames([round(float(x)*30) for x in sys.argv[2:]]):cv2.imwrite(f'{D}st_{n/30:05.2f}.png',comp(n,im))
    if m=='render':
        a,b,o=int(sys.argv[2]),min(N,int(sys.argv[3])),sys.argv[4];e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-framerate','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-threads','2','-video_track_timescale','15360','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],stdin=subprocess.PIPE)
        for n,im in frames(list(range(a,b))):e.stdin.write(comp(n,im).tobytes())
        e.stdin.close();e.wait()
    if m=='sound':
        import soundfile as sf,pyloudnorm as pl
        v,sr=sf.read(S+'full.wav',always_2d=True);q=sr//30;r=np.linspace(0,1,sr//100)[:,None];P=[]
        for a,b in SEG:
            x=v[a*q:b*q].copy();x[:len(r)]*=r;x[-len(r):]*=r[::-1];P.append(x)
        x=np.vstack(P);g=-14-pl.Meter(sr).integrated_loudness(x);print('키운 양 dB',round(g,2));sf.write(sys.argv[2],x*10**(g/20),sr,'FLOAT')
