# 손끝 위치를 매 프레임 추적 -> finger.json {frame:[x,y]}
import subprocess,numpy as np,json
P='작업/00_프록시/바탕_1080x1920.mp4'; Y0,H=1040,270; W=1080
out={}
for a,b in [(4.7,7.6),(16.4,19.2),(25.2,30.4),(39.7,43.1)]:
    f0=round(a*30)
    p=subprocess.run(['ffmpeg','-v','error','-ss',str(f0/30-0.001),'-i',P,'-frames:v',str(round((b-a)*30)),'-vf',f'crop={W}:{H}:0:{Y0}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    A=np.frombuffer(p,np.uint8).reshape(-1,H,W,3).astype(int)
    for i,f in enumerate(A):
        r,g,b_=f[...,0],f[...,1],f[...,2]
        m=(r>125)&(r-g>35)&(r-b_>30)
        rows=np.where(m.sum(1)>=14)[0]
        if len(rows)==0: continue
        y=rows[0]; xs=np.where(m[y:y+10].any(0))[0]
        out[f0+i]=[int(np.median(xs)),int(y+Y0)]
json.dump(out,open('작업/03_그래픽/finger.json','w'))
for k in list(out)[::5]: print(round(k/30,2),out[k],end=' | ')
