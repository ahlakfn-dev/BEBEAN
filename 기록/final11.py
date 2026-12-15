# 모자이크한 컷 위에 지도 그래픽 2개를 끼우고 자막을 맨 위에 얹어 완성본을 만든다
# 쓰기: python3 final9.py <화면.mp4> <out.mp4> [시작초 길이초]
import json,sys,subprocess
FPS=30000/1001; D='작업/컷v7'
src,out=sys.argv[1:3]
S=json.load(open('작업/자막v11/자막_v11.json')); p=json.load(open(f'{D}/pieces.json')); st=json.load(open(f'{D}/timeline.json'))['starts']
def tc(f): t=f/FPS; return '%d:%02d:%05.2f'%(t//3600,t//60%60,t%60)
with open('작업/완성v11/자막.ass','w') as f:
    f.write('''[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: S,Pretendard SemiBold,56,&H00000000,&H00000000,&H00FFFFFF,&H00FFFFFF,0,0,0,0,100,100,0,0,3,10,0,2,40,40,64,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
''')
    for a,b,c in S: f.write(f'Dialogue: 0,{tc(a)},{tc(b)},S,,0,0,0,,{c}\n')
cards=[(st[i],x['d']) for i,x in enumerate(p) if x['k']=='card']
maps=['작업/지도/지도1_향동.mp4','작업/지도/지도2_밤리단길.mp4']
fc="[0:v]null[c];[3:a][4:a]amix=inputs=2:normalize=0,alimiter=limit=0.7:level=false[a];"; last='c'
for i,((t,d),m) in enumerate(zip(cards,maps)):
    t=round(t*FPS)/FPS
    fc+=f"[{i+1}:v]setpts=PTS+{t:.5f}/TB[m{i}];[{last}][m{i}]overlay=eof_action=pass:enable='between(t,{t-0.001:.5f},{t+d-0.005:.5f})'[v{i}];"; last=f'v{i}'
fc+=f"[{last}]ass=작업/완성v11/자막.ass:fontsdir=/usr/local/share/fonts/pretendard[v]"
rng=['-ss',sys.argv[3],'-t',sys.argv[4]] if len(sys.argv)>4 else []
cmd=['ffmpeg','-y','-v','error','-i',src]+sum([['-i',m] for m in maps],[])+['-i',f'{D}/소리_맞춤.wav','-i','작업/완성v11/효과음트랙.wav','-filter_complex',fc,'-map','[v]','-map','[a]',
 '-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-video_track_timescale','30000','-movflags','+faststart']+rng+[out]
print(cards); subprocess.run(cmd,check=True)
