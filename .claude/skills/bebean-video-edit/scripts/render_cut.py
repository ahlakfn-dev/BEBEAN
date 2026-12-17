# 컷 목록(cuts.json: [[시작,끝],...] 원본 초)으로 컷만 적용한 영상 만들기
# 사용: render_cut.py cuts.json 출력.mp4 [소스영상] [높이] [crf] [로고png]
import json,sys,os,subprocess,wave,numpy as np,tempfile,shutil
from concurrent.futures import ThreadPoolExecutor
cuts=json.load(open(sys.argv[1])); out=sys.argv[2]
src=sys.argv[3] if len(sys.argv)>3 else "작업/00_프록시/프록시_540p.mp4"
H=int(sys.argv[4]) if len(sys.argv)>4 else 540; W=H*16//9
crf=sys.argv[5] if len(sys.argv)>5 else "24"
logo=sys.argv[6] if len(sys.argv)>6 else None
FPS=30; q=lambda t:round(t*FPS)/FPS
segs=[(q(a),q(b)) for a,b in cuts]
tmp=tempfile.mkdtemp()
# 소리: 샘플 단위로 잘라 10ms 페이드
w=wave.open("작업/01_받아쓰기/음성_48k.wav"); sr=w.getframerate(); ch=w.getnchannels()
x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).reshape(-1,ch).astype(np.float32)
f=int(sr*0.010); ramp=np.linspace(0,1,f)[:,None]; parts=[]
for a,b in segs:
    n=round((b-a)*sr); s=round(a*sr); c=x[s:s+n].copy()
    if len(c)<n: c=np.vstack([c,np.zeros((n-len(c),ch),np.float32)])
    c[:f]*=ramp; c[-f:]*=ramp[::-1]; parts.append(c)
y=np.vstack(parts).astype(np.int16)
ww=wave.open(f"{tmp}/a.wav","wb"); ww.setnchannels(ch); ww.setsampwidth(2); ww.setframerate(sr); ww.writeframes(y.tobytes()); ww.close()
def enc(i):
    a,b=segs[i]; n=round((b-a)*FPS)
    z=1.0  # 확대 번갈아 쓰지 않음 (2026-12-16 요청)
    vf=f"scale={W}:{H}" if z==1 else f"scale={round(W*z/2)*2}:{round(H*z/2)*2},crop={W}:{H}:(iw-{W})*0.70:(ih-{H})*0.33"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{a:.5f}","-i",src,"-frames:v",str(n),"-an","-vf",vf+",setsar=1,fps=30",
        "-c:v","libx264","-preset","veryfast" if H<=540 else "medium","-crf",crf,"-pix_fmt","yuv420p","-threads","1" if H<=540 else "2",f"{tmp}/v{i:04d}.mp4"],check=True)
with ThreadPoolExecutor(4 if H<=540 else 2) as ex: list(ex.map(enc,range(len(segs))))
open(f"{tmp}/list.txt","w").write("".join(f"file 'v{i:04d}.mp4'\n" for i in range(len(segs))))
cmd=["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{tmp}/list.txt","-i",f"{tmp}/a.wav"]
if logo:
    lh=round(H*0.085)
    cmd+=["-i",logo,"-filter_complex",f"[2:v]scale=-1:{lh}[l];[0:v][l]overlay=W-w-{round(H*0.04)}:{round(H*0.04)}[v]","-map","[v]","-map","1:a",
          "-c:v","libx264","-preset","veryfast" if H<=540 else "medium","-crf",crf,"-pix_fmt","yuv420p"]
else: cmd+=["-map","0:v","-map","1:a","-c:v","copy"]
cmd+=["-c:a","aac","-b:a","192k","-movflags","+faststart",out]
subprocess.run(cmd,check=True); shutil.rmtree(tmp)
tot=sum(b-a for a,b in segs); print(f"{len(segs)}조각, {tot:.2f}초 ({int(tot//60)}분 {tot%60:.1f}초) -> {out}")
