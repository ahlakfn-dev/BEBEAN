"""편집실(캡컷처럼 고치는 웹 화면) 재료 만들기.

쓰는 법:
  python make_editor.py 버전 자막없는.mp4 섞은소리.wav cues_final.txt 효과음목록.txt cuts.json 출력폴더

출력폴더에 index.html(assets/편집실에서 복사), data.json, preview.mp4(960x540 저화질)를 만든다.
"""
import json, shutil, subprocess, sys
from pathlib import Path

ver, video, audio, cues_txt, sfx_txt, cuts_json, out = sys.argv[1:8]
out = Path(out); out.mkdir(parents=True, exist_ok=True)
FPS = 30

cues = []
for i, line in enumerate(l for l in Path(cues_txt).read_text(encoding="utf-8").splitlines() if l.strip()):
    a, b, t = line.split("|", 2)
    cues.append({"id": f"c{i+1:03d}", "a": float(a), "b": float(b), "t": t})

sfx = []
for line in Path(sfx_txt).read_text(encoding="utf-8").splitlines():
    p = line.split("\t")
    if len(p) < 2 or ":" not in p[0]:
        continue
    m, s = p[0].split(":")
    sfx.append({"t": round(int(m) * 60 + float(s), 2), "k": p[1]})

seams, acc = [], 0
for a, b in json.load(open(cuts_json)):
    acc += round((b - a) * FPS)
    seams.append(round(acc / FPS, 3))
seams.pop()  # 마지막 경계 = 영상 끝이라 뺀다
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                           capture_output=True, text=True, check=True).stdout)
for c in cues:
    c["b"] = min(c["b"], round(dur, 2))

json.dump({"version": ver, "dur": round(dur, 2), "cues": cues, "sfx": sfx, "seams": seams},
          open(out / "data.json", "w", encoding="utf-8"), ensure_ascii=False)
shutil.copy(Path(__file__).resolve().parent.parent / "assets/편집실/index.html", out / "index.html")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-i", audio, "-map", "0:v", "-map", "1:a",
                "-vf", "scale=960:540", "-c:v", "libx264", "-b:v", "330k", "-preset", "veryfast",
                "-movflags", "+faststart", "-c:a", "aac", "-b:a", "80k", "-ac", "1",
                str(out / "preview.mp4")], check=True)
print(f"자막 {len(cues)} · 효과음 {len(sfx)} · 컷 경계 {len(seams)} · 길이 {dur:.2f}초")
