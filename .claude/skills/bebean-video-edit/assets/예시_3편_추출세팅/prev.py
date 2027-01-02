import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
import zooms as z
S='/tmp/claude-0/s/702362075120/scratchpad/';only=set(map(int,sys.argv[1:]));W=z.build()
ft=ImageFont.truetype('/usr/local/share/fonts/pretendard/Pretendard-Bold.otf',22)
J=[(q,q['fa']+round((q['fb']-q['fa'])*k)) for q in z.Z if not only or q['no'] in only for k in(.22,.5,.8)]
def one(j):
    q,f=j;r=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',f'{f/30-.004:.3f}','-i',z.R+'완성/추출세팅_v1_컷만.mp4','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    F=Image.frombytes('RGB',(1280,720),r);l,t,w=W[f];im=F.crop((l*1280,t*720,(l+w)*1280,(t+w)*720)).resize((400,225));m=F.resize((400,225));d=ImageDraw.Draw(m)
    for k in range(1,10):d.line((40*k,0,40*k,225),fill='yellow' if k==5 else (140,140,140));d.line((0,22.5*k,400,22.5*k),fill='yellow' if k==5 else (140,140,140))
    d.rectangle((l*400,t*225,(l+w)*400,(t+w)*225),outline='red',width=3)
    o=Image.new('RGB',(404,454));o.paste(im,(0,0));o.paste(m,(0,227));d=ImageDraw.Draw(o);d.rectangle((110,196,290,216),fill='white');d.rectangle((0,0,110,26),fill='black');d.text((3,1),f"{q['no']} {f/30:.1f}",font=ft,fill='yellow');return o
with ThreadPoolExecutor(3) as e:R=list(e.map(one,J))
for n in range(0,len(R),24):
    s=Image.new('RGB',(6*404,4*454))
    for k,im in enumerate(R[n:n+24]):s.paste(im,(k%6*404,k//6*454))
    s.save(S+f'zv{n//24}.jpg',quality=80)
print(len(R))
