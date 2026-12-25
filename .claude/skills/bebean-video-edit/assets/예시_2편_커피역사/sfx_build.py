# 2편 효과음: 지도 장면·사진·초상·7알이 나타나는 순간에 놓고 섞는다. 결과: 효과음트랙.wav, 효과음목록.txt, 섞은소리.wav
import json, sys, os, numpy as np, soundfile as sf, pyloudnorm as pyln
os.environ['NOSUB'] = '1'
import overlay as o
SR = 48000; D = '/home/user/BEBEAN/효과음/v1/'; TARGET = float(sys.argv[1]) if len(sys.argv) > 1 else -32.0
ev = [(a, 'screen') for a, b, _ in o.MAPS] + [(s[0], 'card') for s in o.SIDE] + [(f[0], 'card') for f in o.FULL] + [(123.6, 'number')]
ev.sort(); sel = []
for t, k in ev:
    if sel and t - sel[-1][0] < 1.0: continue   # 바로 붙은 것은 앞의 것만
    sel.append([t, k])
CYC = ['photo', 'bar', 'memo']; ci = 0
for e in sel:
    if e[1] == 'card': e[1] = CYC[ci % 3]; ci += 1
N = {'screen': 4, 'bar': 4, 'photo': 4, 'number': 6, 'memo': 3}; cnt = {k: 0 for k in N}
voice, sr = sf.read('../01_받아쓰기/음성_48k.wav'); assert sr == SR
if voice.ndim == 1: voice = np.stack([voice, voice], 1)
L = len(voice); track = np.zeros_like(voice); meter = pyln.Meter(SR, block_size=0.05); vm = pyln.Meter(SR)
rows = []; diff = []
for t, k in sel:
    cnt[k] += 1; f = f"{k}_{(cnt[k]-1) % N[k] + 1}.wav"; x, s2 = sf.read(D + f); x = x if x.ndim == 2 else np.stack([x, x], 1)
    pk = int(np.argmax(np.abs(x).max(1))) / SR
    st = max(0, t - 0.01 if k == 'number' else t + 0.06 - pk)
    x = x * 10 ** ((TARGET - meter.integrated_loudness(x)) / 20)
    a = int(st * SR); n = min(len(x), L - a); track[a:a + n] += x[:n]
    w = voice[max(0, a - SR // 2): a + SR]; lv = vm.integrated_loudness(w)
    if np.isfinite(lv): diff.append(lv - TARGET)
    rows.append((t, k, f))
sf.write('효과음트랙.wav', track, SR, subtype='PCM_24'); sf.write('섞은소리.wav', voice + track, SR, subtype='PCM_24')
open('효과음목록.txt', 'w').write('\n'.join(f"{int(t//60)}:{t%60:05.2f}\t{k}\t{f}" for t, k, f in rows))
from collections import Counter
print(len(rows), '개', dict(Counter(k for _, k, _ in rows)), '10분당', round(len(rows) / 350.93 * 600))
print('연달아 같은 종류:', sum(1 for i in range(1, len(rows)) if rows[i][1] == rows[i-1][1]))
print('목소리가 효과음보다 큰 정도(dB): 최소 %.1f 중간 %.1f (비교한 곳 %d)' % (min(diff), np.median(diff), len(diff)))
print('목소리 전체 %.1f LUFS, 섞은 소리 %.1f LUFS, 섞은 소리 최고점 %.3f' % (vm.integrated_loudness(voice), vm.integrated_loudness(voice + track), np.abs(voice + track).max()))
