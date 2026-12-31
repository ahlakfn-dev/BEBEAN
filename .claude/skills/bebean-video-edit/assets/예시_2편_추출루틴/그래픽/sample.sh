# 샘플 5개: 이름 장면 시작 끝 패널x
cd /home/user/BEBEAN; S=/tmp/claude-0/s/788038168476/scratchpad; G=작업/04_그래픽
one(){ n=$1; sc=$2; a=$3; b=$4; x=$5; N=$(python3 -c "print(round(($b-$a)*30))"); F=$(python3 -c "print(round($a*30))")
 rm -rf $S/pf_$n; node $G/shot.js $sc $S/pf_$n range $a $b || return 1
 python3 작업/03_자막/burn.py $F $((F+N)) | ffmpeg -v error -y -ss $(python3 -c "print($a-.004)") -i 완성/추출루틴_컷편집_v2_틈정리.mp4 -f rawvideo -pix_fmt rgba -s 1920x84 -framerate 30 -i - -framerate 30 -i $S/pf_$n/%05d.png -ss $a -i $S/full.wav -filter_complex "[0:v]setpts=PTS-STARTPTS[v0];[v0][2:v]overlay=$x:30[v1];[v1][1:v]overlay=0:940,format=yuv420p[v]" -map "[v]" -map 3:a -frames:v $N -t $(python3 -c "print($N/30)") -c:v libx264 -preset fast -crf 19 -r 30 -c:a aac -b:a 192k -ar 48000 $S/smp_$n.mp4; echo $n $N; }
