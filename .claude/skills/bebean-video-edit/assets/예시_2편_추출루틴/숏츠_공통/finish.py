# 조각 합치기 + 소리 붙이기 + 검사(프레임 수, 자막 규칙, 얼굴 겹침, 멈춘 그림, 번쩍 프레임, 2초 모음 그림)
import sys,glob,subprocess as sp
from engine import *
k=int(sys.argv[1]);ver={13:'v2_도입부확대효과음',1:'v2_끝말까지',5:'v2_저울그림',14:'v2_그림크게'}.get(k,'v1');s=Ep(k);out=R+f'완성/숏츠{s.no}_{s.name}_{ver}.mp4'
fs=sorted(glob.glob(S+f'sh/part/{k}_*.mp4'));open(s.D+'l.txt','w').write(''.join(f"file '{f}'\n" for f in fs))
if '검사만' not in sys.argv:
    assert not os.path.exists(out),'같은 이름이 이미 있음';sp.run(['ffmpeg','-v','error','-f','concat','-safe','0','-i',s.D+'l.txt','-i',s.D+'mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True)
pr=sp.run(['ffprobe','-v','error','-count_packets','-show_entries','stream=nb_read_packets,width,height,duration','-of','csv=p=0',out],capture_output=True,text=True).stdout.split()
p=sp.Popen(['ffmpeg','-v','error','-threads','2','-i',out,'-vf','scale=270:480:flags=area','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=-1)
Y=cv2.FaceDetectorYN.create(S+'yunet.onnx','',(540,960),.75);prev=None;still=0;mx=(0,0);df=[];hit=[];fc=0;tiles=[]
n=0
while True:
    b=p.stdout.read(270*480*3)
    if len(b)<270*480*3:break
    im=np.frombuffer(b,np.uint8).reshape(480,270,3);g=im.astype(np.int16)
    d=float(np.abs(g-prev).mean()) if prev is not None else 9;df.append(d);still=still+1 if d<.15 else 0;mx=max(mx,(still,n));prev=g
    if n%60==30:tiles.append((n,im))
    if n%15==0:
        q=cv2.resize(im,(540,960),interpolation=cv2.INTER_CUBIC);_,r=Y.detect(q)
        for f in (r if r is not None else []):
            x,y,w,h=f[:4];a=s.sub(n)
            if w<50:continue
            fc+=1
            if a is not None:
                bw=a.shape[1]/2;x0,x1,y0,y1=270-bw/2,270+bw/2,424,476
                if min(x+w,x1)>max(x,x0) and min(y+h,y1)>max(y,y0)+2:hit.append((round(n/30,1),round(s.T[n]/30,1),int(y+h)))
    n+=1
df=np.array(df);ct=[i for i in range(1,len(df)) if df[i]>10 and df[i]>3*max(1,np.median(np.r_[df[max(1,i-6):i],df[i+1:i+7]]))];fl=[(round(a/30,2),b-a) for a,b in zip(ct,ct[1:]) if b-a<=8]
bad=[t for a,b,t in s.C if b-a<25 or sum(.5 if ord(c)<128 else 1 for c in t)>22 or len(t.replace(' ',''))/((b-a)/30)>12 or t[-1] in '.,'];ov=sum(y[0]-x[1]<2 for x,y in zip(s.C,s.C[1:]))
W=Image.new('RGB',(12*186,(len(tiles)+11)//12*330))
for i,(m,im) in enumerate(tiles):q=Image.fromarray(im[...,::-1]).resize((183,325));ImageDraw.Draw(q).text((3,300),f'{m/30:.0f}',font=F(0,20),fill='yellow',stroke_width=2,stroke_fill='black');W.paste(q,(i%12*186,i//12*330))
W.save(S+f'sh/f{k}.jpg',quality=86)
print(f'{k:2d} {os.path.basename(out)} {n}장/{s.N} {pr} {os.path.getsize(out)/1e6:.0f}MB | 자막 {len(s.C)} 규칙어김 {len(bad)} {bad} 겹침 {ov} | 얼굴 {fc} 자막에 닿음 {len(hit)} {hit[:6]} | 멈춤 최장 {mx[0]/30:.1f}초 @{mx[1]/30:.1f} | 번쩍 {fl}')
