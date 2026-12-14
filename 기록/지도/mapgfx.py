# 지도 그래픽: 실제 지도(OpenStreetMap) 타일을 흑백으로 깔고, 그 위에 색·글자를 얹어 프레임을 ffmpeg로 보냄
import math,sys,subprocess,functools,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import tiles as T
W,H=1920,1080; FPS=30000/1001
F='/usr/local/share/fonts/pretendard/Pretendard-%s.otf'
font=lambda s,w='Bold':ImageFont.truetype(F%w,s)
T.tile=functools.lru_cache(maxsize=600)(T.tile)
def ease(p): p=min(1,max(0,p)); return p*p*(3-2*p)
def gray(im):
    a=np.asarray(im).astype(np.float32); g=a@np.array([.299,.587,.114],np.float32)
    g=255*np.clip(g/241,0,1)**1.35   # 땅은 흰색에 가깝게, 길·물·숲은 조금 진하게
    return np.repeat(g[:,:,None],3,2)
def base(lat,lon,zoom):
    zf=math.floor(zoom+1e-6); fr=zoom-zf
    hi=gray(T.view(lat,lon,zoom,W,H))            # 위 단계 타일(선명)
    if fr>0.02 and fr<0.98:
        z=zf; s=2**(zoom-z); cx,cy=T.ll2xy(lat,lon,z); w=W/s/256; h=H/s/256   # 아래 단계 타일을 확대
        x0,y0=cx-w/2,cy-h/2; tx0,ty0,tx1,ty1=math.floor(x0),math.floor(y0),math.floor(x0+w),math.floor(y0+h)
        im=Image.new('RGB',((tx1-tx0+1)*256,(ty1-ty0+1)*256),(255,255,255))
        for tx in range(tx0,tx1+1):
            for ty in range(ty0,ty1+1): im.paste(T.tile(z,tx,ty),((tx-tx0)*256,(ty-ty0)*256))
        lo=gray(im.resize((W,H),Image.BICUBIC,box=((x0-tx0)*256,(y0-ty0)*256,(x0-tx0+w)*256,(y0-ty0+h)*256)))
        k=ease((fr-0.25)/0.5)                       # 단계가 바뀔 때 글자가 튀지 않게 섞음
        return lo*(1-k)+hi*k
    return hi
class Layer:
    """위경도 상자에 고정된 색 가림판(0~1)"""
    def __init__(s,mask,z,x0,y0): s.m=Image.fromarray((mask*255).astype(np.uint8)); s.z=z; s.x0=x0; s.y0=y0
    def at(s,lat,lon,zoom):
        sc=2**(s.z-zoom); cx,cy=T.ll2xy(lat,lon,s.z); cx=cx*256-s.x0; cy=cy*256-s.y0
        box=(cx-W/2*sc,cy-H/2*sc,cx+W/2*sc,cy+H/2*sc)
        return np.asarray(s.m.transform((W,H),Image.EXTENT,box,Image.BILINEAR)).astype(np.float32)/255
def tint(a,m,col,k):
    c=np.array(col,np.float32); return a*(1-m[:,:,None]*k)+(a*c/255)*m[:,:,None]*k   # 곱하기 방식: 지도 글자가 비쳐 보임
def text(im,xy,s,size,w='Bold',anchor='mm',alpha=1.0):
    if alpha<=0: return
    ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    d.text(xy,s,font=font(size,w),fill=(0,0,0,255),anchor=anchor,stroke_width=max(4,size//7),stroke_fill=(255,255,255,255))
    if alpha<1: ov.putalpha(ov.getchannel('A').point(lambda v:int(v*alpha)))
    im.alpha_composite(ov)
def credit(im):
    d=ImageDraw.Draw(im); d.text((W-24,H-20),'지도 © OpenStreetMap contributors',font=font(20,'Medium'),fill=(60,60,60,255),anchor='rs',stroke_width=3,stroke_fill=(255,255,255,255))
def cam(p,a,b):
    """a,b=(lat,lon,zoom). 확대하는 동안 목표가 화면에서 곧게 다가오게"""
    z=a[2]+(b[2]-a[2])*p
    w=(2**(b[2]-z)-1)/(2**(b[2]-a[2])-1) if abs(b[2]-a[2])>1e-6 else 1-p
    return b[0]+(a[0]-b[0])*w, b[1]+(a[1]-b[1])*w, z
def run(out,dur,frame):
    n=round(dur*FPS)
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30000/1001','-i','-',
        '-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(frame(i/FPS).convert('RGB').tobytes())
    ff.stdin.close(); ff.wait(); print(out,n,'frames')
