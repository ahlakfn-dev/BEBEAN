# 빠른 받아쓰기: int8로 줄인 whisper. fast.py 구간.json 소리.wav k n
import sys,json,time,torch,whisper,whisper.model as wm
k,n=int(sys.argv[3]),int(sys.argv[4]);torch.set_num_threads(max(1,4//n));time.sleep(k*6)
L=json.load(open(sys.argv[1]))[k::n];a=whisper.load_audio(sys.argv[2]);m=whisper.load_model('large-v3-turbo')
def conv(mod):
    for nme,c in mod.named_children():
        if isinstance(c,torch.nn.Linear):
            l=torch.nn.Linear(c.in_features,c.out_features,c.bias is not None);l.weight=c.weight;l.bias=c.bias;setattr(mod,nme,l)
        else:conv(c)
conv(m);m=torch.ao.quantization.quantize_dynamic(m,{torch.nn.Linear},dtype=torch.qint8)
type(m).device=property(lambda s:torch.device('cpu'))
for s,e in L:
    t=time.time()
    r=m.transcribe(a[int(s*16000):int(e*16000)],language='ko',fp16=False,condition_on_previous_text=False,temperature=0,word_timestamps=True,initial_prompt=None)
    print(f'{s:.2f}-{e:.2f}|',' '.join(f"{w['word'].strip()}@{s+w['start']:.1f}" for g in r['segments'] for w in g['words']),f'({time.time()-t:.0f}s)',flush=True)
