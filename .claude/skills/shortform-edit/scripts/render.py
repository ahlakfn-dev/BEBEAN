#!/usr/bin/env python3
"""4K 원본 위에 그래픽을 얹어 전체 렌더 (네 조각 동시). 소리는 원본 그대로 복사.
사용: render.py 원본.mp4 설정.json 디자인 출력.mp4 임시폴더"""
import sys,json,subprocess as sp,os
V,C,K,O,T=sys.argv[1:6];assert not os.path.exists(O),'같은 이름이 이미 있음'
os.makedirs(T,exist_ok=True);H=os.path.dirname(os.path.abspath(__file__))+'/hud.py'
q=lambda e:sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries',e,'-of','csv=p=0',V],text=True).strip().strip(',')
n=int(q('stream=nb_frames'));w=int(q('stream=width'));k=w//1080;y,h=json.load(open(C))['band'];N=4;ps=[]
for i in range(N):
    a,b=n*i//N,n*(i+1)//N
    g=sp.Popen([sys.executable,H,'pipe',C,K,str(a),str(b),str(k)],stdout=sp.PIPE)
    ps.append((g,sp.Popen(['ffmpeg','-v','error','-y','-ss',f'{max(0,a-30)/30:.5f}','-copyts','-i',V,'-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{h*k}','-r','30','-i','-','-filter_complex',f'[0:v]trim=start={max(0,a-.25)/30:.5f},setpts=N/30/TB[v];[v][1:v]overlay=0:{y*k}:format=auto,format=yuv420p[o]','-map','[o]','-frames:v',str(b-a),'-c:v','libx264','-threads','2','-preset','veryfast','-crf','16','-r','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{T}/p{i}.mp4'],stdin=g.stdout)));g.stdout.close()
assert all([f.wait()==0 and g.wait()==0 for g,f in ps])
open(f'{T}/l.txt','w').write(''.join(f"file 'p{i}.mp4'\n" for i in range(N)))
sp.run(['ffmpeg','-v','error','-n','-f','concat','-i',f'{T}/l.txt','-i',V,'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',O],check=True)
print('프레임',n,'배율',k)
