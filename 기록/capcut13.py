# 캡컷용: 자막 없는 화면(모자이크+지도)을 컷마다 한 조각씩 잘라 저장한다
import json,subprocess,os,sys
FPS=30000/1001; D='작업/컷v7'; src,outd=sys.argv[1:3]
p=json.load(open(f'{D}/pieces.json')); tl=json.load(open(f'{D}/timeline.json')); st=tl['starts']; T=tl['T']
cards=[(st[i],x['d']) for i,x in enumerate(p) if x['k']=='card']; maps=['작업/지도/지도1_향동.mp4','작업/지도/지도2_밤리단길.mp4']
fc="[0:v]null[c];[3:a][4:a]amix=inputs=2:normalize=0,alimiter=limit=0.7:level=false[a];"; last='c'
for i,((t,d),m) in enumerate(zip(cards,maps)):
    t=round(t*FPS)/FPS
    fc+=f"[{i+1}:v]setpts=PTS+{t:.5f}/TB[m{i}];[{last}][m{i}]overlay=eof_action=pass:enable='between(t,{t-0.001:.5f},{t+d-0.005:.5f})'[v{i}];"; last=f'v{i}'
os.makedirs(outd+'/조각',exist_ok=True); mid=outd+'/자막없음.mp4'
subprocess.run(['ffmpeg','-y','-v','error','-i',src]+sum([['-i',m] for m in maps],[])+['-i',f'{D}/소리_맞춤.wav','-i','작업/완성v13/효과음트랙.wav','-filter_complex',fc.rstrip(';'),'-map',f'[{last}]','-map','[a]',
 '-c:v','libx264','-crf','16','-preset','veryfast','-g','15','-pix_fmt','yuv420p','-c:a','pcm_s16le','-f','mov',mid.replace('.mp4','.mov')],check=True)
mid=mid.replace('.mp4','.mov'); ends=st[1:]+[T] if len(st)==len(p) else st[1:]
for i in range(len(p)):
    a=round(st[i]*FPS); b=round(ends[i]*FPS)
    subprocess.run(['ffmpeg','-y','-v','error','-ss',f'{a/FPS:.5f}','-i',mid,'-frames:v',str(b-a),'-t',f'{(b-a)/FPS:.5f}',
      '-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-video_track_timescale','30000',f'{outd}/조각/{i+1:03d}.mp4'],check=True)
os.remove(mid); print('pieces',len(p))
