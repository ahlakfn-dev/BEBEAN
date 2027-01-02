# 1부(사용자가 직접 자른 부분)의 화면 바뀌는 자리를 찾아 cuts_1부.json에 적는다
import subprocess,numpy as np,json,os,sys
from concurrent.futures import ThreadPoolExecutor
M='/home/user/BEBEAN/완성/추출루틴_컷편집_v2_틈정리.mp4';H=os.path.dirname(os.path.abspath(__file__))
def f(r):
    a,b=r;d=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-i',M,'-t',str(b-a),'-vf','scale=160:90','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True).stdout
    x=np.frombuffer(d,np.uint8).reshape(-1,90,160).astype(float);e=np.abs(np.diff(x,axis=0)).mean((1,2));o=[]
    for i in range(len(e)):
        w=np.r_[e[max(0,i-5):i],e[i+1:i+6]]
        if e[i]>2*np.median(w)+.8 and e[i]>=max(w)*1.3:o.append(round(a*30)+i+1)
    return o
with ThreadPoolExecutor(4) as p:R=sorted(set(sum(p.map(f,[(8,73),(124,137),(139,196),(200,231),(319,363),(374,401),(428,492),(511,544),(641,676),(703,728.6),(727,771),(769,816),(894,942),(964,1033),(1034,1060)]),[])))
json.dump(R,open(H+'/cuts_1부.json','w'));print([round(x/30,2) for x in R])
