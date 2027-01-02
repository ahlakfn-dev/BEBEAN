# render.py 시작프레임 끝프레임 나올파일  : 바탕(+4K 확대) → 진행순서·제목 → 그래픽 카드 → 자막.  NOSUB=1 이면 자막 없이
import sys,subprocess,json,os
import numpy as np,cv2
R='/home/user/BEBEAN/';sys.path[:0]=[R+'작업/05_확대',R+'작업/06_진행순서']
import zooms as z,order
cv2.setNumThreads(1);S='/tmp/claude-0/s/702362075120/scratchpad/';M=R+'작업/05_확대/바탕_1080p.mp4'
SRC={'11':'DJI_20270102105205_0011_D.MP4','13':'DJI_20270102111135_0013_D.MP4','14':'DJI_20270102114928_0014_D.MP4'}
C=json.load(open(R+'작업/02_컷/cuts_확정_v2.json'));W=z.build();side=dict(l.split() for l in open(R+'작업/03_그래픽/자리.txt'))
def rd(cmd):return subprocess.Popen(['ffmpeg','-nostdin','-v','error']+cmd+['-an','-f','rawvideo','-pix_fmt','yuv420p','-'],stdout=subprocess.PIPE,bufsize=1<<24)
def warp(p,win,w,h):
    H,V=p.shape;l,t,s=win;k=V*s/w;kh=H*s/h
    return cv2.warpAffine(p,np.float32([[k,0,l*V+k/2-.5],[0,kh,t*H+kh/2-.5]]),(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
def zoomf(buf,win):
    a=np.frombuffer(buf,np.uint8);n=3840*2160;y=a[:n].reshape(2160,3840);u=a[n:n*5//4].reshape(1080,1920);v=a[n*5//4:].reshape(1080,1920)
    return b''.join(x.tobytes() for x in(warp(y,win,1920,1080),warp(u,win,960,540),warp(v,win,960,540)))
def shift(c):
    # 조각 첫 장이 바탕에서 한 번 더 겹쳐 들어간 조각(29.97→30 맞춤)은 4K를 한 장 앞에서 뽑아야 같은 순간이 된다
    a=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',f'{C[c][1]:.5f}','-i',R+'원본/'+SRC[C[c][0]],'-vf','fps=30,scale=480:270:flags=area','-frames:v','2','-an','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
    return int(a[:129600]==a[129600:])
def frames(x,y):
    m=rd(['-threads','1','-ss',f'{max(0,x/30-.004):.5f}','-i',M,'-frames:v',str(y-x)]);N=1920*1080*3//2;p=None;left=0
    for f in range(x,y):
        b=m.stdout.read(N);assert len(b)==N,f
        if f in W:
            if left==0:
                if p:p.stdout.close();p.wait()
                c=max(i for i in range(len(C)) if z.CUT[i]<=f);g=f
                while g<min(z.CUT[c+1],y) and g in W:g+=1
                left=g-f;o=f-z.CUT[c];k=shift(c);dup=k and not o;k=0 if dup else k
                p=rd(['-threads','2','-ss',f'{C[c][1]:.5f}','-i',R+'원본/'+SRC[C[c][0]],'-vf',f'fps=30,trim=start_frame={o-k}:end_frame={o-k+left},setpts=PTS-STARTPTS','-frames:v',str(left)])
            if dup!=2:q=p.stdout.read(N*4)
            dup=2 if dup==1 else 0
            assert len(q)==N*4,('4k',f);left-=1;yield f,zoomf(q,W[f])
        else:yield f,b
if __name__=='__main__':
    x,y,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];NS=bool(os.environ.get('NOSUB'))
    d=S+f'tk_{x}';subprocess.run(['rm','-rf',d]);os.makedirs(d)
    for f in range(x,y):os.symlink(os.path.realpath(S+f'trk/{f:05d}.png'),f'{d}/{f-x:05d}.png')
    E='20'
    for n,a,b in z.G:
        if side[n]=='R':E=f"if(between(n+{x}\\,{round(a*30)}\\,{round(b*30)})\\,{1345 if n=='num0' else 1260}\\,{E})"
    b=None if NS else subprocess.Popen(['python3',R+'작업/06_진행순서/burn.py',str(x),str(y)],stdout=subprocess.PIPE)
    V=[] if NS else ['-f','rawvideo','-pix_fmt','rgba','-s','1920x84','-framerate','30','-i',f'/dev/fd/{b.stdout.fileno()}']
    fc=f"[0:v][1:v]overlay=x='{E}':y=76:eval=frame"+(",format=yuv420p[v]" if NS else "[b];[b][2:v]overlay=0:940,format=yuv420p[v]")
    BO=os.environ.get('BOTH');X=['-c:v','libx264','-preset','veryfast','-crf','20','-maxrate','4200k','-bufsize','8400k','-threads','2','-video_track_timescale','15360','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
    if BO:BO=f"{BO}/{x}.mp4";fc=fc.replace("[b];[b][2:v]",",format=yuv420p,split[b][n];[b][2:v]")
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1920x1080','-color_range','tv','-colorspace','bt709','-framerate','30','-i','-','-framerate','30','-i',d+'/%05d.png']+V+['-filter_complex',fc,'-map','[v]','-frames:v',str(y-x),'-c:v','libx264','-preset','veryfast','-crf','20','-maxrate','4200k','-bufsize','8400k','-threads','2','-video_track_timescale','15360','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out+'.t.mp4']+(['-map','[n]','-frames:v',str(y-x)]+X+[BO+'.t.mp4'] if BO else []),stdin=subprocess.PIPE,pass_fds=() if NS else (b.stdout.fileno(),))
    for f,q in frames(x,y):e.stdin.write(order.draw(q,f))
    e.stdin.close();assert e.wait()==0;os.rename(out+'.t.mp4',out);BO and os.rename(BO+'.t.mp4',BO);print(x,y,'끝',flush=True)
