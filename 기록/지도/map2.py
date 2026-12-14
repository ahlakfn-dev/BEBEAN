# 지도 2: 일산 전체 → 밤리단길 (14.4초). 아파트 단지와 밤리단길 일대를 다른 색으로
import sys,math,pickle,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from mapgfx import *
DUR=float(sys.argv[2]) if len(sys.argv)>2 else 14.4144
Z,X0,Y0,SZ=pickle.load(open('geo.pkl','rb'))
blob=np.load('apt.npy')
apt=Layer(blob,Z,X0,Y0)
# 밤리단길 일대: 무궁화로(북)·경의로(동)·율천로(남)·일산로와 햇살로105번길(서)로 둘러싼 저층 주택가. 공식 경계가 없어 대략적인 범위
D0=(37.67267936591851,126.77943322753907,16.4)   # 아래 좌표를 잰 화면
PX=[(880,800),(1045,690),(1335,585),(1420,740),(1530,890),(1575,1010),(1390,955),(1200,1010),(1140,930),(1000,930),(940,870)]
LL=[T.unpx(x,y,*D0) for x,y in PX]
pm=Image.new('L',SZ,0); ImageDraw.Draw(pm).polygon([(T.ll2xy(a,b,Z)[0]*256-X0,T.ll2xy(a,b,Z)[1]*256-Y0) for a,b in LL],fill=255)
pm=np.asarray(pm.filter(ImageFilter.GaussianBlur(3))).astype(np.float32)/255
dist=Layer(pm*(1-blob),Z,X0,Y0)
DC=(sum(a for a,b in LL)/len(LL),sum(b for a,b in LL)/len(LL))
ALL=(37.668,126.772,13.2); MID=(DC[0],DC[1],14.9); WIDE=(DC[0]-0.001,DC[1]-0.004,14.15); CLOSE=(DC[0],DC[1],15.6)
COL_A=(255,196,92); COL_D=(255,105,80)
def camera(t):
    if t<3.0: return cam(ease((t-0.7)/2.1),ALL,MID)
    if t<5.0: return (MID[0],MID[1],MID[2]+0.05*(t-3.0)/2)
    if t<8.2:
        p=ease((t-5.0)/1.3); a=(MID[0],MID[1],MID[2]+0.05)
        z=a[2]+(WIDE[2]-a[2])*p-0.05*max(0,t-6.3)/1.9
        return (a[0]+(WIDE[0]-a[0])*p,a[1]+(WIDE[1]-a[1])*p,z)
    a=(WIDE[0],WIDE[1],WIDE[2]-0.05); p=(t-8.2)/(DUR-8.2); p=1-(1-p)**2
    return cam(p,a,CLOSE)
def frame(t):
    lat,lon,z=camera(t)
    a=base(lat,lon,z)
    kd=ease((t-2.6)/0.5); ka=ease((t-5.6)/1.0)
    if ka>0: a=tint(a,apt.at(lat,lon,z),COL_A,ka)
    if kd>0: a=tint(a,dist.at(lat,lon,z),COL_D,kd)
    im=Image.fromarray(a.clip(0,255).astype(np.uint8)).convert('RGBA')
    if t<1.5: text(im,(W/2,150),'일산',64,alpha=1-ease((t-1.0)/0.4))
    pts=[T.px(a_,b_,lat,lon,z) for a_,b_ in LL]; x=sum(p[0] for p in pts)/len(pts); y=min(p[1] for p in pts)
    text(im,(x,y-52),'밤리단길',int(60+10*kd),alpha=kd)
    if ka>0 and t<8.6:
        for la,lo in [(37.6770,126.7640),(37.6590,126.7800)]:
            xx,yy=T.px(la,lo,lat,lon,z); text(im,(xx,yy),'아파트 단지',44,alpha=ka*(1-ease((t-8.2)/0.4)))
    credit(im); return im
if __name__=='__main__':
    if len(sys.argv)>3:
        for t in map(float,sys.argv[3].split(',')): frame(t).convert('RGB').save(f'm2_{t:04.1f}.jpg')
    else: run(sys.argv[1],DUR,frame)
