# 세계지도 + 원두 알갱이 이동 모션그래픽 (흰 바탕, 검정 글자, Pretendard)
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
SS = 2  # 2배로 그려서 줄임(선이 매끈하게)
BG = (246, 245, 241); INK = (17, 17, 17); GRAY = (128, 128, 126); DARK = (70, 70, 68)
LAND = (222, 221, 216); EDGE = (176, 175, 170); HL = (150, 149, 145)
FD = '/usr/local/share/fonts/pretendard/'
_fc = {}
def font(w, s):
    k = (w, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(FD + f'Pretendard-{w}.otf', s)
    return _fc[k]

ATLAS = os.environ.get('ATLAS', '/tmp/claude-0/s/968232245665/scratchpad/map/package/countries-50m.json')
_topo = None
def load():
    global _topo
    if _topo: return _topo
    t = json.load(open(ATLAS))
    sx, sy = t['transform']['scale']; tx, ty = t['transform']['translate']
    arcs = []
    for a in t['arcs']:
        p = np.cumsum(np.array(a, dtype=np.float64), axis=0)
        p[:, 0] = p[:, 0] * sx + tx; p[:, 1] = p[:, 1] * sy + ty
        arcs.append(p)
    def ring(r):
        pts = []
        for i in r:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            pts.append(a if not pts else a[1:])
        return np.concatenate(pts)
    countries = {}
    for g in t['objects']['countries']['geometries']:
        polys = []
        if g['type'] == 'Polygon': polys = [g['arcs']]
        elif g['type'] == 'MultiPolygon': polys = g['arcs']
        rings = [ring(p[0]) for p in polys]  # 바깥 테두리만
        countries.setdefault(g['properties']['name'], []).extend(rings)
    _topo = countries
    return countries

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def ease_io(x):
    x = max(0.0, min(1.0, x)); return 3 * x * x - 2 * x * x * x

class Cam:
    # (가운데 경도, 가운데 위도, 화면 가로에 들어오는 경도 폭)
    def __init__(self, lon, lat, span): self.lon, self.lat, self.span = lon, lat, span
    def proj(self, lon, lat):
        k = W / self.span
        return (np.asarray(lon) - self.lon) * k + W / 2, (self.lat - np.asarray(lat)) * k + H / 2 - 20
def lerp_cam(a, b, x):
    x = ease_io(x)
    # 폭은 비율로 보간(줌이 고르게 보이게)
    return Cam(a.lon + (b.lon - a.lon) * x, a.lat + (b.lat - a.lat) * x, a.span * (b.span / a.span) ** x)

WORLD = Cam(20, 18, 300)

def catmull(pts, n=40):
    p = np.array(pts, dtype=float)
    if len(p) == 2:
        # 두 점이면 살짝 휜 곡선
        a, b = p; m = (a + b) / 2; d = b - a
        m = m + np.array([-d[1], d[0]]) * 0.18
        p = np.array([a, m, b])
    q = np.vstack([p[0], p, p[-1]])
    out = []
    for i in range(1, len(q) - 2):
        p0, p1, p2, p3 = q[i - 1], q[i], q[i + 1], q[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(p[-1])
    return np.array(out)

def bean(size):
    """원두 알갱이 한 개(가운데 골이 있는 타원). size=긴 쪽 길이(px)"""
    s = size * 4
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rx, ry = s * 0.36, s * 0.47
    cx = cy = s / 2
    d.ellipse([cx - rx - 6, cy - ry - 6, cx + rx + 6, cy + ry + 6], fill=(255, 255, 255, 255))  # 흰 테두리
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(58, 40, 30, 255))
    # 가운데 S자 골
    pts = []
    for i in range(41):
        t = i / 40; y = cy - ry * 0.86 + t * ry * 1.72
        x = cx + math.sin((t - 0.5) * math.pi * 2) * rx * 0.2
        pts.append((x, y))
    d.line(pts, fill=(246, 245, 241, 255), width=max(3, int(s * 0.05)), joint='curve')
    # 윤기
    d.arc([cx - rx * 0.75, cy - ry * 0.8, cx + rx * 0.2, cy + ry * 0.3], 150, 230, fill=(120, 95, 80, 255), width=max(2, int(s * 0.03)))
    return im.resize((size, size), Image.LANCZOS)
_beans = {}
def paste_bean(img, x, y, size, ang):
    k = size
    if k not in _beans: _beans[k] = bean(k)
    b = _beans[k].rotate(ang, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(b, (int(x - b.width / 2), int(y - b.height / 2)))

def base_map(cam, hl=()):
    """바다=흰 바탕, 땅=연회색. hl 나라만 진하게."""
    C = load()
    im = Image.new('RGB', (W * SS, H * SS), BG); d = ImageDraw.Draw(im)
    lo, hi = cam.lon - cam.span / 2 - 5, cam.lon + cam.span / 2 + 5
    for name, rings in C.items():
        if name == 'Antarctica': continue
        col = HL if name in hl else LAND
        for r in rings:
            if r[:, 0].max() < lo or r[:, 0].min() > hi: continue
            if np.ptp(r[:, 0]) > 300:  # 날짜선을 넘는 조각(러시아 등)은 서쪽 끝을 동쪽으로 이어 붙임
                r = r.copy(); r[r[:, 0] < 0, 0] += 360
            x, y = cam.proj(r[:, 0], r[:, 1])
            if np.ptp(x) < 1.5 and np.ptp(y) < 1.5: continue
            pts = list(zip((x * SS).tolist(), (y * SS).tolist()))
            if len(pts) >= 3: d.polygon(pts, fill=col, outline=EDGE)
    return im.resize((W, H), Image.LANCZOS).convert('RGBA')

def label(d, x, y, text, size=40, weight='Bold', anchor='lm', dx=22, dy=0, sub=None):
    f = font(weight, size)
    tx, ty = x + dx, y + dy
    bb = d.textbbox((tx, ty), text, font=f, anchor=anchor)
    pad = 10
    if sub:
        fs = font('SemiBold', int(size * 0.74))
        sb = d.textbbox((bb[0], bb[3] + 8), sub, font=fs)
        box = [bb[0] - pad, bb[1] - pad, max(bb[2], sb[2]) + pad, sb[3] + pad]
    else:
        box = [bb[0] - pad, bb[1] - pad, bb[2] + pad, bb[3] + pad]
    d.rounded_rectangle(box, 8, fill=(255, 255, 255, 235))
    d.text((tx, ty), text, font=f, fill=INK, anchor=anchor)
    if sub: d.text((bb[0], bb[3] + 8), sub, font=fs, fill=DARK)
    return box

def dot(d, x, y, r=11, a=1.0):
    r2 = r * (0.5 + 0.5 * ease(a))
    d.ellipse([x - r2 - 5, y - r2 - 5, x + r2 + 5, y + r2 + 5], fill=(255, 255, 255, 255))
    d.ellipse([x - r2, y - r2, x + r2, y + r2], fill=INK)

def draw_route(img, cam, pts_ll, prog, bean_size=64, done_bean=True, dashed=False, width=6):
    """경로를 prog(0~1)만큼 그리고 그 끝에 원두를 둔다. 돌려주는 값: 원두 위치"""
    d = ImageDraw.Draw(img)
    path = catmull(pts_ll)
    x, y = cam.proj(path[:, 0], path[:, 1]); xy = np.stack([x, y], 1)
    seg = np.hypot(*np.diff(xy, axis=0).T); cum = np.concatenate([[0], np.cumsum(seg)])
    L = cum[-1] * ease_io(prog)
    n = int(np.searchsorted(cum, L, side='right')) - 1
    n = max(0, min(n, len(xy) - 2))
    f = (L - cum[n]) / max(seg[n], 1e-6)
    head = xy[n] + (xy[n + 1] - xy[n]) * f
    pts = [tuple(p) for p in xy[:n + 1]] + [tuple(head)]
    if len(pts) >= 2 and prog > 0:
        if dashed:
            # 점선: 일정 길이마다 끊어서
            acc = 0; on = True; last = pts[0]
            for p in pts[1:]:
                step = math.hypot(p[0] - last[0], p[1] - last[1]); acc += step
                if on: d.line([last, p], fill=INK, width=width)
                if acc > 16: acc = 0; on = not on
                last = p
        else:
            d.line(pts, fill=(255, 255, 255), width=width + 6, joint='curve')
            d.line(pts, fill=INK, width=width, joint='curve')
    if 0 < prog and (prog < 1 or done_bean) and bean_size:
        dirv = xy[min(n + 1, len(xy) - 1)] - xy[n]
        ang = -math.degrees(math.atan2(dirv[1], dirv[0])) - 90 + 14 * math.sin(L / 26.0)
        paste_bean(img, head[0], head[1], bean_size, ang)
    return head
