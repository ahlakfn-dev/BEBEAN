#!/bin/bash
# render.sh 시작초 길이초 출력파일 [소리파일]
cd "$(dirname "$0")"; SS=$1; DUR=$2; OUT=$3
E=$(python3 overlay.py zoomexpr | sed "s/(t-/(t+$SS-/g")
# e: 0~1(부드럽게), z=1+0.4e, 얼굴(원본 가로 50%)을 화면 960→672 위치로
FC="[0:v]setpts=PTS-STARTPTS,scale=w='2*trunc(960*(1+0.4*(st(0,clip($E,0,1))*0+ld(0)*ld(0)*(3-2*ld(0)))))':h='2*trunc(540*(1+0.4*(st(0,clip($E,0,1))*0+ld(0)*ld(0)*(3-2*ld(0)))))':eval=frame:flags=bicubic,crop=1920:1080:x='max(0,min(iw-1920,iw/2-960+288*(iw/1920-1)/0.4))':y='(ih-1080)*0.05',setsar=1[b];[b][1:v]overlay=0:0:shortest=1,format=yuv420p[v]"
python3 overlay.py pipe $DUR $SS | ffmpeg -v error -y -ss $SS -t $DUR -i ../../원본/컷편집본.mp4 -f rawvideo -pix_fmt rgba -s 1920x1080 -framerate 30 -i - -filter_complex "$FC" -map "[v]" -map 0:a -c:v libx264 -preset medium -crf 18 -profile:v high -r 30 -c:a aac -b:a 192k -movflags +faststart "$OUT"
