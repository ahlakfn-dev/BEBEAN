import sys,urllib.request,urllib.parse,time,os,hashlib
UA="BebeanVideoEdit/1.0 (educational video)"
def fetch(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA}),timeout=90).read()
for line in open(sys.argv[1]):
    line=line.strip()
    if not line or line.startswith('#'): continue
    key,name=line.split('|',1); out=f"사진/{key}.jpg"
    if os.path.exists(out) and os.path.getsize(out)>5000: continue
    n=name.replace(' ','_'); h=hashlib.md5(n.encode()).hexdigest(); q=urllib.parse.quote(n)
    base=f"https://upload.wikimedia.org/wikipedia/commons/"
    ext='.jpg' if n.lower().endswith('.png') is False else '.png'
    tn=q+('' if not n.lower().endswith(('.tif','.tiff')) else '.jpg')
    urls=[f"{base}thumb/{h[0]}/{h[:2]}/{q}/{w}px-{tn}" for w in (1920,1280,960,500)]+[f"{base}{h[0]}/{h[:2]}/{q}"]
    for u in urls:
        try:
            d=fetch(u); open(out,"wb").write(d); print("ok",key,len(d),u.split('/')[-1][:12],flush=True); break
        except Exception as e:
            print("fail",key,e,flush=True); time.sleep(2)
    time.sleep(1)
