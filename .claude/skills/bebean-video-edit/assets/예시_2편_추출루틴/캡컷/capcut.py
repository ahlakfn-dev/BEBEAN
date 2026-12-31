# 캡컷 자료: 부마다 컷 조각(자막·효과음 없음), 자막 srt, 효과음 트랙, 목소리 트랙. 사용: capcut.py 자막없는.mp4 목소리.wav 출력폴더
import sys,json,os,subprocess,wave
import numpy as np,soundfile as sf
from concurrent.futures import ThreadPoolExecutor
V,A,OUT=sys.argv[1:4];R='/home/user/BEBEAN/';SP,E=21859,43809;G=10**(-2.3/20);SR=48000   # G: 섞을 때 쓴 전체 크기(목소리와 효과음 비율 유지)
B={0,SP,E};n=0
for a,b in json.load(open(R+'작업/02_컷/cuts.json')):n+=round(b*30)-round(a*30);B.add(n)
B|={round(float(l)*30) for l in open(R+'작업/05_확대/화면바뀜.txt') if l.strip()};B=sorted(B)
v,_=sf.read(A,dtype='float32');v=v if v.ndim==2 else np.stack([v,v],1);v*=G
e,_=sf.read(R+'작업/07_효과음/효과음트랙.wav',dtype='float32')
def ts(x):
    ms=round(x*1000);h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000);return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'
Q=[l.split('|') for l in open(R+'작업/03_자막/cues_final.txt').read().strip().split('\n')];Q=[(float(a),float(b),t) for a,b,t in Q]
def srt(p,x,y):
    L=[(max(a,x)-x,min(b,y)-x,t) for a,b,t in Q if min(b,y)-max(a,x)>.1];open(p,'w').write('\n'.join(f'{i}\n{ts(a)} --> {ts(b)}\n{t}\n' for i,(a,b,t) in enumerate(L,1)));return len(L)
J=[]
for k,(x,y) in enumerate([(0,SP),(SP,E)],1):
    d=f'{OUT}/컷조각_{k}부';os.makedirs(d,exist_ok=True);os.makedirs(OUT+'/소리와자막',exist_ok=True)
    for i,(a,b) in enumerate([(p,q) for p,q in zip(B,B[1:]) if x<=p<y],1):J.append((a,b,f'{d}/{k}부_컷{i:03d}.mp4'))
    s=slice(x*1600,y*1600)
    sf.write(f'{OUT}/소리와자막/{k}부_효과음.wav',e[s],SR,subtype='PCM_16');sf.write(f'{OUT}/소리와자막/{k}부_목소리.wav',v[s],SR,subtype='PCM_16')
    print(k,'부 자막',srt(f'{OUT}/소리와자막/{k}부_자막.srt',x/30,y/30))
print('전체 자막',srt(OUT+'/소리와자막/전체_자막.srt',0,E/30))
def run(j):
    a,b,o=j;w=o+'.wav';sf.write(w,v[a*1600:b*1600],SR,subtype='PCM_16')
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{max(0,a/30-.004):.5f}','-i',V,'-i',w,'-map','0:v','-map','1:a','-frames:v',str(b-a),'-c:v','libx264','-preset','veryfast','-crf','20','-maxrate','3600k','-bufsize','7200k','-threads','2','-r','30','-c:a','aac','-b:a','192k','-movflags','+faststart',o],check=True);os.remove(w)
    m=int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',o],capture_output=True,text=True).stdout.strip().strip(','));return m-(b-a),(b-a)/30
with ThreadPoolExecutor(3) as x:r=list(x.map(run,J))
print(len(J),'조각, 프레임 수가 다른 조각',sum(d!=0 for d,_ in r),'가장 짧은/긴 조각 초',round(min(l for _,l in r),2),round(max(l for _,l in r),2),'합계 프레임',sum(b-a for a,b,_ in J))
