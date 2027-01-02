# 기침·헛기침 후보: 200~7000Hz 모든 띠가 한꺼번에 큰 소리가 0.12초 넘게 이어지는 곳 → 스펙트럼 그림으로 눈 확인. cough.py 소리_16k.wav 그림.png
import sys,wave,numpy as np
from PIL import Image,ImageDraw
w=wave.open(sys.argv[1]);x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.
h,n=160,400;N=(len(x)-n)//h;W=np.hanning(n);f=np.fft.rfftfreq(512,1/16000);E=np.geomspace(300,7000,9);F=[]
for s in range(0,N,5000):
    X=abs(np.fft.rfft(np.stack([x[i*h:i*h+n]*W for i in range(s,min(s+5000,N))]),512))**2
    F.append(np.stack([10*np.log10(X[:,(f>=a)&(f<b)].mean(1)+1e-9) for a,b in zip(E,E[1:])],1))
F=np.concatenate(F);k=np.ones(12)/12;m=np.stack([np.convolve(F[:,i],k,'same') for i in range(8)],1);q=m.min(1)
for t in(470.8,471.1,578.9):print('아는 기침',t,round(q[int(t*100)-10:int(t*100)+10].max(),1))
T=float(sys.argv[3]) if len(sys.argv)>3 else -6;R=[];i=0
while i<len(q):
    if q[i]>T:
        j=i
        while (q[j:j+25]>T).any():j+=1
        R.append((i/100,j/100,q[i:j].max()));i=j
    i+=1
R.sort(key=lambda r:-r[2]);R=sorted(R[:36]);print([(a,b,round(float(v),1)) for a,b,v in R])
im=Image.new('RGB',(1800,150*((len(R)+2)//3)),'white');d=ImageDraw.Draw(im)
for r,(a,b,_) in enumerate(R):
    a0=max(0,(a+b)/2-1.2);s=x[int(a0*16000):];X0,Y0=r%3*600,r//3*150
    S=np.stack([20*np.log10(abs(np.fft.rfft(s[c*64:c*64+512]*np.hanning(512)))[:224:2]+1e-4) for c in range(590) if len(s)>c*64+512],1)
    im.paste(Image.fromarray(np.clip(255-(S[::-1]+35)*5,0,255).astype(np.uint8)),(X0,Y0+15));d.text((X0+3,Y0),f'{a0:.1f}  ->{a:.2f}~{b:.2f}',fill='red',font_size=14)
im.save(sys.argv[2])
