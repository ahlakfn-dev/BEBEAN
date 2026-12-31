import subprocess,numpy as np,cv2,sys,glob,json
S='/tmp/claude-0/s/788038168476/scratchpad/';cv2.setNumThreads(1)
f='/home/user/BEBEAN/완성/추출루틴_컷편집_v2_틈정리.mp4';A,B=float(sys.argv[1]),float(sys.argv[2])
W,H=960,540;D=cv2.FaceDetectorYN.create(S+'yunet.onnx','',(W,H),.8)
p=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-ss',str(A),'-t',str(B-A),'-i',f,'-vf','fps=5,scale=960:540','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE);R=[];i=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3:break
    a=np.frombuffer(b,np.uint8).reshape(H,W,3).copy();_,q=D.detect(a)
    if q is not None:
        v=max(q,key=lambda v:v[2]*v[3]);x,y,w,h=v[:4];e1,e2,n,m1,m2=v[4:14].reshape(5,2);ed=np.linalg.norm(e2-e1)
        yaw=float((n[0]-(e1[0]+e2[0])/2)/max(ed,1));roll=float(np.degrees(np.arctan2(e2[1]-e1[1],e2[0]-e1[0])));em=(e1+e2)/2;mm=(m1+m2)/2;pit=float((n[1]-em[1])/max(mm[1]-em[1],1))
        c=a[max(0,int(y)):int(y+h),max(0,int(x)):int(x+w)];sh=cv2.Laplacian(cv2.cvtColor(cv2.resize(c,(96,120)),cv2.COLOR_BGR2GRAY),cv2.CV_64F).var() if c.size else 0
        R.append([A+i/5,*map(float,(x,y,w,h)),yaw,roll,pit,float(ed/w),float(sh),float(v[14]),float(np.linalg.norm(m2-m1)/ed)])
    i+=1
json.dump(R,open(S+'ph/r_'+sys.argv[1]+'.json','w'));R=np.array(R);print(i,'장 중 얼굴',len(R));print(np.percentile(R[:,3],[5,25,50,75,95]).round());print(np.percentile(R[:,5],[5,25,50,75,95]).round(2),np.percentile(R[:,7],[5,25,50,75,95]).round(2),np.percentile(R[:,8],[5,25,50,75,95]).round(2))
fr=(abs(R[:,5])<.08)&(abs(R[:,6])<8);print('정면',fr.sum())
