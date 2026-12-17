import sys; sys.argv=["x","still","526.93"]
exec(open("overlay_full.py").read().split('if __name__=="__main__":')[0])
import numpy as np
bad=[];n=0
for i in range(0,int(526.9*2)):
    t=i/2
    cue=next(((a,b,x) for a,b,x in cues if a<=t<b),None)
    if not cue: continue
    sc=next((s for s in SCENES if s[0]<=t<s[1]),None)
    c=Cv(Image.new("RGBA",(W,H),(0,0,0,0)))
    if sc: sc[2](c,t)
    memos2(c,t); memo(c,t,35.11,41.87,[(35.55,"x",font("Bold",42),INK)]); memo(c,t,91.89,101.71,[(92.47,"x",font("Bold",42),INK)])
    a=np.array(c.im)
    f=font("Bold",44); w=c.d.textlength(cue[2],font=f); bw=max(760,int(w)+120); x=(W-bw)//2; y=H-60-76
    reg=a[y-4:y+80,x-4:x+bw+4]
    # 장면 바탕(불투명 배경색)은 제외하고 글자·그림만
    ink=(reg[...,3]>0)&(np.abs(reg[...,:3].astype(int)-np.array([246,245,241])).sum(-1)>12)
    n+=1
    if ink.sum()>0: bad.append((t,cue[2],int(ink.sum())))
print("검사한 자막 시점",n,"겹침",len(bad),bad[:10])
