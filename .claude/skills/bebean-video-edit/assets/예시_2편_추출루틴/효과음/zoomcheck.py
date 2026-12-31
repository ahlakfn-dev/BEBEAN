import soundfile as sf,numpy as np,sys
z,sr=sf.read('클로즈업트랙.wav');o,_=sf.read('효과음트랙_v3.wav');n,_=sf.read('효과음트랙.wav');print('클로즈업 소리를 빼면 이전과 차이',np.abs((n-z)-(o-sf.read('클로즈업트랙_v3.wav')[0])).max())
sys.path.insert(0,'../05_확대');import zooms as q
W=q.build();c=0;d=[]
for b in [x for x in q.Z if not x['soft']]:
    a=int((b['a']-.3)*sr);s=np.abs(z[a:a+int(1.1*sr)]).max(1);p=(a+s.argmax())/sr
    g=[abs(W.get(f,q.FULL)[2]-W.get(f-1,q.FULL)[2]) for f in range(b['fa']-1,b['fa']+16)];m=(b['fa']-1+int(np.argmax(g)))/30
    d.append(p-m);c+=s.max()>1e-4
print('소리 난 클로즈업',c,'화면이 가장 빨리 들어가는 순간과 차이 ms',round(min(d)*1000),round(max(d)*1000))
