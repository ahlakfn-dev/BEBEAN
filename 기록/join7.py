# 조각을 이어 붙일 때 소리를 화면 길이에 정확히 맞추고, 실제 시각표로 나레이션 자막을 다시 만든다
import json,subprocess,numpy as np,re
D='작업/컷v7';P=json.load(open(f'{D}/pieces.json'));N=json.load(open(f'{D}/narr.json'))
files=[l.split("'")[1] for l in open(f'{D}/list.txt')]
FR=1001/30000;SR=48000;buf=[];plan=[];real=[];t=0
for f,p in zip(files,P):
    n=int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().strip(','))
    raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','s16le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout
    x=np.frombuffer(raw,np.int16).reshape(-1,2)
    if len(x)>2112: x=x[1024:] if False else x   # (aac 앞머리는 ffmpeg가 이미 잘라 줌)
    m=round((t+n*FR)*SR)-round(t*SR)
    x=x[:m] if len(x)>=m else np.vstack([x,np.zeros((m-len(x),2),np.int16)])
    if len(x)>600: x=x.copy(); k=480; x[-k:]=(x[-k:]*np.linspace(1,0,k)[:,None]).astype(np.int16)
    buf.append(x); plan.append(p['t']); real.append(t); t+=n*FR
T=t; plan.append(N['T']); real.append(T)
import wave
from scipy.io import wavfile
mix=np.vstack(buf).astype(np.float32)
conv0=lambda x: float(np.interp(x,plan,real))
place=[]
for b in N['narr']:
    for l in b['lines']:
        sr2,y=wavfile.read(f"작업/나레이션/문장/{l['i']:02d}.wav"); at=conv0(l['s'])+0.15; i=int(at*SR)
        mix[i:i+len(y)]+=y[:len(mix)-i,None].astype(np.float32); place.append({'i':l['i'],'s':round(at,3),'e':round(at+len(y)/SR,3),'text':l['text']})
json.dump(place,open(f'{D}/나레이션_배치.json','w'),ensure_ascii=False,indent=0)
buf=[np.clip(mix,-32767,32767).astype(np.int16)]
w=wave.open(f'{D}/소리_맞춤.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(np.vstack(buf).tobytes());w.close()
conv=lambda x: float(np.interp(x,plan,real))
subs=[{'s':round(conv(s['s']),3),'e':round(conv(s['e']),3),'t':s['t']} for s in N['subs']]
narr=[{'s':conv(b['s']),'e':conv(b['e']),'lines':[{'s':conv(l['s']),'e':conv(l['e']),'text':l['text']} for l in b['lines']]} for b in N['narr']]
json.dump({'T':T,'starts':real,'narr':narr,'subs':subs},open(f'{D}/timeline.json','w'),ensure_ascii=False)
print('T',round(T,2),'나레이션',round(sum(p['e']-p['s'] for p in place),1))
