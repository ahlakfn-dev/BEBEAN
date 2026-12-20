# $1 영상 $2 시작초(라벨용) $3 출력 접두어 — 2초마다 한 장, 5x6 모음(1장=60초)
ffmpeg -v error -y -i "$1" -vf "fps=0.5,scale=384:216,drawtext=fontfile=/usr/local/share/fonts/pretendard/Pretendard-Bold.otf:text='%{eif\:floor(($2+t)/60)\:d}\:%{eif\:mod(floor($2+t),60)\:d\:2}':fontsize=26:fontcolor=yellow:box=1:boxcolor=black,tile=5x6" -q:v 4 "$3_%02d.jpg"
