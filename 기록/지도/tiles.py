import math,os,subprocess,io
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))+'/tiles'
def ll2xy(lat,lon,z):
    n=2**z; x=(lon+180)/360*n
    y=(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
    return x,y
def tile(z,x,y):
    f=f'{D}/{z}_{x}_{y}.png'
    if not os.path.exists(f) or os.path.getsize(f)<100:
        subprocess.run(['curl','-s','-A','bebean-video-edit/1.0','-o',f,f'https://tile.openstreetmap.org/{z}/{x}/{y}.png'],check=True)
    return Image.open(f).convert('RGB')
def view(lat,lon,zoom,W=1920,H=1080):
    """zoom: float. 화면 중심이 (lat,lon)."""
    z=min(18,max(0,math.ceil(zoom))); s=2**(zoom-z)   # s<=1
    cx,cy=ll2xy(lat,lon,z); w=W/s/256; h=H/s/256
    x0,y0=cx-w/2,cy-h/2
    tx0,ty0,tx1,ty1=math.floor(x0),math.floor(y0),math.floor(x0+w),math.floor(y0+h)
    im=Image.new('RGB',((tx1-tx0+1)*256,(ty1-ty0+1)*256),(255,255,255))
    for tx in range(tx0,tx1+1):
        for ty in range(ty0,ty1+1):
            im.paste(tile(z,tx,ty),((tx-tx0)*256,(ty-ty0)*256))
    box=((x0-tx0)*256,(y0-ty0)*256,(x0-tx0+w)*256,(y0-ty0+h)*256)
    return im.resize((W,H),Image.LANCZOS,box=box)
def px(lat,lon,clat,clon,zoom,W=1920,H=1080):
    x,y=ll2xy(lat,lon,zoom) if False else (None,None)
    n=256*2**zoom
    a=ll2xy(lat,lon,0); c=ll2xy(clat,clon,0)
    return W/2+(a[0]-c[0])*n, H/2+(a[1]-c[1])*n
if __name__=='__main__':
    import sys
    view(float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3])).save(sys.argv[4])
def unpx(x,y,clat,clon,zoom,W=1920,H=1080):
    n=256*2**zoom; c=ll2xy(clat,clon,0)
    fx=c[0]+(x-W/2)/n; fy=c[1]+(y-H/2)/n
    return math.degrees(math.atan(math.sinh(math.pi*(1-2*fy)))), fx*360-180
