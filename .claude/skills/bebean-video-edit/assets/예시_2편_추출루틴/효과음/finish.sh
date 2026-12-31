# 화면은 그대로 두고 소리만 바꿔 끼운 뒤 검사한다
cd /home/user/BEBEAN; S=/tmp/claude-0/s/788038168476/scratchpad; W=작업/07_효과음; Q=$W/검사_v2; mkdir -p $Q
m(){ O=완성/추출루틴_효과음_v2_순서번호_$1부.mp4; ffmpeg -v error -n -i 완성/추출루틴_진행순서_v4_$1부.mp4 -ss $2 -t $3 -i $W/섞은소리.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart $O
echo "$1부 프레임 $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets,width,height -of csv=p=0 $O) 길이 $(ffprobe -v error -show_entries format=duration -of csv=p=0 $O) 크기 $(stat -c%s $O)"
ffmpeg -v error -y -i $O -ac 1 -ar 8000 -t 60 $S/o$1.wav; ffmpeg -hide_banner -nostats -i $O -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
ffmpeg -v error -y -i $O -an -vf "fps=1/2,scale=240:-1,tile=10x13" -q:v 4 $Q/$1부_%02d.jpg; }
m 1 0 728.633 > $S/f1.txt & m 2 728.63333 731.667 > $S/f2.txt & wait; cat $S/f1.txt $S/f2.txt
python3 - <<'P'
import soundfile as sf,numpy as np
S='/tmp/claude-0/s/788038168476/scratchpad/'
for i in '12':
    a,_=sf.read(S+f'o{i}.wav');b,_=sf.read(S+f'r{i}.wav');n=min(len(a),len(b));f=np.fft.irfft(np.fft.rfft(a[:n],2*n)*np.conj(np.fft.rfft(b[:n],2*n)));k=int(np.argmax(f));k-=2*n*(k>n);print(i+'부 목소리 어긋남',k/8,'ms')
P
