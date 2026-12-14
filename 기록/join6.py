# 조각을 이어 붙일 때 소리를 화면 길이에 정확히 맞추고, 실제 시각표로 나레이션 자막을 다시 만든다
import json,subprocess,numpy as np,re
D='작업/컷v6';P=json.load(open(f'{D}/pieces.json'));N=json.load(open(f'{D}/narr.json'))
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
w=wave.open(f'{D}/소리_맞춤.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(np.vstack(buf).tobytes());w.close()
conv=lambda x: float(np.interp(x,plan,real))
subs=[{'s':round(conv(s['s']),3),'e':round(conv(s['e']),3),'t':s['t']} for s in N['subs']]
narr=[{'s':conv(b['s']),'e':conv(b['e']),'lines':[{'s':conv(l['s']),'e':conv(l['e']),'text':l['text']} for l in b['lines']]} for b in N['narr']]
json.dump({'T':T,'starts':real,'narr':narr,'subs':subs},open(f'{D}/timeline.json','w'),ensure_ascii=False)
def tc(t): return f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}'
def st(t): return f'{int(t//3600):02d}:{int(t%3600//60):02d}:{t%60:06.3f}'.replace('.',',')
head=open(f'{D}/narr.ass').read().split('Format: Layer')[0]+'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'
open(f'{D}/narr2.ass','w').write(head+''.join(f"Dialogue: 0,{tc(s['s'])},{tc(s['e'])},N,,0,0,0,,{s['t']}\n" for s in subs))
open(f'{D}/나레이션_자막_v1.srt','w').write(''.join(f"{i}\n{st(s['s'])} --> {st(s['e'])}\n{s['t']}\n\n" for i,s in enumerate(subs,1)))
mm=lambda t:f'{int(t//60)}:{t%60:04.1f}'
out=['나레이션 대본 v1 (러프 컷 v6 기준)','앞의 시각은 영상 속 분:초, 괄호는 그 문장에 잡아 둔 화면 길이예요. 읽는 속도는 1초에 5.2글자로 가정했어요.','']
for i,b in enumerate(narr,1):
    out.append(f'[{i}] {mm(b["s"])} ~ {mm(b["e"])}  ({b["e"]-b["s"]:.1f}초)')
    out+=[f'   {mm(l["s"])}  ({l["e"]-l["s"]:.1f}초)  {l["text"]}' for l in b['lines']]+['']
open(f'{D}/나레이션_대본_v1.txt','w').write('\n'.join(out))
print('T',round(T,2),'나레이션',round(sum(b['e']-b['s'] for b in narr),1))
