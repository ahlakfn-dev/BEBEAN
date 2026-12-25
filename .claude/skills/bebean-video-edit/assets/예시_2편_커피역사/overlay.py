# 2편 「커피가 퍼지게 된 역사」 그래픽·자막 레이어
# 쓰는 법: python3 overlay.py pipe [끝초] | ffmpeg ...   /   python3 overlay.py still 폴더 t1 t2 ...
# NOSUB=1 이면 자막 없이 그린다(캡컷용)
import sys, os, json, math
import numpy as np
from PIL import Image, ImageDraw
import worldmap as wm
from worldmap import W, H, BG, INK, GRAY, DARK, font, ease, ease_io, Cam, lerp_cam

HERE = os.path.dirname(os.path.abspath(__file__))
PH = os.path.join(HERE, '..', '사진자료')
FPS = 30
NOSUB = os.environ.get('NOSUB') == '1'

# ───────── 장소(경도, 위도) ─────────
ETH = (36.5, 7.5); YEM = (44.2, 15.0); MOCHA = (43.25, 13.32); MECCA = (39.83, 21.42)
KAR = (75.72, 13.42); AMS = (4.9, 52.37); PARIS = (2.35, 48.86); NANTES = (-1.9, 47.1)
JAVA = (106.85, -6.2); SUR = (-55.2, 5.85); CAY = (-52.33, 4.93); BELEM = (-48.5, -1.45)
RIO = (-43.2, -22.9); SAO = (-46.63, -23.55)
R_ETH_YEM = [ETH, (40.5, 12.0), YEM]
R_IND_MECCA = [KAR, (72, 13), (60, 13.5), (50, 12.3), (44.5, 11.6), (43.0, 12.6), (41.0, 17.0), (38.9, 21.3), MECCA]
R_MECCA_YEM = [MECCA, (38.9, 21.0), (40.5, 17.5), (42.6, 14.2), MOCHA]
R_YEM_IND = [MOCHA, (43.6, 12.3), (46, 11.6), (58, 10.5), (70, 11.5), (74.6, 12.9), KAR]
R_YEM_AMS = [MOCHA, (43.6, 12.3), (47, 11.7), (53, 10), (49, -5), (42, -22), (31, -33), (18, -35.5), (6, -20), (-12, -2), (-21, 15), (-15, 36), (-8, 47), (1.5, 51), AMS]
R_AMS_JAVA = [AMS, (1.5, 51), (-8, 47), (-15, 36), (-21, 15), (-12, -2), (6, -20), (18, -35.5), (36, -35), (62, -26), (90, -13), (104, -8.5), JAVA]
R_AMS_SUR = [AMS, (1.5, 51), (-8, 48.5), (-30, 36), (-48, 16), SUR]
R_FRA_CAY = [NANTES, (-8, 44), (-26, 30), (-44, 13), CAY]
R_BEL_CAY = [BELEM, (-47.6, -0.2), (-48.8, 1.6), (-50.3, 3.6), (-51.6, 4.7), CAY]
R_CAY_BEL = R_BEL_CAY[::-1]
R_BEL_RIO = [BELEM, (-46.5, -8), (-44.6, -16), RIO]
R_BEL_SAO = [BELEM, (-48.5, -9), (-48, -17), SAO]

_mapcache = {}
def bmap(cam, hl=(), static=False):
    if static:
        k = (round(cam.lon, 3), round(cam.lat, 3), round(cam.span, 3), tuple(hl))
        if k not in _mapcache:
            if len(_mapcache) > 6: _mapcache.clear()
            _mapcache[k] = wm.base_map(cam, hl)
        return _mapcache[k].copy()
    return wm.base_map(cam, hl)

def camseq(t, keys):
    """keys=[(시각, Cam)...] 사이를 부드럽게 이동. 돌려주는 값 (cam, 멈춰있나)"""
    if t <= keys[0][0]: return keys[0][1], True
    for (t0, c0), (t1, c1) in zip(keys, keys[1:]):
        if t0 <= t < t1:
            if c0 is c1: return c0, True
            return lerp_cam(c0, c1, (t - t0) / (t1 - t0)), False
    return keys[-1][1], True

def prog(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a)))

def place(im, cam, ll, t, t0, text, sub=None, dx=22, dy=0, anchor='lm', size=40, r=11):
    if t < t0: return
    d = ImageDraw.Draw(im); x, y = cam.proj(*ll); a = (t - t0) / 0.3
    wm.dot(d, x, y, r, a)
    off = (1 - ease(a)) * 18
    if text: wm.label(d, x, y + off, text, size=size, dx=dx, dy=dy, anchor=anchor, sub=sub)

def era(im, t, t0, text):
    """왼쪽 위 연대 표시"""
    if t < t0: return
    d = ImageDraw.Draw(im); off = (1 - ease((t - t0) / 0.3)) * 18
    f = font('ExtraBold', 60)
    bb = d.textbbox((90, 96 + off), text, font=f, anchor='lm')
    d.rounded_rectangle([56, bb[1] - 18, bb[2] + 26, bb[3] + 18], 10, fill=(255, 255, 255, 240))
    d.rectangle([56, bb[1] - 18, 66, bb[3] + 18], fill=INK)
    d.text((90, 96 + off), text, font=f, fill=INK, anchor='lm')

def traveler(im, cam, pts, p):
    """사람이 이동한 길: 점선 + 동그란 표시"""
    head = wm.draw_route(im, cam, pts, p, bean_size=0, dashed=True, width=5)
    if 0 < p:
        d = ImageDraw.Draw(im); x, y = head
        d.ellipse([x - 17, y - 17, x + 17, y + 17], fill=(255, 255, 255, 255), outline=INK, width=6)

# ───────── 지도 장면 ─────────
C_W = wm.WORLD
def m1(t):  # 에티오피아 → 예멘
    c2 = Cam(43, 12, 52)
    cam, st = camseq(t, [(20.6, C_W), (21.3, C_W), (22.3, c2), (99, c2)])
    hl = (('Ethiopia',) if t >= 21.4 else ()) + (('Yemen',) if t >= 24.4 else ())
    im = bmap(cam, hl, st)
    wm.draw_route(im, cam, R_ETH_YEM, prog(t, 22.7, 24.7), bean_size=84)
    place(im, cam, ETH, t, 21.5, '에티오피아', sub='커피의 고향', dx=-30, anchor='rm')
    place(im, cam, YEM, t, 24.5, '예멘', sub='처음으로 재배한 곳', dy=-70, dx=10)
    return im

M2_OUT = [[MOCHA, (40, 18), (35, 26), (31.2, 30.0)], [MOCHA, (41, 17), (34, 28), (30, 34), (29, 41)],
          [MOCHA, (48, 12), (60, 16), (72.8, 21.2)], [MOCHA, (52, 13), (56, 24), (51.7, 32.6)],
          [MOCHA, (40, 18), (33, 29), (25, 34), (14, 40), (12.3, 45.4)]]
def m2(t):  # 모카항에서 세계로
    c1 = Cam(45, 15, 34); c2 = Cam(42, 28, 110)
    cam, st = camseq(t, [(39.3, c1), (40.3, c1), (41.5, c2), (99, c2)])
    im = bmap(cam, ('Yemen',), st)
    for i, r in enumerate(M2_OUT):
        wm.draw_route(im, cam, r, prog(t, 41.3 + i * 0.25, 43.3 + i * 0.25), bean_size=56, width=5)
    place(im, cam, MOCHA, t, 39.3, '모카항', sub='예멘', dx=-30, anchor='rm', size=46, r=13)
    return im

def m3(t):  # 인도 → 메카 → 예멘 (바바 부단의 순례길)
    cam = Cam(58, 17, 78)
    hl = ('India',) + (('Saudi Arabia',) if t >= 83.7 else ()) + (('Yemen',) if t >= 86.1 else ())
    im = bmap(cam, hl, True)
    era(im, t, 79.9, '17세기')
    traveler(im, cam, R_IND_MECCA, prog(t, 83.6, 85.3)) if t < 85.3 else wm.draw_route(im, cam, R_IND_MECCA, 1, bean_size=0, dashed=True, width=5)
    if t >= 85.3: traveler(im, cam, R_MECCA_YEM, prog(t, 85.3, 86.9))
    place(im, cam, KAR, t, 80.8, '인도', sub='바바 부단의 고향', dy=-70, dx=-150)
    place(im, cam, MECCA, t, 83.9, '메카', sub='성지순례', dy=-66, dx=-40)
    place(im, cam, MOCHA, t, 86.2, '예멘', sub='돌아오는 길', dx=-30, dy=40, anchor='rm')
    return im

def m4(t):  # 예멘 → 인도 (수염 속 일곱 알)
    c1 = Cam(58, 15, 70); c2 = Cam(76.5, 16, 34)
    cam, st = camseq(t, [(135.0, c1), (142.0, c1), (143.3, c2), (999, c2)])
    im = bmap(cam, ('Yemen', 'India'), st)
    wm.draw_route(im, cam, R_YEM_IND, prog(t, 137.2, 139.8), bean_size=84)
    place(im, cam, MOCHA, t, 135.1, '예멘', dx=-30, dy=-50, anchor='rm')
    if t < 142.0: place(im, cam, KAR, t, 139.6, '인도', dy=-60, dx=-10)
    else:
        txt, sub = ('바바부단기리', '카르나타카주의 산') if t >= 146.3 else ('카르나타카주', '인도 남부')
        place(im, cam, KAR, t, 143.3 if t < 146.3 else 146.3, txt, sub=sub, dx=40, dy=-20, size=46, r=13)
    return im

def m5(t):  # 예멘 → 네덜란드 → 자바
    cam = Cam(40, 9, 215)
    hl = ('Yemen',) + (('Netherlands',) if t >= 167.1 else ()) + (('Indonesia',) if t >= 173.7 else ())
    im = bmap(cam, hl, True)
    wm.draw_route(im, cam, R_YEM_AMS, prog(t, 168.6, 171.4), bean_size=72, done_bean=(t < 171.9))
    if t >= 171.9: wm.draw_route(im, cam, R_AMS_JAVA, prog(t, 171.9, 176.0), bean_size=72)
    place(im, cam, MOCHA, t, 163.9, '예멘', dx=24, dy=-46)
    place(im, cam, AMS, t, 167.2, '네덜란드', sub='17세기 초' if t >= 168.8 else None, dx=26, dy=-50)
    place(im, cam, JAVA, t, 173.8, '자바섬', sub='17세기 말 · 대규모 농장', dx=-30, dy=-70, anchor='rm')
    return im

def m6(t):  # 유럽 → 남미 북쪽
    c1 = Cam(3, 49, 30); c2 = Cam(-27, 24, 125)
    cam, st = camseq(t, [(181.0, c1), (182.2, c1), (184.4, c2), (999, c2)])
    hl = ('Netherlands', 'France') + (('Suriname',) if t >= 187.0 else ())
    im = bmap(cam, hl, st)
    wm.draw_route(im, cam, R_AMS_SUR, prog(t, 184.6, 187.4), bean_size=72)
    wm.draw_route(im, cam, R_FRA_CAY, prog(t, 185.8, 188.9), bean_size=72)
    place(im, cam, AMS, t, 181.0, '네덜란드', dx=26, dy=-6)
    place(im, cam, PARIS, t, 181.3, '프랑스', dx=26, dy=44)
    place(im, cam, SUR, t, 187.1, '수리남', dx=-30, dy=-40, anchor='rm')
    place(im, cam, CAY, t, 188.6, '프랑스령 기아나', dx=30, dy=40)
    era(im, t, 184.7, '18세기')
    return im

C_GUI = Cam(-50.5, 1.6, 30)
def m7(t):  # 파라(벨렝) → 카옌, 장교 파견
    im = bmap(C_GUI, ('Brazil',), True)
    era(im, t, 197.3, '1727년')
    traveler(im, C_GUI, R_BEL_CAY, prog(t, 204.6, 206.6))
    place(im, C_GUI, BELEM, t, 198.6, '그랑파라', sub='브라질 북부 · 포르투갈령', dx=34, dy=30, size=46, r=13)
    place(im, C_GUI, CAY, t, 205.4, '카옌', sub='프랑스령 기아나의 수도', dx=34, dy=-40, size=46, r=13)
    return im

def mP(t):  # 장교 팔레타(초상 자료가 없어 지도 위 이름으로)
    im = bmap(C_GUI, ('Brazil',), True)
    wm.draw_route(im, C_GUI, R_BEL_CAY, 1, bean_size=0, dashed=True, width=5)
    place(im, C_GUI, BELEM, t, 0, '그랑파라', dx=34, dy=30)
    x, y = C_GUI.proj(*CAY); d = ImageDraw.Draw(im)
    d.ellipse([x - 17, y - 17, x + 17, y + 17], fill=(255, 255, 255, 255), outline=INK, width=6)
    wm.label(d, x, y, '카옌', size=46, dx=44, dy=-40)
    return im

def m8(t):  # 카옌 → 파라 → 리우·상파울루
    c2 = Cam(-50, -11.5, 66)
    cam, st = camseq(t, [(296.3, C_GUI), (302.9, C_GUI), (304.3, c2), (999, c2)])
    im = bmap(cam, ('Brazil',), st)
    wm.draw_route(im, cam, R_CAY_BEL, prog(t, 296.9, 299.6), bean_size=84, done_bean=(t < 304.5))
    if t >= 304.5:
        wm.draw_route(im, cam, R_BEL_RIO, prog(t, 304.5, 306.6), bean_size=64)
        wm.draw_route(im, cam, R_BEL_SAO, prog(t, 305.2, 307.6), bean_size=64)
    if t < 302.9:
        place(im, cam, CAY, t, 296.3, '카옌', dx=34, dy=-40, size=46, r=13)
        place(im, cam, BELEM, t, 298.3, '파라', sub='팔레타의 고향', dx=34, dy=30, size=46, r=13)
    else:
        place(im, cam, BELEM, t, 296.3, '파라', dx=30, dy=-30)
        place(im, cam, RIO, t, 306.0, '리우데자네이루', dx=30, dy=-10)
        place(im, cam, SAO, t, 307.0, '상파울루', dx=-30, dy=30, anchor='rm')
    return im

def m9(t):  # 정리: 인도와 브라질
    cam = Cam(15, 8, 215)
    im = bmap(cam, ('India', 'Brazil', 'Yemen'), True)
    wm.draw_route(im, cam, R_YEM_IND, prog(t, 337.0, 338.2), bean_size=60)
    wm.draw_route(im, cam, R_YEM_AMS, prog(t, 338.0, 339.6), bean_size=0)
    wm.draw_route(im, cam, R_FRA_CAY, prog(t, 339.4, 340.6), bean_size=0)
    wm.draw_route(im, cam, [CAY, (-50.5, 2), BELEM, (-46, -9), RIO], prog(t, 340.5, 341.6), bean_size=60)
    place(im, cam, MOCHA, t, 336.8, '예멘', dx=10, dy=-50)
    place(im, cam, KAR, t, 337.0, '인도', dx=26, dy=-46, size=48)
    place(im, cam, (-47, -14), t, 337.5, '브라질', dx=-30, dy=0, anchor='rm', size=48)
    return im

# ───────── 사진 ─────────
_img = {}
def photo(key, bw, bh):
    k = (key, bw, bh)
    if k not in _img:
        fn = None
        for ext in ('.jpg', '.jpeg', '.png'):
            p = os.path.join(PH, key + ext)
            if os.path.exists(p): fn = p
        if not fn: _img[k] = None; print('사진 없음:', key, file=sys.stderr); return None
        im = Image.open(fn).convert('RGB')
        s = min(bw / im.width, bh / im.height)
        _img[k] = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS).convert('RGBA')
    return _img[k]

def card(im, t, t0, key, cap, cx, cy, bw, bh, capsize=30):
    """흰 테두리 사진 + 아래 설명 한 줄. 돌려주는 값: 차지한 상자"""
    p = photo(key, bw, bh)
    if p is None: return None
    a = ease((t - t0) / 0.3); off = int((1 - a) * 24)
    b = 10
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    f = font('SemiBold', capsize)
    ch = capsize + 30
    cw = max(p.width, int(d.textlength(cap, font=f)) + 16)   # 설명이 사진보다 길면 판을 넓힘
    x0 = int(cx - cw / 2); y0 = int(cy - p.height / 2) + off
    box = [x0 - b, y0 - b, x0 + cw + b, y0 + p.height + ch + b]
    d.rectangle(box, fill=(255, 255, 255, 255), outline=(200, 200, 196, 255))
    layer.paste(p, (int(cx - p.width / 2), y0))
    d.text((cx, y0 + p.height + 8 + ch / 2 - 4), cap, font=f, fill=INK, anchor='mm')
    if a < 1:
        al = layer.getchannel('A').point(lambda v: int(v * a)); layer.putalpha(al)
    im.alpha_composite(layer)
    return box

# 얼굴 옆 사진 자리(오른쪽): 가운데 (1500, 360), 최대 680x470
SX, SY, SW, SH = 1500, 360, 680, 500
SIDE = []   # (시작, 끝, 사진 키, 설명) — photos.json 에서 읽음
FULL = []   # 꽉 찬 사진 장면 (시작, 끝, 키, 큰 글자, 작은 글자)
pj = os.path.join(HERE, 'photos.json')
if os.path.exists(pj):
    J = json.load(open(pj)); SIDE = [tuple(x) for x in J['side']]; FULL = [tuple(x) for x in J.get('full', [])]

def seven(im, t):  # 일곱 알(얼굴 옆 그림)
    t0 = 123.6
    a = ease((t - t0) / 0.3)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = 1180, 150, 1820, 560
    d.rectangle([x0, y0, x1, y1], fill=(255, 255, 255, 255), outline=(200, 200, 196, 255))
    for i in range(7):
        ti = 124.0 + i * 0.22
        if t < ti: continue
        s = ease((t - ti) / 0.25)
        bx = x0 + 70 + i * 83; by = y0 + 120 + (1 - s) * 20 + (18 if i % 2 else 0)
        wm.paste_bean(layer, bx, by, 76, [12, -20, 30, -8, 22, -28, 6][i])
    if t >= 125.4:
        s = ease((t - 125.4) / 0.3)
        d.text((x0 + 60, y0 + 300 + (1 - s) * 20), '7', font=font('ExtraBold', 150), fill=INK, anchor='lm')
        d.text((x0 + 170, y0 + 280 + (1 - s) * 20), '이슬람의', font=font('SemiBold', 36), fill=DARK, anchor='lm')
        d.text((x0 + 170, y0 + 330 + (1 - s) * 20), '신성한 숫자', font=font('Bold', 50), fill=INK, anchor='lm')
    if a < 1: layer.putalpha(layer.getchannel('A').point(lambda v: int(v * a)))
    im.alpha_composite(layer)

def fullphoto(im, t, t0, key, big, small):
    base = Image.new('RGBA', (W, H), BG + (255,))
    im.alpha_composite(base)
    box = card(im, t, t0, key, small, 560, 440, 760, 760, capsize=30)
    d = ImageDraw.Draw(im)
    lines = big.split('\n')
    for i, l in enumerate(lines):
        ti = t0 + 0.25 + i * 0.25
        if t < ti: continue
        s = ease((t - ti) / 0.3)
        d.text((1010, 440 + i * 96 - (len(lines) - 1) * 48 + (1 - s) * 24), l, font=font('ExtraBold', 76), fill=INK, anchor='lm')

MAPS = [(20.6, 25.55, m1), (39.3, 46.95, m2), (79.9, 87.9, m3), (135.0, 147.85, m4), (163.9, 176.7, m5),
        (181.0, 190.45, m6), (197.3, 207.3, m7), (219.8, 223.5, mP), (296.3, 308.7, m8), (336.8, 345.45, m9)]
EXTRA = [(123.6, 131.8, seven)]

# ───────── 자막 ─────────
CUES = [(float(a), float(b), x) for a, b, x in (l.split('|') for l in open(os.path.join(HERE, 'cues_final.txt')).read().strip().split('\n'))]
def sub(im, t):
    for a, b, x in CUES:
        if a <= t < b:
            d = ImageDraw.Draw(im); f = font('Bold', 44)
            tw = d.textlength(x, font=f); bw = max(760, tw + 120)
            x0 = (W - bw) / 2; y0 = H - 60 - 76
            d.rounded_rectangle([x0, y0, x0 + bw, y0 + 76], 10, fill=(255, 255, 255, 240), outline=(200, 200, 196, 255))
            d.rectangle([x0, y0, x0 + 10, y0 + 76], fill=INK)
            d.text((W / 2 + 5, y0 + 38), x, font=f, fill=INK, anchor='mm')
            return [x0, y0, x0 + bw, y0 + 76]
    return None

def frame(t, boxes=None):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    done = False
    for a, b, fn in MAPS:
        if a <= t < b: im = fn(t); done = True; break
    port = None
    for a, b, key, big, small in FULL:   # 인물 초상: 이름이 나올 때 3초, 얼굴 옆(지도 위에서도 같은 자리)
        if a <= t < b: port = (a, key, big.replace('\n', ' ')); break
    if not done:
        for a, b, fn in EXTRA:
            if a <= t < b and not port: fn(im, t)
        if not port:
            for a, b, key, cap in SIDE:
                if a <= t < b:
                    bx = card(im, t, a, key, cap, SX, SY, SW, SH)
                    if boxes is not None and bx: boxes.append(bx)
    if port:
        bx = card(im, t, port[0], port[1], port[2], 540 if port[1] == 'p_baba' else SX, SY, SW, SH)
        if boxes is not None and bx: boxes.append(bx)
    if not NOSUB:
        sb = sub(im, t)
        if boxes is not None and sb: boxes.append(sb)
    return im

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'pipe':
        end = float(sys.argv[2]) if len(sys.argv) > 2 else 350.93
        st = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
        out = sys.stdout.buffer
        for n in range(int(round(st * FPS)), int(round(end * FPS))):
            out.write(frame(n / FPS).tobytes())
    elif mode == 'still':
        od = sys.argv[2]; os.makedirs(od, exist_ok=True)
        base = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].replace('.', '').isdigit() else None
        for ts in sys.argv[(4 if base else 3):]:
            t = float(ts); fr = frame(t)
            bg = Image.new('RGBA', (W, H), (90, 90, 90, 255))
            bg.alpha_composite(fr); bg.convert('RGB').save(os.path.join(od, f'still_{t:07.2f}.jpg'), quality=85)
