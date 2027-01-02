import soundfile as sf,numpy as np,sys
z,sr=sf.read('클로즈업트랙.wav');sys.path[:0]=['../05_확대'];import zooms as q
W=q.build();c=0;d=[]
for b in q.Z:
    a=int(max(0,(b['fa']/30-.3))*sr);s=np.abs(z[a:a+int(1.1*sr)]).max(1);p=(a+s.argmax())/sr
    g=[abs(W.get(f,q.FULL)[2]-W.get(f-1,q.FULL)[2]) for f in range(b['fa']-1,b['fa']+16)];m=(b['fa']-1+int(np.argmax(g)))/30;d.append(p-m);c+=s.max()>1e-4
print('소리 난 확대',c,'/',len(q.Z),'화면과 차이 ms',round(min(d)*1000),round(max(d)*1000))
