# 바탕 1080p(4K 원본에서). base.py  — 이미 만든 조각은 다시 안 만든다
import json,subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
S='/tmp/claude-0/s/702362075120/scratchpad/';O='원본/';D=S+'b1080/';os.makedirs(D,exist_ok=True)
SRC={'11':O+'DJI_20270102105205_0011_D.MP4','13':O+'DJI_20270102111135_0013_D.MP4','14':O+'DJI_20270102114928_0014_D.MP4'}
C=json.load(open('작업/02_컷/cuts_확정_v2.json'));C=C;N=lambda c:f'{D}{c[0]}_{round(c[1]*30)}_{round(c[2]*30)}.mp4'
def enc(c):
    if os.path.exists(N(c)):return
    n=round((c[2]-c[1])*30)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{c[1]:.5f}','-i',SRC[c[0]],'-an','-vf','fps=30,scale=1920:1080:flags=area,format=yuv420p,setsar=1','-frames:v',str(n),'-c:v','libx264','-preset','veryfast','-crf','17','-threads','1','-video_track_timescale','15360',N(c)+'.t.mp4'],check=True,stdin=subprocess.DEVNULL);os.rename(N(c)+'.t.mp4',N(c))
with ThreadPoolExecutor(4) as e:list(e.map(enc,sorted({N(c):c for c in C}.values(),key=lambda c:c[1]-c[2])))
open(D+'l.txt','w').write(''.join(f"file '{N(c)}'\n" for c in C))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',D+'l.txt','-c','copy','작업/05_확대/바탕_1080p.mp4'],check=True)
print('끝')
