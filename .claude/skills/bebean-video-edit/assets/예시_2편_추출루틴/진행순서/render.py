# render.py 시작 끝 파일 : 확대 v2 위에 진행순서와 제목. 왼쪽 카드는 진행순서 줄 아래로 46픽셀 내린다
import sys,subprocess,json,os
import numpy as np,cv2
sys.path.insert(0,'/home/user/BEBEAN/작업/05_확대')
import zooms as z,order
cv2.setNumThreads(1)
R=z.R;S='/tmp/claude-0/s/788038168476/scratchpad/';M=R+'완성/추출루틴_컷편집_v2_틈정리.mp4';O=R+'원본/1231.mp4'
F=[];n=0
for a,b in json.load(open(R+'작업/02_컷/cuts.json')):
    a,b=round(a*30),round(b*30);F.append((n,n+b-a,a));n+=b-a
W=z.build();SP=21859
def src(f):
    for a,b,o in F:
        if a<=f<b:return o+f-a,b
def rd(path,f,n,w,h):
    return subprocess.Popen(['ffmpeg','-v','error','-threads','2','-ss',f'{max(0,f/30-.004):.5f}','-i',path,'-frames:v',str(n),'-an','-f','rawvideo','-pix_fmt','yuv420p','-'],stdout=subprocess.PIPE,bufsize=1<<24)
def warp(p,win,w,h):
    H,V=p.shape;l,t,s=win;k=V*s/w;kh=H*s/h
    A=np.float32([[k,0,l*V+k/2-.5],[0,kh,t*H+kh/2-.5]])
    return cv2.warpAffine(p,A,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
def zoomf(buf,win):
    a=np.frombuffer(buf,np.uint8);y=a[:3840*2160].reshape(2160,3840);u=a[3840*2160:3840*2160*5//4].reshape(1080,1920);v=a[3840*2160*5//4:].reshape(1080,1920)
    return b''.join(x.tobytes() for x in(warp(y,win,1920,1080),warp(u,win,960,540),warp(v,win,960,540)))
def frames(x,y):
    m=rd(M,x,y-x,1920,1080);p=None;left=0;N=1920*1080*3//2;N4=N*4
    for f in range(x,y):
        b=m.stdout.read(N);assert len(b)==N,f
        if f in W:
            if left==0:
                if p:p.stdout.close();p.wait()
                o,e=src(f);g=f
                while g<min(e,y) and g in W:g+=1
                left=g-f;p=rd(O,o,left,3840,2160)
            q=p.stdout.read(N4);assert len(q)==N4,('4k',f);left-=1
            yield f,b,zoomf(q,W[f])
        else:yield f,b,None
if __name__=='__main__':
    x,y,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    d=S+f'tk_{x}';os.makedirs(d,exist_ok=True)
    for f in range(x,y):
        l=f'{d}/{f-x:05d}.png'
        if not os.path.lexists(l):os.symlink(os.path.realpath(S+(f'trk1/{f:05d}.png' if f<SP else f'trk2/{f-SP:05d}.png')),l)
    NS=bool(os.environ.get('NOSUB'))   # NOSUB=1 이면 자막 없이(캡컷 조각용)
    b=None if NS else subprocess.Popen(['python3',R+'작업/03_자막/burn.py',str(x),str(y)],stdout=subprocess.PIPE)
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1920x1080','-color_range','tv','-colorspace','bt709','-framerate','30','-i','-',*([] if NS else ['-f','rawvideo','-pix_fmt','rgba','-s','1920x84','-framerate','30','-i',f'/dev/fd/{b.stdout.fileno()}']),'-framerate','30','-i',d+'/%05d.png','-filter_complex',f"[0:v][{1 if NS else 2}:v]overlay=x='if(between(n+{x}\\,39780\\,40690)\\,1322\\,20)':y='if(between(n+{x}\\,39780\\,40690)\\,30\\,76)':eval=frame"+(",format=yuv420p[v]" if NS else "[b];[b][1:v]overlay=0:940,format=yuv420p[v]"),'-map','[v]','-frames:v',str(y-x),'-c:v','libx264','-preset','veryfast','-crf','20','-maxrate','3600k','-bufsize','7200k','-threads','2','-r','30','-video_track_timescale','15360','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE,pass_fds=() if NS else (b.stdout.fileno(),))
    for f,m,zz in frames(x,y):e.stdin.write(order.draw(zz or m,f))
    e.stdin.close();e.wait();print(x,y,'끝',flush=True)
