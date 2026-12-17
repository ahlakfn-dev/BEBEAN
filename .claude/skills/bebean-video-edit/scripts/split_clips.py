# 캡컷용 컷 조각: 편집본(자막 없는 그래픽 버전)을 cuts.json의 컷마다 프레임 단위로 정확히 자른다
# 사용: split_clips.py 자막없는.mp4 cuts.json 출력폴더
# (ffmpeg segment 방식은 키프레임 때문에 조각 경계가 밀려서 쓰지 않는다 — 1편에서 181개로 어긋났음)
import sys,json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
V,C,OUT=sys.argv[1:4]; os.makedirs(OUT,exist_ok=True)
cuts=json.load(open(C)); jobs=[];acc=0
for i,(a,b) in enumerate(cuts,1):
    n=round((b-a)*30); jobs.append((acc/30,n,i)); acc+=n
def run(j):
    s,n,i=j
    subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{s:.5f}","-i",V,"-frames:v",str(n),"-t",f"{n/30:.5f}",
        "-c:v","libx264","-preset","fast","-crf","18","-c:a","aac","-b:a","192k",f"{OUT}/컷{i:03d}.mp4"],check=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(run,jobs))
print(len(jobs),"조각 →",OUT)
