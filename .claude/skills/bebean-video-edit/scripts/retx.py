# 지정 구간들을 짧게 잘라 다시 받아쓰기: retx.py spans.json  ([[s,e,label],...])
import json,sys,whisper,numpy as np
spans=json.load(open(sys.argv[1])); src=sys.argv[2] if len(sys.argv)>2 else "작업/01_받아쓰기/음성_16k.wav"
a=whisper.load_audio(src); m=whisper.load_model("large-v3-turbo")
res=[]
for s,e,lab in spans:
    clip=a[int(max(0,s)*16000):int(e*16000)]
    r=m.transcribe(clip,language="ko",fp16=False,condition_on_previous_text=False,word_timestamps=True,
        initial_prompt="음... 어... 그... 흠... 아, 저, 뭐,",no_speech_threshold=0.6,verbose=None)
    t=r["text"].strip(); ns=[round(x["no_speech_prob"],2) for x in r["segments"]]
    res.append({"s":s,"e":e,"label":lab,"text":t,"nsp":ns,"words":[(round(s+w["start"],2),round(s+w["end"],2),w["word"]) for x in r["segments"] for w in x["words"]]})
    print(f"{int(s//60):02d}:{s%60:05.2f}-{e%60:05.2f} [{lab}] nsp={ns} | {t}",flush=True)
json.dump(res,open(sys.argv[1].replace(".json","_out.json"),"w"),ensure_ascii=False)
