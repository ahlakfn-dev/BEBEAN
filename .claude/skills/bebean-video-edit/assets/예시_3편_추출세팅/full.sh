# full.sh 결과.mp4 : 12조각을 4개씩 동시에 → 잇기 → 소리는 컷확정본 그대로
cd /home/user/BEBEAN; S=/tmp/claude-0/s/702362075120/scratchpad; D=$S/v5${NOSUB:+n}; mkdir -p $D
python3 -c "
import sys;sys.path.insert(0,'작업/05_확대');import zooms;N=zooms.NF;K=12;B=[round(N*i/K) for i in range(K+1)]
for a,b in zip(B,B[1:]):print(a,b)" > $D/p.txt
while read a b; do [ -f $D/$a.mp4 ] || echo $a $b $D/$a.mp4; done < $D/p.txt | xargs -r -P4 -L1 python3 작업/06_진행순서/render.py || exit 1
awk -v d=$D '{print "file \x27" d "/" $1 ".mp4\x27"}' $D/p.txt > $D/l.txt
ffmpeg -v error -y -f concat -safe 0 -i $D/l.txt -i "${WAV:-작업/02_컷/목소리_v5.wav}" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart "$1" && ls -l "$1" && echo 끝
