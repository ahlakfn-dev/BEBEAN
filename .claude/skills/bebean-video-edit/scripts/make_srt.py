# cues_final.txt (시작|끝|문장) → .srt
# 사용: make_srt.py cues_final.txt 출력.srt [영상길이초]
import sys
def ts(x):
    ms=round(x*1000); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000); return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
END=float(sys.argv[3]) if len(sys.argv)>3 else 9e9
L=[l.split("|") for l in open(sys.argv[1],encoding="utf-8").read().strip().split("\n")]
open(sys.argv[2],"w",encoding="utf-8").write("\n".join(f"{i}\n{ts(float(a))} --> {ts(min(float(b),END))}\n{t}\n" for i,(a,b,t) in enumerate(L,1)))
print(len(L),"줄")
