# 클립마다 소리를 뽑아 Whisper(large-v3-turbo)로 단어 시각까지 받아쓴다. 이미 한 건 건너뜀.
import subprocess, glob, os, json, whisper, torch
torch.set_num_threads(4)
m = whisper.load_model('large-v3-turbo', device='cpu')
for f in sorted(glob.glob('원본/*.LRF')):
    n = os.path.basename(f)[:-4]
    out = f'작업/받아쓰기/{n}.json'
    if os.path.exists(out): continue
    wav = f'작업/소리/{n}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vn', '-ac', '1', '-ar', '16000', wav], check=True)
    r = m.transcribe(wav, language='ko', word_timestamps=True, condition_on_previous_text=False, fp16=False,
                     initial_prompt='카페 월간점검 브이로그. 비빈 로스팅 팩토리, 비빈 파트너, 에스프레소 세팅, 그라인더, 추출.')
    json.dump(r, open(out + '.tmp', 'w'), ensure_ascii=False)
    os.rename(out + '.tmp', out)
    print(n, len(r['segments']), flush=True)
print('ALLDONE', flush=True)
