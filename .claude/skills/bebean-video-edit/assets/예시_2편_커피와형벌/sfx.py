# 자료가 뜨는 순간마다 효과음을 놓고 목소리와 섞는다. 결과: 효과음트랙.wav, 섞은소리.wav, 효과음목록.txt
import numpy as np, soundfile as sf, pyloudnorm as pyln
from scenes import SCENES
SR = 48000; D = '../../효과음/v2/'; TARGET = -32.0
voice, sr = sf.read('../01_받아쓰기/음성_48k.wav'); assert sr == SR
track = np.zeros_like(voice); meter = pyln.Meter(SR, block_size=0.05)
N = {'screen': 4, 'photo': 4, 'memo': 3, 'bar': 4}; cnt = {k: 0 for k in N}; rows = []; prev = None
for i, s in enumerate(sorted(SCENES, key=lambda s: s['t0'])):
    if s['mode'] == 'full': k = 'screen' if prev != 'screen' else 'bar'
    else:
        k = ['photo', 'memo', 'bar'][i % 3]
        if k == prev: k = 'photo' if k != 'photo' else 'memo'
    prev = k; cnt[k] += 1; f = f"{k}_{(cnt[k]-1) % N[k] + 1}.wav"
    x, _ = sf.read(D + f); x = x if x.ndim == 2 else np.stack([x, x], 1)
    pk = int(np.argmax(np.abs(x).max(1))) / SR; st = max(0, s['t0'] + 0.08 - pk)
    x = x * 10 ** ((TARGET - meter.integrated_loudness(x)) / 20)
    a = int(st * SR); n = min(len(x), len(voice) - a); track[a:a+n] += x[:n]
    # 그 자리 목소리 크기(앞뒤 1.5초)와 비교
    va = voice[max(0, a - SR * 3 // 2): a + SR * 3 // 2]; vl = meter.integrated_loudness(va); sl = meter.integrated_loudness(x)
    rows.append((s['t0'], k, f, vl - sl))
mix = voice + track; print('최고점', round(20 * np.log10(np.abs(mix).max()), 2), 'dBFS')
sf.write('효과음트랙.wav', track, SR, subtype='PCM_24'); sf.write('섞은소리.wav', mix, SR, subtype='PCM_24')
open('효과음목록.txt', 'w').write('\n'.join(f"{int(t//60)}:{t%60:05.2f}\t{k}\t{f}\t목소리가 {d:.1f}dB 큼" for t, k, f, d in rows))
ds = sorted(d for *_, d in rows)
print(len(rows), '개 · 목소리-효과음 차이 최소', round(ds[0], 1), 'dB · 중간', round(ds[len(ds)//2], 1), 'dB · 연달아 같은 종류', sum(1 for i in range(1, len(rows)) if rows[i][1] == rows[i-1][1]))
