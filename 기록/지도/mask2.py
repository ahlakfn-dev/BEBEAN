# 밤리단길 지도용 가림판: 아파트 단지(지도 색으로 자동 구분) + 밤리단길 일대(도로 기준 다각형)
import math,numpy as np,pickle
from PIL import Image,ImageDraw,ImageFilter
import tiles as T
Z=16; C=(37.6690,126.7800)      # 가림판 중심
TW,TH=22,16                     # 타일 수
cx,cy=T.ll2xy(C[0],C[1],Z); tx0=int(cx)-TW//2; ty0=int(cy)-TH//2
im=Image.new('RGB',(TW*256,TH*256))
for i in range(TW):
    for j in range(TH): im.paste(T.tile(Z,tx0+i,ty0+j),(i*256,j*256))
im.save('z16.png'); a=np.asarray(im).astype(np.int16)
near=lambda c,t:(np.abs(a-np.array(c)).max(2)<=t)
res=near((224,223,223),3); bld=near((217,208,201),5)
blur=lambda m,r:np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.BoxBlur(r))).astype(np.float32)/255
R=blur(res,40)
apt=(R>0.16)            # 주거 용지(아파트 단지)로 칠해진 곳. 이 지도에서 저층 주택가는 주거 용지 색이 없음
apt=blur(apt,14)>0.5; apt=blur(apt,5)
np.save('apt.npy',apt.astype(np.float32)); 
pickle.dump((Z,tx0*256,ty0*256,im.size),open('geo.pkl','wb'))
ov=np.asarray(im).astype(np.float32); ov=ov*(1-apt[:,:,None]*0.6)+np.array([255,140,0])*apt[:,:,None]*0.6
Image.fromarray(ov.astype(np.uint8)).resize((TW*256//3,TH*256//3)).save('apt_check.jpg')
print(im.size, apt.mean())
