# 조각을 이어 붙이면 조각마다 소리가 화면보다 조금 짧아, '틈 없이 이어 들은 시각'(받아쓰기 시각)이 실제 화면 시각보다 점점 일러진다.
# 1) 조각별 화면 시작(v)과 받아쓰기 기준 시작(g)을 구해 시각을 바꿔 주는 표를 만들고
# 2) 조각마다 소리를 화면 길이에 정확히 맞춘, 틈 없는 소리 파일을 만든다.
import subprocess,glob,json,sys,numpy as np
FPS=30000/1001; SR=48000
def build(piece_dir,cut_mp4,out_wav,out_map):
    fs=sorted(glob.glob(piece_dir+'/*.mp4')); v=[];t=0;chunks=[];pos=0
    for f in fs:
        n=int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip())
        a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout,np.int16).reshape(-1,2)
        v.append(t); t+=n/FPS; end=round(t*SR); need=end-pos
        a=a[:need] if len(a)>=need else np.vstack([a,np.zeros((need-len(a),2),np.int16)])
        chunks.append(a); pos=end
    pcm=np.vstack(chunks)
    subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar',str(SR),'-ac','2','-i','-',out_wav],input=pcm.tobytes(),check=True)
    # 받아쓰기 기준 시작: 이어 붙인 파일을 틈 없이 푼 소리에서 각 조각 소리의 위치를 찾는다
    g8=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',cut_mp4,'-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)
    al=pcm[::6,0].astype(np.float32)   # 맞춘 소리(8kHz)
    g=[]; est=0.0
    for i,vi in enumerate(v):
        d=(v[i+1] if i+1<len(v) else t)-vi; L=int(min(d,1.5)*8000); s=al[int(vi*8000):int(vi*8000)+L]
        lo=int(max(0,vi-1.2)*8000); seg=g8[lo:lo+L+int(1.4*8000)]
        if len(seg)>len(s) and s.std()>20:
            c=np.correlate(seg-seg.mean(),s-s.mean(),'valid'); est=vi-(lo+c.argmax())/8000
        g.append(vi-est)                # 조용한 조각은 앞 조각의 차이를 그대로 쓴다
    json.dump({'v':v,'g':g,'T':t},open(out_map,'w')); return v,g,t
def conv(tg,m):
    i=max(k for k,x in enumerate(m['g']) if x<=tg+1e-6) if tg>=m['g'][0] else 0
    return m['v'][i]+(tg-m['g'][i])
if __name__=='__main__':
    v,g,t=build(*sys.argv[1:5]); print('조각',len(v),'길이',round(t,2),'끝에서 어긋남',round(v[-1]-g[-1],2)); print([round(a-b,2) for a,b in zip(v,g)][::6])
