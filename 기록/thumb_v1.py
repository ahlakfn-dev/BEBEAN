from PIL import Image, ImageDraw, ImageFont
import glob,sys
S='/tmp/claude-0/s/296870427189/scratchpad/th/f/'
FD='/usr/local/share/fonts/pretendard/'
def font(sz,w='ExtraBold'): return ImageFont.truetype(FD+f'Pretendard-{w}.otf',sz)
def lines(im,items,x,y,sz,pad=(26,14),gap=10,align='l',w='ExtraBold'):
    d=ImageDraw.Draw(im); f=font(sz,w); boxes=[]
    for t in items:
        l,tp,r,b=d.textbbox((0,0),t,font=f); tw=r-l; h=sz+pad[1]*2; bw=tw+pad[0]*2
        bx=x if align=='l' else x-bw
        d.rectangle([bx,y,bx+bw,y+h],fill='white')
        d.text((bx+pad[0]-l,y+pad[1]+(sz-(f.getmetrics()[0]))//2-2),t,font=f,fill='black')
        boxes.append((bx,y,bx+bw,y+h)); y+=h+gap
    return boxes
def base(name,crop=None):
    im=Image.open(S+name).convert('RGB')
    if crop:
        W,H=im.size; im=im.crop((int(crop[0]*W),int(crop[1]*H),int(crop[2]*W),int(crop[3]*H)))
    return im.resize((1280,720),Image.LANCZOS)
def pix(im,box,n=22):
    r=im.crop(box); w,h=r.size
    r=r.resize((max(1,w//n),max(1,h//n)),Image.BILINEAR).resize((w,h),Image.NEAREST); im.paste(r,box)
out='작업/썸네일/'
# A
a=base('0071_217.jpg'); bA=lines(a,['카페 바 안쪽에서는','무슨 일이 벌어질까'],40,40,92); a.save(out+'A.jpg',quality=93)
# B
b=base('0102_17.5.jpg'); pix(b,(415,222,1280,515),18)
bB=lines(b,['손님은 못 보는','카페의 속사정'],1240,522,66,pad=(22,8),gap=6,align='r'); b.save(out+'B.jpg',quality=93)
# C
c=base('0049_12.jpg'); bC=lines(c,['원두 납품하는 사람은','카페에서 뭘 할까'],40,40,74); c.save(out+'C.jpg',quality=93)
# D
d=base('0061_84.jpg'); bD=lines(d,['카페 커피 맛은','누가 맞출까'],40,36,96); d.save(out+'D.jpg',quality=93)
print(bA,bB,bC,bD)
