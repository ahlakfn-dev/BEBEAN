# 자막 띠(1920x84)만 그려 넘긴다. burn.py 시작프레임 끝프레임 → stdout rgba / still 초...
import json,sys
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
C=[(round(float(a)*30),round(float(b)*30),t) for a,b,t in (l.rstrip('\n').split('|') for l in open('/home/user/BEBEAN/작업/03_자막/cues_final.txt'))]
f=ImageFont.truetype('/usr/local/share/fonts/pretendard/Pretendard-Bold.otf',44);W=1920
@lru_cache(4)
def strip(t):
    im=Image.new('RGBA',(W,84),(0,0,0,0))
    if t:
        d=ImageDraw.Draw(im);bw=max(760,int(d.textlength(t,font=f))+120);x=(W-bw)//2
        d.rounded_rectangle((x,4,x+bw,80),12,fill=(255,255,255,240),outline=(210,210,206,255),width=2)
        d.rectangle((x+22,24,x+28,60),fill=(17,17,17,255));d.text((W//2,42),t,font=f,fill=(17,17,17,255),anchor='mm')
    return im
def at(n):return next((t for a,b,t in C if a<=n<b),'')
if sys.argv[1]=='png':
    strip(at(round(float(sys.argv[2])*30))).save(sys.argv[3])
else:
    i=0
    for n in range(int(sys.argv[1]),int(sys.argv[2])):
        while i<len(C) and C[i][1]<=n:i+=1
        sys.stdout.buffer.write(strip(C[i][2] if i<len(C) and C[i][0]<=n else '').tobytes())
