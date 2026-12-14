# 지도 1: 수도권 전체 → 덕양구 향동 (4.2초)
import sys,math,numpy as np
from PIL import Image,ImageDraw
from mapgfx import *
A=(37.52,126.98,9.6); B=(37.6005,126.8935,14.3); DUR=float(sys.argv[2]) if len(sys.argv)>2 else 4.2042
def frame(t):
    p=ease((t-0.25)/1.9)
    lat,lon,z=cam(p,A,B); z+=0.12*max(0,t-2.15)/2.0          # 도착한 뒤에도 아주 천천히 다가감
    im=Image.fromarray(base(lat,lon,z).clip(0,255).astype(np.uint8)).convert('RGBA')
    x,y=T.px(B[0],B[1],lat,lon,z)
    k=ease((t-1.9)/0.35)
    if t<0.9:
        text(im,(W/2,150),'수도권',64,alpha=1-ease((t-0.5)/0.4))
    if k>0:
        r=205*2**(z-14.3)*(1.25-0.25*k); d=ImageDraw.Draw(im)
        d.ellipse((x-r,y-r,x+r,y+r),outline=(0,0,0,int(255*k)),width=7)
        text(im,(x,y-r-60),'덕양구 향동',76,alpha=k)
    credit(im); return im
run(sys.argv[1],DUR,frame)
