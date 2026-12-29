# 말 덩어리 컷 → 소리 정리 → 자막 시각 → 1229 스타일 렌더. 저장소 맨 위에서: python3 -I 작업/08_검은화면자막/build.py
import json, subprocess, sys, unicodedata
import numpy as np, soundfile as sf
D = '작업/08_검은화면자막'
JOBS = {
 'new1': ('원본/20261229_233716.mp4', '완성/편집_v1_도징량_검은화면.mp4'),
 'new2': ('원본/20261229_233938.mp4', '완성/편집_v1_분쇄도_검은화면.mp4'),
}
for key, (src, out) in JOBS.items():
    spec = json.load(open(f'{D}/{key}.json'))
    chunks = {int(k): v for k, v in spec['chunks'].items()}
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-vn','-ac','2','-ar','48000','-af','highpass=f=80,afftdn=nr=18:nf=-40:tn=1',f'{D}/{key}_clean.wav'], check=True)
    a, sr = sf.read(f'{D}/{key}_clean.wav')
    parts, spans, pos = [], {}, 0
    for k in sorted(chunks):
        s, e = chunks[k]
        x = a[int(s*sr):int(e*sr)].copy()
        f = int(.008*sr); ramp = np.linspace(0, 1, f)[:, None]
        x[:f] *= ramp; x[-f:] *= ramp[::-1]
        spans[k] = (s, e, pos/sr); pos += len(x); parts.append(x)
    dur = pos/sr
    sf.write(f'{D}/{key}_cut.wav', np.concatenate(parts), sr)
    # 1229 영상 크기(-6.6 LUFS)에 맞춤
    base = 'acompressor=threshold=-22dB:ratio=3:attack=5:release=80,volume={g}dB,alimiter=limit=0.75:attack=3:release=40:level=false'
    g = 14.0
    for _ in range(4):
        subprocess.run(['ffmpeg','-v','error','-y','-i',f'{D}/{key}_cut.wav','-af',base.format(g=g),'-ar','48000',f'{D}/{key}_mix.wav'], check=True)
        r = subprocess.run(['ffmpeg','-nostats','-i',f'{D}/{key}_mix.wav','-af','ebur128','-f','null','-'], capture_output=True, text=True).stderr
        I = float(r.split('Summary:')[1].split('I:')[1].split('LUFS')[0])
        if abs(I+6.8) < 0.4: break
        g += min(4, (-6.8-I)*1.4)
    cues = []
    for k, t, text in spec['cues']:
        s, e, o = spans[k]
        cues.append([o if t is None else o + t - s, None, text])
    for i, c in enumerate(cues):
        c[1] = cues[i+1][0] if i+1 < len(cues) else dur
    wlen = lambda t: sum(1 if '가' <= ch <= '힣' else .5 for ch in t)
    bad = [(c[2], round(c[1]-c[0],2), wlen(c[2])) for c in cues if c[1]-c[0] < .83 or wlen(c[2]) > 22 or wlen(c[2])/(c[1]-c[0]) > 12 or c[2][-1] in '.,']
    print(key, 'dur', round(dur,2), 'gain', round(g,1), 'LUFS', I, 'cues', len(cues), '규칙 위반', bad)
    json.dump({'audio': f'{D}/{key}_mix.wav', 'dur': dur, 'cues': cues}, open(f'{D}/{key}_timeline.json','w'), ensure_ascii=False)
    if '--check' not in sys.argv:
        subprocess.run(['python3', f'{D}/render.py', f'{D}/{key}_timeline.json', out], check=True)
