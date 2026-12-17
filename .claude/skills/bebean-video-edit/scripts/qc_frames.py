# 렌더본 검사: 2초마다 한 장 모음 그림(60장씩) + 1초 간격으로 '거의 멈춘 화면' 구간 길이
# 사용: qc_frames.py 영상.mp4 출력폴더 [이름앞부분]
import sys,os,glob,subprocess,tempfile,numpy as np
from PIL import Image,ImageDraw,ImageFont
V,OUT=sys.argv[1],sys.argv[2]; P=sys.argv[3] if len(sys.argv)>3 else "검사_2초모음"
os.makedirs(OUT,exist_ok=True); T=tempfile.mkdtemp()
subprocess.run(["ffmpeg","-v","error","-i",V,"-vf","fps=1/2,scale=384:216",f"{T}/f%04d.jpg"],check=True)
subprocess.run(["ffmpeg","-v","error","-i",V,"-vf","fps=1,scale=192:108,format=gray",f"{T}/g%04d.png"],check=True)
f=ImageFont.truetype('/usr/local/share/fonts/pretendard/Pretendard-Bold.otf',18)
fs=sorted(glob.glob(f'{T}/f*.jpg'))
for k in range(0,len(fs),60):
    S=Image.new('RGB',(6*384,10*216))
    for i,p in enumerate(fs[k:k+60]):
        im=Image.open(p); t=(k+i)*2; d=ImageDraw.Draw(im); d.rectangle((0,0,64,22),fill=(255,230,0)); d.text((4,1),f"{t//60}:{t%60:02d}",font=f,fill=(0,0,0)); S.paste(im,((i%6)*384,(i//6)*216))
    S.save(f'{OUT}/{P}_{k//60+1}.jpg',quality=80)
# 자막 줄(아래 15%)은 빼고 비교: 자막만 바뀌고 그림은 그대로인 구간을 잡기 위해
g=[np.asarray(Image.open(p),dtype=np.int16)[:90] for p in sorted(glob.glob(f'{T}/g*.png'))]
run=0;runs=[]
for i in range(1,len(g)):
    if np.abs(g[i]-g[i-1]).mean()<0.4: run+=1
    else:
        if run>=5: runs.append((i-1-run,run))
        run=0
print(f"모음 그림 {len(fs)}장 → {OUT}")
print("5초 이상 거의 멈춘 구간 (시작 초, 길이 초):",runs)
print("최장",max([r for _,r in runs],default=0),"초 (기준: 8초 넘으면 안 됨)")
