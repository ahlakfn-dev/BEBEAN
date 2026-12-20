# 자막 상자 vs 얼굴(모든 얼굴) 겹침, 자막끼리 겹침 개수
import json,numpy as np
from PIL import ImageFont
FPS=30000/1001
S=json.load(open('렌더b/조각0.mp4.자막위치.json'))
D=json.load(open('얼굴_v9b.json')); fb={}
for fr,bb,sc,sim in D['faces']:
    if sc>=0.5: fb.setdefault(fr,[]).append(bb)
FB='/usr/local/share/fonts/pretendard/Pretendard-Bold.otf'; FX='/usr/local/share/fonts/pretendard/Pretendard-ExtraBold.otf'
FD='/usr/local/share/fonts/pretendard/'
def dims(t,size,font,stroke=0,box=False):
    x0,y0,x1,y1=ImageFont.truetype(FD+font,size).getbbox(t,stroke_width=stroke)
    return (x1-x0+32,size+16) if box else (x1-x0+8,y1-y0+8)
def box(c):
    if c['kind']=='예능': w,h=dims('('+c['text']+')',c['size'],'Pretendard-ExtraBold.otf',9); cx,cy=c['x'],c['y']
    elif c.get('who','나')=='나': w,h=dims(c['text'],60,'Pretendard-SemiBold.otf',box=True); cx,cy=960,c['_y']
    else: w,h=dims('['+c['text']+']',52,'Pretendard-Bold.otf',4); cx,cy=960,c['_y']
    return (cx-w/2,cy-h/2,cx+w/2,cy+h/2)
def ov(a,b): return min(a[2],b[2])>max(a[0],b[0]) and min(a[3],b[3])>max(a[1],b[1])
bad=[];bb2=[]
for c in S:
    r=box(c)
    n=sum(1 for fr in range(round(c['t0']*FPS),round(c['t1']*FPS)) for b in fb.get(fr,[]) if ov(r,b))
    if n: bad.append((round(c['t0'],1),c['text'],c['kind'],n))
for i,a in enumerate(S):
    for b in S[i+1:]:
        if a['t0']<b['t1'] and b['t0']<a['t1'] and ov(box(a),box(b)): bb2.append((a['text'],b['text']))
print('얼굴 겹침',len(bad),bad[:20]); print('자막끼리',len(bb2),bb2[:10])
