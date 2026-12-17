import json,re
FPS=30; q=lambda t:round(t*FPS)/FPS
segs=json.load(open("작업/02_컷/cuts.json"))
ph=json.load(open("작업/02_컷/phrases.json"))
edit=[];t=0
for a,b in segs: edit.append((q(a),q(b),t)); t+=q(b)-q(a)
END=t
def e(x):
    for a,b,s in edit:
        if a<=x<=b: return s+x-a
    return None
words=[]
for p in ph:
    for a,b,w in p["w"]:
        m=e((a+b)/2)
        if m is None: continue
        words.append([e(a) if e(a) is not None else m-0.1, e(b) if e(b) is not None else m+0.1, w, p["id"]])
json.dump(words,open("작업/05_전체완성/words_full.json","w"),ensure_ascii=False)
for w in words: print(f"{w[0]:6.2f} {w[1]:6.2f} [{w[3]}] {w[2]}")
