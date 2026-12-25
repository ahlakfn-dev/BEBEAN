# 2편(커피와 형벌의 역사) 화면: 얼굴은 왼쪽, 자료사진은 오른쪽. 전체화면 자료. 자막은 맨 위.
# 사용: overlay.py pipe 길이초 | ffmpeg ...   /   overlay.py still 출력폴더 t1 t2 ...   /   overlay.py zoomexpr
import sys, os, math
from PIL import Image, ImageDraw, ImageFont
from scenes import SCENES

W, H, FPS = 1920, 1080, 30
FD = '/usr/local/share/fonts/pretendard/'
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '03_그래픽', '사진')
INK = (17, 17, 17); DARK = (70, 70, 68); LG = (200, 200, 196); BG = (246, 245, 241)
NOSUB = os.environ.get('NOSUB') == '1'
_f = {}
def font(w, s):
    if (w, s) not in _f: _f[(w, s)] = ImageFont.truetype(FD + f'Pretendard-{w}.otf', s)
    return _f[(w, s)]
def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

# ---- 자막
CUES = [(float(a), float(b), t) for a, b, t in (l.split('|') for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cues_final.txt')).read().strip().split('\n'))]
_subc = {}
def sub_img(t):
    if t not in _subc:
        f = font('Bold', 44); tw = font('Bold', 44).getlength(t); bw = int(max(760, tw + 120))
        im = Image.new('RGBA', (bw, 76), (255, 255, 255, 240)); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, bw - 1, 75), outline=LG + (255,)); d.rectangle((0, 0, 8, 75), fill=INK + (255,))
        d.text((bw / 2 - tw / 2 + 4, 12), t, font=f, fill=INK + (255,))
        _subc[t] = im
    return _subc[t]
def cue_at(t):
    for a, b, s in CUES:
        if a <= t < b: return s
    return None

# ---- 자료 판
SIDE_BOX = (1010, 80, 1860, 905)      # 오른쪽 자료가 들어갈 수 있는 최대 영역
M = 14
_src = {}
def src(key):
    if key not in _src: _src[key] = Image.open(os.path.join(PH, key + '.jpg')).convert('RGB')
    return _src[key]
def crop_frac(im, c):
    if not c: return im
    w, h = im.size; return im.crop((int(c[0] * w), int(c[1] * h), int(c[2] * w), int(c[3] * h)))
_panelc = {}
def side_layout(sc):
    """판 크기와 사진 자리(고정)를 정한다"""
    k = id(sc)
    if k in _panelc: return _panelc[k]
    im = crop_frac(src(sc['key']), sc.get('crop'))
    lab = sc.get('label'); labh = 104 if lab else 0
    maxw = SIDE_BOX[2] - SIDE_BOX[0] - 2 * M; maxh = SIDE_BOX[3] - SIDE_BOX[1] - 2 * M - labh
    r = min(maxw / im.width, maxh / im.height); iw, ih = int(im.width * r), int(im.height * r)
    pw = max(iw + 2 * M, 560 if lab else 0); ph = ih + 2 * M + labh
    x1 = SIDE_BOX[2]; x0 = x1 - pw; y0 = SIDE_BOX[1] + (SIDE_BOX[3] - SIDE_BOX[1] - ph) // 2
    big = im.resize((int(iw * 1.08), int(ih * 1.08)), Image.LANCZOS)
    _panelc[k] = dict(x0=x0, y0=y0, pw=pw, ph=ph, iw=iw, ih=ih, big=big, labh=labh)
    return _panelc[k]
def kb(big, iw, ih, p):
    """천천히 커지는 사진(1.00→1.06). p: 0~1"""
    z = 1.0 + 0.06 * p; cw, ch = big.width / z, big.height / z
    cx, cy = big.width / 2, big.height / 2
    return big.resize((iw, ih), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
def draw_side(canvas, sc, t):
    L = side_layout(sc); a = ease((t - sc['t0']) / 0.3) * ease((sc['t1'] - t) / 0.15)
    if a <= 0: return None
    dy = int(24 * (1 - ease((t - sc['t0']) / 0.3)))
    p = Image.new('RGBA', (L['pw'], L['ph']), (255, 255, 255, 255)); d = ImageDraw.Draw(p)
    d.rectangle((0, 0, L['pw'] - 1, L['ph'] - 1), outline=LG + (255,))
    pr = (t - sc['t0']) / max(0.1, sc['t1'] - sc['t0'])
    p.paste(kb(L['big'], L['iw'], L['ih'], pr), ((L['pw'] - L['iw']) // 2, M))
    if sc.get('label'):
        y = M + L['ih'] + 14
        d.rectangle((M, y + 6, M + 7, y + 78), fill=INK + (255,))
        d.text((M + 26, y), sc['label'], font=font('ExtraBold', 42), fill=INK + (255,))
        if sc.get('sub'): d.text((M + 26, y + 52), sc['sub'], font=font('Medium', 25), fill=DARK + (255,))
    if a < 1: p.putalpha(p.getchannel('A').point(lambda v: int(v * a)))
    canvas.alpha_composite(p, (L['x0'], L['y0'] + dy))
    return (L['x0'], L['y0'], L['x0'] + L['pw'], L['y0'] + L['ph'])
_fullc = {}
def draw_full(canvas, sc, t):
    k = id(sc)
    if k not in _fullc:
        im = crop_frac(src(sc['key']), sc.get('crop')); r = max(W / im.width, H / im.height) * 1.08
        _fullc[k] = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    big = _fullc[k]; pr = (t - sc['t0']) / max(0.1, sc['t1'] - sc['t0'])
    z = 1.0 + 0.07 * pr; cw, ch = W * 1.08 / z, H * 1.08 / z
    fx, fy = sc.get('focus', (0.5, 0.5)); cx = cw / 2 + (big.width - cw) * fx; cy = ch / 2 + (big.height - ch) * fy
    fr = big.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)).convert('RGBA')
    canvas.paste(fr, (0, 0))
    if sc.get('label'):
        f = font('Bold', 30); tw = f.getlength(sc['label']); d = ImageDraw.Draw(canvas)
        d.rectangle((40, 38, 40 + tw + 44, 38 + 54), fill=(255, 255, 255, 240)); d.rectangle((40, 38, 46, 92), fill=INK + (255,))
        d.text((66, 46), sc['label'], font=f, fill=INK + (255,))
    return (0, 0, W, H)

def frame(t):
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0)); boxes = []
    for sc in SCENES:
        if sc['t0'] <= t < sc['t1']:
            b = draw_full(canvas, sc, t) if sc['mode'] == 'full' else draw_side(canvas, sc, t)
            if b: boxes.append((sc['mode'], b))
    s = None if NOSUB else cue_at(t)
    if s:
        im = sub_img(s); canvas.alpha_composite(im, (W // 2 - im.width // 2, 944))
    return canvas, boxes, s

# ---- 바탕 영상 확대(자료가 옆에 뜰 때만 1.4배, 얼굴은 왼쪽)
def zoom_spans():
    sp = []
    for sc in SCENES:
        if sc['mode'] != 'side': continue
        if sp and sc['t0'] - sp[-1][1] < 1.6: sp[-1][1] = sc['t1']
        else: sp.append([sc['t0'], sc['t1']])
    return sp
def zoom_e(t):
    D = 0.4
    for a, b in zoom_spans():
        if a - 0.1 <= t <= b + D:
            x = min((t - (a - 0.1)) / D, (b + D - t) / D, 1.0); x = max(0.0, x); return x * x * (3 - 2 * x)
    return 0.0
def zoom_expr():
    D = 0.4; terms = []
    for a, b in zoom_spans():
        a2 = a - 0.1
        terms.append(f"clip((t-{a2:.3f})/{D},0,1)-clip((t-{b:.3f})/{D},0,1)")
    return "+".join(terms)

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'pipe':
        n = int(float(sys.argv[2]) * FPS); t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0; out = sys.stdout.buffer
        for i in range(n):
            out.write(frame(t0 + i / FPS)[0].tobytes())
    elif mode == 'zoomexpr':
        print(zoom_expr())
    elif mode == 'still':
        od = sys.argv[2]; os.makedirs(od, exist_ok=True)
        for ts in sys.argv[3:]:
            frame(float(ts))[0].save(f"{od}/ov_{float(ts):07.2f}.png")
