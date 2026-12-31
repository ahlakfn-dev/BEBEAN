# 전체 렌더: 장면별 그림 → 1부/2부에 얹고 자막을 맨 위에
cd /home/user/BEBEAN; S=/tmp/claude-0/s/788038168476/scratchpad; G=작업/04_그래픽; V=$1; SP=21859
mkdir -p $S/pan; [ -n "$2" ] && for x in $2; do rm -rf $S/pan/$x; done
node -e "
const fs=require('fs');global.document={getElementById:()=>({getContext:()=>({})})};global.window={};
const src=fs.readFileSync('$G/lib.js','utf8')+fs.readFileSync('$G/scenes.js','utf8')+fs.readFileSync('$G/scenes2.js','utf8');
const SC=new Function(src+';return SC')();const L=Object.entries(SC).map(([n,v])=>[n,Math.ceil(v.a*30)/30,Math.floor(v.b*30)/30]).sort((a,b)=>a[1]-b[1]);
fs.writeFileSync('$G/시간표.txt',L.map(v=>v.join(' ')).join('\n')+'\n')"
sort -k1 $G/시간표.txt | awk '{print $1,$2,$3}' | while read n a b; do [ -d $S/pan/$n ] || echo $n $a $b; done | xargs -P4 -L1 bash -c 'node '$G'/shot.js $0 '$S'/pan/$0 range $1 $2'
python3 - <<P
import os
S='$S/';L=[l.split() for l in open('$G/시간표.txt')];SP=$SP;E=43809
from PIL import Image
Image.new('RGBA',(640,860)).save(S+'blank.png')
m={}
for n,a,b in L:
    f=round(float(a)*30)
    for i,p in enumerate(sorted(os.listdir(S+'pan/'+n))):
        assert f+i not in m,(n,f+i); m[f+i]=f'{S}pan/{n}/{p}'
for k,(x,y) in enumerate([(0,SP),(SP,E)],1):
    d=S+f'trk{k}';os.system('rm -rf '+d);os.mkdir(d)
    for j in range(x,y):os.symlink(m.get(j,S+'blank.png'),f'{d}/{j-x:05d}.png')
print(len(m),'그래픽 프레임')
P
O=완성/추출루틴_컷편집_v2_틈정리.mp4
r(){ a=$(python3 -c "print($1/30)"); X="if(between(n+$1\\,39780\\,40690)\\,1322\\,20)"; python3 작업/03_자막/burn.py $1 $2 | ffmpeg -v error -y -ss $(python3 -c "print(max(0,$1/30-0.004 if $1 else 0))") -i $O -f rawvideo -pix_fmt rgba -s 1920x84 -framerate 30 -i - -framerate 30 -i $S/trk$3/%05d.png -ss $a -i $S/full.wav -filter_complex "[0:v]setpts=PTS-STARTPTS[a];[a][2:v]overlay=x='$X':y=30:eval=frame[b];[b][1:v]overlay=0:940,format=yuv420p[v]" -map "[v]" -map 3:a -frames:v $(($2-$1)) -t $(python3 -c "print(($2-$1)/30)") -c:v libx264 -preset veryfast -crf 20 -maxrate 3600k -bufsize 7200k -r 30 -c:a aac -b:a 192k -movflags +faststart 완성/추출루틴_그래픽_${V}_$3부.mp4; }
r 0 $SP 1 & r $SP 43809 2 & wait; echo DONE; ls -la 완성/*그래픽_${V}*
