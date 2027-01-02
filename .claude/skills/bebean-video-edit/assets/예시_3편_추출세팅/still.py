# 완성본과 똑같은 합성을 한 장씩 미리보기 (바탕은 v1): still.py 나올그림 시각...
import sys,subprocess
import numpy as np
from PIL import Image
R='/home/user/BEBEAN/';sys.path[:0]=[R+'작업/05_확대',R+'작업/06_진행순서']
import zooms as z,order
try:from burn import C,strip
except Exception:C=[]
S='/tmp/claude-0/s/702362075120/scratchpad/';W=z.build();side=dict(l.split() for l in open(R+'작업/03_그래픽/자리.txt'));o=[]
for t in map(float,sys.argv[2:]):
    f=round(t*30);b=subprocess.run(['ffmpeg','-v','error','-ss',f'{max(0,f/30-.004):.4f}','-i',R+'작업/05_확대/바탕_1080p.mp4','-frames:v','1','-vf','scale=1920:1080','-f','rawvideo','-pix_fmt','yuv420p','-'],capture_output=True).stdout
    if f in W:
        import cv2;a=np.frombuffer(b,np.uint8).reshape(1620,1920);im=cv2.cvtColor(a,cv2.COLOR_YUV2BGR_I420);l,tt,w=W[f];im=cv2.resize(im[int(tt*1080):int((tt+w)*1080),int(l*1920):int((l+w)*1920)],(1920,1080));b=cv2.cvtColor(im,cv2.COLOR_BGR2YUV_I420).tobytes()
    b=order.draw(b,f);p=subprocess.run(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','yuv420p','-s','1920x1080','-i','-','-f','rawvideo','-pix_fmt','rgb24','-'],input=b,capture_output=True).stdout
    im=Image.frombytes('RGB',(1920,1080),p);c=Image.open(f'{S}trk/{f:05d}.png').convert('RGBA');x=20
    for n,a,e in z.G:
        if side[n]=='R' and a*30<=f<e*30:x=1345 if n=='num0' else 1260
    im.paste(c,(x,76),c)
    for a,e,s in C:
        if a<=f<e:q=strip(s);im.paste(q,(0,940),q)
    o.append(im.resize((960,540)))
g=Image.new('RGB',(1920,540*((len(o)+1)//2)))
for i,im in enumerate(o):g.paste(im,(i%2*960,i//2*540))
g.save(sys.argv[1],quality=85)
