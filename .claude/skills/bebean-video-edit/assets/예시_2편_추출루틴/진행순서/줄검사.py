# 진행순서 줄(x 36~1105, y 18~68)이 얼굴에 닿는 곳. 1초마다. 줄검사.py 시작초 끝초
import sys,subprocess,numpy as np,cv2
sys.path.insert(0,'/home/user/BEBEAN/작업/05_확대');import zooms as z,order
a,b=map(int,sys.argv[1:]);W=z.build();cv2.setNumThreads(1);D=cv2.FaceDetectorYN.create('/tmp/claude-0/s/788038168476/scratchpad/yunet.onnx','',(960,540),.6)
p=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-ss',str(a),'-t',str(b-a),'-i',z.R+'완성/추출루틴_컷편집_v2_틈정리.mp4','-an','-vf','fps=2:round=down,scale=960:540','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE);n=c=0;bad=[]
while len(q:=p.stdout.read(960*540*3))==960*540*3:
    f=np.frombuffer(q,np.uint8).reshape(540,960,3).copy();t=a+n/2;n+=1;w=W.get(round(t*30),(0,0,1));_,r=D.detect(f)
    for v in (r if r is not None else []):
        x0,x1=[(k/960-w[0])/w[2]*1920 for k in(v[0],v[0]+v[2])];y0,y1=[(k/540-w[1])/w[2]*1080 for k in(v[1],v[1]+v[3])]
        if y1<0 or x0>1920:continue
        c+=1
        o=order.now(round(t*30));e=o[1] if o else 0
        if x0<e and x1>36 and y0<68 and y1>18:bad.append((t,int(x0),int(y0),int(x1),int(y1),round(float(v[14]),2)))
print('장',n,'얼굴',c,'닿음',bad)
