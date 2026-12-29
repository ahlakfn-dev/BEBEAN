# 1229 스타일: 검은 화면 2160x3840 30fps + 회색 둥근 상자(128) 안 검정 나눔고딕 87px
# 사용: python3 render.py 이름.json 출력.mp4   (json: {"audio":wav, "dur":초, "cues":[[시작,끝,글자],...]})
import json, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 2160, 3840, 30
FONT = ImageFont.truetype('/usr/local/share/fonts/nanum/NanumGothic-Regular.ttf', 87)

def frame(text):
    im = Image.new('RGB', (W, H), (0, 0, 0))
    if text:
        w = round(FONT.getlength(text) + 92)
        x = (W - w) // 2
        big = Image.new('L', (w * 4, 175 * 4), 0)
        ImageDraw.Draw(big).rounded_rectangle([0, 0, w * 4 - 1, 175 * 4 - 1], 35 * 4, fill=255)
        im.paste((128, 128, 128), (x, 2618), big.resize((w, 175), Image.LANCZOS))
        ImageDraw.Draw(im).text((x + 46, 2661), text, font=FONT, fill=(0, 0, 0))
    return im

if __name__ == '__main__':
    d = json.load(open(sys.argv[1]))
    n = round(d['dur'] * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
        '-r', str(FPS), '-i', '-', '-i', d['audio'], '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16',
        '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
        '-c:a', 'aac', '-aac_coder', 'fast', '-b:a', '256k', '-shortest', '-movflags', '+faststart', sys.argv[2]], stdin=subprocess.PIPE)
    cache = {}
    for i in range(n):
        t = i / FPS
        text = next((c[2] for c in d['cues'] if c[0] <= t + 1e-6 < c[1]), '')
        if text not in cache:
            cache[text] = frame(text).tobytes()
        p.stdin.write(cache[text])
    p.stdin.close()
    sys.exit(p.wait())
