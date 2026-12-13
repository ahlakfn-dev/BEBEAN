import whisper, json, torch, subprocess, sys
src=sys.argv[1]; out=sys.argv[2]
subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-vn','-ac','1','-ar','16000',out+'.wav'],check=True)
m=whisper.load_model('large-v3-turbo',device='cpu')
r=m.transcribe(out+'.wav',language='ko',word_timestamps=True,condition_on_previous_text=False,fp16=False)
json.dump(r,open(out,'w'),ensure_ascii=False)
for s in r['segments']: print(f"[{s['start']:.1f}-{s['end']:.1f}] {s['text'].strip()}")
ws=[w for s in r['segments'] for w in s['words']]
print('GAPS>0.6:',[(round(a['end'],1),round(b['start'],1)) for a,b in zip(ws,ws[1:]) if b['start']-a['end']>0.6])
