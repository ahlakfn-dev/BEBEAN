# 효과음 30개를 시간표에 놓아 한 줄짜리 효과음 트랙을 만들고, 목소리와 크기를 재서 섞는다
import json,subprocess,numpy as np,soundfile as sf,sys
sys.path.insert(0,'작업/완성v12'); from tmap import tmap
D='작업/효과음v11/'; VO='작업/컷v7/소리_맞춤.wav'
# (화면에서 움직임이 보이는 시각, 파일, 맞추는 기준 p=가장 큰 순간/o=시작, 목표 최대치 dBFS, 자를 길이, 보이는 것)
C=[(1.85,'pour.wav','o',-26,1.6,'에스프레소 줄기'),(24.5,'sweep_1.wav','p',-24,0,'지도1 확대'),(33.2,'fast_1.wav','p',-22,0,'빠른 카메라 회전'),
(54.7,'taps4.wav','o',-22,0,'휴대폰 입력'),(56.9,'ice_1.wav','o',-24,0.8,'아이스 컵 들기'),(75.9,'dial_1.wav','o',-22,0,'그라인더 조절'),
(91.6,'pour.wav','o',-26,1.2,'에스프레소 줄기'),(92.9,'stir.wav','o',-24,1.0,'스푼 젓기'),(97.6,'milk.wav','o',-26,3.0,'우유 붓기'),
(103.9,'cupset.wav','o',-22,0,'잔 내려놓기'),(126.5,'rustle.wav','o',-28,1.5,'비닐 포장'),(142.6,'taps3.wav','o',-22,0,'휴대폰 입력'),
(173.05,'wiper.wav','o',-26,1.1,'와이퍼'),(193.6,'metal_1.wav','o',-24,0,'포터필터'),(196.5,'tap1.wav','o',-22,0,'저울 누르기'),
(208.55,'button.wav','o',-22,0,'머신 버튼'),(210.7,'brew.wav','o',-26,2.5,'추출'),(218.0,'stir.wav','o',-24,1.0,'스푼 젓기'),
(223.0,'knock.wav','o',-22,0,'탬핑'),(230.4,'dial_2.wav','o',-22,0,'그라인더 조절'),(251.4,'sweep_2.wav','p',-24,0,'지도2 확대'),
(255.28,'../../효과음/pop_1.wav','o',-22,0,'지도2 색칠'),(274.3,'metal_2.wav','o',-24,0,'포터필터'),(281.4,'fast_2.wav','p',-22,0,'빠른 카메라 회전'),
(322.8,'leather.wav','p',-22,0,'가죽 파우치'),(328.0,'metal_3.wav','o',-24,0,'포터필터 끼우기'),(332.0,'glassset.wav','o',-22,0,'잔 놓기'),
(338.4,'ice_2.wav','o',-24,0.9,'아이스 젓기'),(382.8,'dial_3.wav','o',-22,0,'그라인더 조절'),(389.3,'metal_4.wav','o',-24,0,'포터필터')]
assert len(C)==30
C=[((t if f=='taps3.wav' else tmap(t)),)+tuple(r) for t,f,*r0 in C for r in [[f]+r0]]   # 시각은 v11 기준으로 적고 v12로 옮긴다(휴대폰 입력은 v12 시각)
vo,sr=sf.read(VO); n=len(vo); fx=np.zeros(n); rows=[]
if vo.ndim>1: vo=vo.mean(1)
for t,f,al,pk,cut,what in C:
    x,s=sf.read(D+f); 
    if x.ndim>1: x=x.mean(1)
    if s!=sr:
        import librosa; x=librosa.resample(x,orig_sr=s,target_sr=sr)
    if cut:
        m=int(cut*sr); x=x[:m].copy(); k=int(0.25*sr); x[-k:]*=np.linspace(1,0,k)
    ip=int(np.argmax(abs(x))); x=x*(10**(pk/20)/abs(x[ip]))
    st=int(t*sr)-(ip if al=='p' else 0); st=max(st,0); e=min(st+len(x),n); fx[st:e]+=x[:e-st]
    w=vo[int(t*sr):int((t+1.0)*sr)]; vr=20*np.log10(np.sqrt((w**2).mean())+1e-9)
    rows.append(dict(t=round(t,2),file=f.split('/')[-1],what=what,start=round(st/sr,3),peak_db=pk,voice_rms_db_1s=round(float(vr),1)))
sf.write('작업/완성v12/효과음트랙.wav',fx,sr); mix=vo+fx; sf.write('작업/완성v12/소리_효과음.wav',mix,sr)
json.dump(rows,open('작업/완성v12/효과음_배치.json','w'),ensure_ascii=False,indent=1)
for r in rows: print(r)
