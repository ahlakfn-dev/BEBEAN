# 그래픽이 움직이기 시작하는 순간(ease 시작)을 프레임마다 기록한다
import sys,inspect,json
sys.argv=["x","still","526.93"]
src=open("overlay_full.py").read().split('if __name__=="__main__":')[0]
g={}; exec(src,g)
ev={}
orig=g["ease"]
def ease(t0,t,d=0.3):
    if 0<=t-t0<1/30+1e-6:
        st=inspect.stack()
        names=[f.function for f in st[1:6]]
        loc=st[1]
        ev.setdefault(round(t0,3),set()).add("/".join(names[:3]))
    return orig(t0,t,d)
g["ease"]=ease
for i in range(round(526.93*30)):
    g["frame"](i/30)
out=sorted((t,sorted(v)) for t,v in ev.items())
json.dump(out,open("sfx_events.json","w"),ensure_ascii=False,indent=0)
print(len(out))
for t,v in out: print(f"{t:7.2f}",v)
