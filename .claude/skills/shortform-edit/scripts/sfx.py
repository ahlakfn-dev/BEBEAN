#!/usr/bin/env python3
"""숫자 한 칸마다 '틱', 별이 닿는 순간 '톡'. 화면은 그대로 두고 소리만 바꾼다.
사용: sfx.py 그래픽영상.mp4 설정.json 효과음폴더 출력.mp4 임시폴더 [틱 dB=-9] [톡 dB=-7]  (목소리 크기 대비)"""
import sys,os,subprocess as sp,json,numpy as np,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hud import Motion,FPS
V,C,E,O,T=sys.argv[1:6];TK=float(sys.argv[6]) if len(sys.argv)>6 else -9;LD=float(sys.argv[7]) if len(sys.argv)>7 else -7
assert not os.path.exists(O),'같은 이름이 이미 있음'
os.makedirs(T,exist_ok=True);m=Motion(json.load(open(C)))
SR=int(sp.check_output(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=sample_rate','-of','csv=p=0',V],text=True).strip().strip(','))
sp.run(['ffmpeg','-v','error','-y','-i',V,'-vn','-ac','2','-c:a','pcm_f32le',T+'/voice.wav'],check=True)
v,_=sf.read(T+'/voice.wav');X=dict(zip(m.G,m.X));ev=[]
for s in m.seg:                      # 숫자가 제자리에 들어오는 순간
    g=np.array([m.g(f) for f in range(s['f0']-1,s['f1']+1)]);d=1 if s['to']>s['from'] else -1
    for k in range(s['from']+d,s['to']+d,d):
        i=int(np.argmax((g-k)*d>=-1e-6));t=(s['f0']-1+i)
        if i and abs(g[i]-g[i-1])>1e-9:t-=abs(g[i]-k)/abs(g[i]-g[i-1])
        ev.append((t/FPS,'land' if k==s['to'] else 'tick',k))
    if m.c.get('tick_on')=='sec':        # 값이 1씩만 움직이는 편(도징량 등): 시간 숫자가 한 칸 바뀔 때도 '틱'
        S=dict(zip(m.G,m.Sec));h=np.array([m.sec(f) for f in range(s['f0']-1,s['f1']+1)]);e=S[s['to']];d=1 if e>S[s['from']] else -1
        for k in range(S[s['from']]+d,e,d):
            i=int(np.argmax((h-k)*d>=-1e-6));t=s['f0']-1+i
            if i and abs(h[i]-h[i-1])>1e-9:t-=abs(h[i]-k)/abs(h[i]-h[i-1])
            if all(abs(t/FPS-q[0])>.03 for q in ev):ev.append((t/FPS,'tick',f'{k}초'))
        ev.sort(key=lambda q:q[0])
def load(n):
    x=sp.run(['ffmpeg','-v','error','-i',f'{E}/{n}.wav','-ac','2','-ar',str(SR),'-f','f32le','-'],stdout=sp.PIPE,check=True).stdout;return np.frombuffer(x,'f4').reshape(-1,2).astype(float)
def lv(x,w=.05):                      # 가장 큰 50ms 의 크기
    n=int(w*SR);p=(x**2).mean(1);p=np.pad(p,(0,max(0,n-len(p))));return 10*np.log10(np.convolve(p,np.ones(n)/n,'valid').max()+1e-12)
n=int(.05*SR);r=(v[:len(v)//n*n]**2).mean(1).reshape(-1,n).mean(1);db=10*np.log10(r+1e-12);voice=float(np.median(db[db>db.max()-25]))
tr=np.zeros_like(v);c={'tick':0,'land':0};N={'tick':12,'land':4};rows=[]
for t,k,g in ev:
    i=c[k]%N[k]+1;c[k]+=1;x=load(f'{k}_{i}');x*=10**((voice+(LD if k=='land' else TK)-lv(x))/20)
    a=int(t*SR);b=min(len(x),len(v)-a);tr[a:a+b]+=x[:b]
    near=v[max(0,a-SR//2):a+SR//2];rows.append((t,k,g,f'{k}_{i}',lv(near)-lv(x)))
def limit(x,on,SR,top=.84):          # 효과음이 있는 순간만 부드럽게 눌러 깨짐 방지. 나머지 목소리는 손대지 않음
    from scipy.ndimage import minimum_filter1d as mn,uniform_filter1d as uf
    n=int(.006*SR);g=np.where(on,np.minimum(1,top/np.maximum(np.abs(x).max(1),1e-9)),1);return x*uf(mn(g,2*n+1),n)[:,None]
sf.write(T+'/sfx.wav',tr,SR,subtype='FLOAT');mix=limit(v+tr,np.abs(tr).max(1)>1e-5,SR);sf.write(T+'/mix.wav',mix,SR,subtype='FLOAT')
sp.run(['ffmpeg','-v','error','-n','-i',V,'-i',T+'/mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','320k','-movflags','+faststart',O],check=True)
for q in rows:print(f'{q[0]:6.2f}초 {q[1]} {q[2]} {q[3]} 목소리가 {q[4]:.1f}dB 더 큼')
print('틱',c['tick'],'톡',c['land'],'| 목소리 중간',round(voice,1),'dB | 가장 가까운 차이',round(min(q[4] for q in rows),1),'dB | 연달아 같은 파일',sum(a[3]==b[3] for a,b in zip(rows,rows[1:])),'| 최고점 전/후',round(20*np.log10(abs(v).max()),2),round(20*np.log10(abs(mix).max()),2),'| 가장 촘촘한 간격',round(min(b[0]-a[0] for a,b in zip(rows,rows[1:])),3),'초')
