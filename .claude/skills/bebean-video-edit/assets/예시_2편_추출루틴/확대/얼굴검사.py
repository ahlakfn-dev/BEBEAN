# 확대한 뒤 얼굴이 그래픽 카드 밑에 들어가는지 0.5초마다 계산. 얼굴검사.py 나머지 몫
import sys,subprocess,numpy as np,cv2,zooms as z
S='/tmp/claude-0/s/788038168476/scratchpad/';k,m=int(sys.argv[1]),int(sys.argv[2]);W=z.build();D=cv2.FaceDetectorYN.create(S+'yunet.onnx','',(960,540),.5);tot=det=0;bad=[]
for n,a,b in z.G[k::m]:
    px=(1322,1900) if n in('vary','imp') else (37,460 if n=='dose' else 632);s=0 if n in('vary','imp') else 46;yb=(640 if n=='dose' else 862)+s
    r=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',str(a),'-t',str(b-a),'-i',z.R+'완성/추출루틴_컷편집_v2_틈정리.mp4','-vf','fps=2,scale=960:540','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    for i,f in enumerate(np.frombuffer(r,np.uint8).reshape(-1,540,960,3)):
        t=a+i/2;w=W.get(round(t*30))
        if not w:continue
        tot+=1;_,q=D.detect(f.copy())
        for v in (q if q is not None else []):
            x0,y0,x1,y1=[(v[0]/960-w[0])/w[2]*1920,(v[1]/540-w[1])/w[2]*1080,((v[0]+v[2])/960-w[0])/w[2]*1920,((v[1]+v[3])/540-w[1])/w[2]*1080]
            if y1<0 or x0>1920:continue
            det+=1
            if x0<px[1] and x1>px[0] and y0<yb and y1>45+s:bad.append((n,round(t,1),[int(c) for c in(x0,y0,x1,y1)],round(float(v[14]),2)))
print('검사',tot,'얼굴',det,'겹침',bad)
