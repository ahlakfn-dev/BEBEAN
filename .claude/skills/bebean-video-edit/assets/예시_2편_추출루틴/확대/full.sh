cd /home/user/BEBEAN/작업/05_확대; S=/tmp/claude-0/s/788038168476/scratchpad; V=$1; SP=21859; V=$1; mkdir -p $S/zc_$V
P="0 5465
5465 10930
10930 16395
16395 21859
21859 27347
27347 32835
32835 38323
38323 43809"
echo "$P" | xargs -P3 -L1 bash -c 'python3 render.py $0 $1 '$S/zc_$V'/$(printf %05d $0).mp4'
j(){ (cd $S/zc_$V; for f in $2; do echo "file '$S/zc_$V/$f.mp4'"; done > l$1.txt); ffmpeg -v error -y -f concat -safe 0 -i $S/zc_$V/l$1.txt -ss $3 -t $4 -i $S/full.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart /home/user/BEBEAN/완성/추출루틴_확대_${V}_$1부.mp4; }
j 1 "00000 05465 10930 16395" 0 728.633; j 2 "21859 27347 32835 38323" 728.63333 731.667; echo DONE
