import sys,subprocess,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
import zooms as z
S='/tmp/claude-0/s/788038168476/scratchpad/';os.makedirs(S+'zp',exist_ok=True)
W=z.build();only=[int(x) for x in sys.argv[1:]] or [i for i,q in enumerate(z.Z) if not q['soft']];J=[]
for i in only:
    q=z.Z[i];d=q['b']-q['a'];n=3 if d>7.5 else 2
    for k in range(n):J.append((i,q['a']+.55+(d-1.1)*(k+.25)/(n-.5)))
ft=ImageFont.truetype('/usr/local/share/fonts/pretendard/Pretendard-Bold.otf',26)
def one(j):
    i,t=j;q=z.Z[i];f=round(t*30);o=S+f'zp/{f}.jpg'
    if not os.path.exists(o):subprocess.run(['ffmpeg','-v','error','-y','-threads','1','-ss',f'{f/30-.004:.4f}','-i',z.R+'완성/추출루틴_컷편집_v2_틈정리.mp4','-frames:v','1','-vf','scale=1280:720','-q:v','3',o],check=True)
    im=Image.open(o);l,tp,w=W[f];im=im.crop((l*1280,tp*720,(l+w)*1280,(tp+w)*720)).resize((480,270))
    p=S+f'trk{1 if f<21859 else 2}/{f if f<21859 else f-21859:05d}.png'
    c=Image.open(p).convert('RGBA').resize((160,215));im.paste(c,(330 if 39780<=f<=40690 else 5,7),c)
    d=ImageDraw.Draw(im);d.rectangle((145,235,335,256),fill='white');d.rectangle((0,240,120,270),fill='black');d.text((4,241),f"{q['no']} {t:.0f}s",font=ft,fill='yellow');return im
with ThreadPoolExecutor(4) as ex:R=list(ex.map(one,J))
for n in range(0,len(R),35):
    s=Image.new('RGB',(5*480,7*270))
    for k,im in enumerate(R[n:n+35]):s.paste(im,(k%5*480,k//5*270))
    s.save(S+f'zv_{n//35}.jpg',quality=80)
print(len(R))
