import glob,subprocess,numpy as np,soundfile as sf
from concurrent.futures import ThreadPoolExecutor
R='/home/user/BEBEAN/';F=[]
def fr(f,t):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',f'{t:.4f}','-i',f,'-frames:v','1','-vf','crop=1920:920:0:0,scale=192:92','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout,np.uint8).astype(float)
J=[]
for k in(1,2):
    n=0
    for c in sorted(glob.glob(f'컷조각_{k}부/*.mp4')):
        m=int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',c],capture_output=True,text=True).stdout.strip(', \n'));J.append((c,k,n,m));n+=m
    print(k,'부 프레임',n)
def ck(j):
    c,k,n,m=j;f=f'{R}완성/추출루틴_최종_{k}부.mp4';return max(np.abs(fr(c,max(0,p/30-.004))-fr(f,max(0,(n+p)/30-.004))).mean() for p in(0,m-1))
with ThreadPoolExecutor(4) as x:d=list(x.map(ck,J))
print('조각 첫·끝 장면이 최종본과 다른 정도(0~255) 최대',round(max(d),2),'3 넘는 조각',sum(v>3 for v in d))
for k,(a,b) in enumerate([(0,21859),(21859,43809)],1):
    v,_=sf.read(f'소리와자막/{k}부_목소리.wav',dtype='float32');e,_=sf.read(f'소리와자막/{k}부_효과음.wav',dtype='float32');m,_=sf.read(R+'작업/07_효과음/섞은소리.wav',start=a*1600,stop=b*1600,dtype='float32');q=np.abs(v+e-m).max(1);print(k,'부 목소리+효과음 = 최종 소리: 다른 시간 초',round((q>.001).sum()/48000,2),len(v)==len(m))
