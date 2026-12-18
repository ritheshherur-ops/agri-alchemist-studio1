"""Paper-cut animation engine (PIL + numpy).

Everything is built from physical-looking paper: procedural fibre textures, scissor-cut edges with a light bevel,
torn edges with a white fibrous core, soft directional shadows (light from the top-left), stop-motion timing
(animation evaluated at 12 steps/s with a tiny per-step jitter) and hand-drawn graphite / ink strokes.
"""
import math, os, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
from scipy.ndimage import gaussian_filter, map_coordinates

W, H = 1080, 1920
SM_FPS = 12                       # stop-motion step rate
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT_DIR = os.path.join(ROOT, "fonts")
CACHE = os.path.join(ROOT, "edit", "cache")
os.makedirs(CACHE, exist_ok=True)

PAL = dict(
    green_deep=(30, 74, 44), leaf=(96, 142, 62), leaf_light=(150, 184, 96), cream=(244, 236, 214),
    paper=(240, 231, 210), kraft=(181, 142, 96), kraft_dark=(140, 104, 66), soil=(92, 63, 44),
    mustard=(222, 168, 38), terracotta=(193, 101, 66), red=(165, 52, 44), sky=(160, 198, 214),
    ink=(36, 32, 27), white=(251, 247, 238), bamboo=(204, 172, 104), pencil=(70, 66, 62),
)

# ------------------------------------------------------------------ fonts
FONT_FILES = dict(
    anton="Anton-Regular.ttf", mono="SpaceMono-Bold.ttf", hand="Kalam-Regular.ttf", hand_b="Kalam-Bold.ttf",
    serif="dmserifdisplay_DMSerifDisplay-Regular.ttf", serif_i="dmserifdisplay_DMSerifDisplay-Italic.ttf",
    book="librebaskerville_LibreBaskerville[wght].ttf", sans="Montserrat.ttf",
)

@functools.lru_cache(maxsize=256)
def font(name, size, weight=None):
    f = ImageFont.truetype(os.path.join(FONT_DIR, FONT_FILES[name]), int(size))
    if weight is not None:
        try: f.set_variation_by_axes([weight])
        except Exception: pass
    return f

# ------------------------------------------------------------------ maths / easing
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def lerp(a, b, t): return a + (b - a) * t
def prog(t, t0, dur): return clamp((t - t0) / dur) if dur > 0 else float(t >= t0)
def e_out(t): return 1 - (1 - t) ** 3
def e_in(t): return t ** 3
def e_io(t): return 3 * t * t - 2 * t * t * t
def e_back(t, s=1.5):
    t = t - 1; return t * t * ((s + 1) * t + s) + 1
def e_snap(t):  # quick in, tiny overshoot, settle (paper dropped into place)
    return e_back(clamp(t), 1.2)

def quant(t): return math.floor(t * SM_FPS + 1e-6) / SM_FPS
def step_of(t): return int(math.floor(t * SM_FPS + 1e-6))

def hashrand(*keys):
    h = 2166136261
    for k in keys:
        for ch in str(k):
            h = (h ^ ord(ch)) * 16777619 & 0xFFFFFFFF
    return (h % 100000) / 100000.0

def jitter(key, step, amp=1.0, rot_amp=0.35):
    """Stop-motion boil: a tiny offset that changes every animation step (the hand re-placing a piece)."""
    return ((hashrand(key, step, "x") - .5) * 2 * amp, (hashrand(key, step, "y") - .5) * 2 * amp,
            (hashrand(key, step, "r") - .5) * 2 * rot_amp)

# ------------------------------------------------------------------ paper textures
_TEX = {}
def _make_tex(color, w, h, seed):
    rng = np.random.default_rng(seed)
    low = gaussian_filter(rng.standard_normal((h // 8 + 2, w // 8 + 2)), 3.0)
    low = np.array(Image.fromarray(low.astype(np.float32), "F").resize((w, h), Image.BICUBIC)); low /= low.std() + 1e-6
    mid = gaussian_filter(rng.standard_normal((h // 2 + 1, w // 2 + 1)), 1.2)
    mid = np.array(Image.fromarray(mid.astype(np.float32), "F").resize((w, h), Image.BILINEAR)); mid /= mid.std() + 1e-6
    fine = rng.standard_normal((h, w))
    lum = low * 2.3 + mid * 2.0 + fine * 2.1
    fib_l = Image.new("L", (w, h), 0); fib_d = Image.new("L", (w, h), 0)
    dl, dd = ImageDraw.Draw(fib_l), ImageDraw.Draw(fib_d)
    n = int(w * h / 900)
    for k in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0, h); a = rng.uniform(0, 2 * math.pi)
        L = rng.uniform(6, 34); c = rng.uniform(-0.08, 0.08); pts = []
        for s in np.linspace(0, 1, 6):
            aa = a + c * s * 6; pts.append((x + math.cos(aa) * L * s, y + math.sin(aa) * L * s))
        (dl if k % 3 else dd).line(pts, fill=int(rng.uniform(70, 200)), width=1)
    fl = np.array(fib_l.filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255
    fd = np.array(fib_d.filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255
    base = np.array(color, np.float32)[None, None, :]
    lum_scale = 0.6 + 0.4 * (np.mean(color) / 255)
    img = base + (lum * lum_scale)[..., None] + fl[..., None] * 16 - fd[..., None] * 11
    return np.clip(img, 0, 255).astype(np.uint8)

def tex(color, w=1180, h=2020, seed=0):
    key = (tuple(color), w, h, seed)
    if key not in _TEX:
        p = os.path.join(CACHE, f"tex_{'_'.join(map(str, color))}_{w}x{h}_{seed}.png")
        if os.path.exists(p): _TEX[key] = np.array(Image.open(p).convert("RGB"))
        else:
            _TEX[key] = _make_tex(color, w, h, seed); Image.fromarray(_TEX[key]).save(p)
    return _TEX[key]

def tex_crop(color, w, h, seed=0):
    T = tex(color)
    th, tw = T.shape[:2]
    if w > tw or h > th:
        T = tex(color, max(w, tw) + 20, max(h, th) + 20, 1); th, tw = T.shape[:2]
    ox = int(hashrand(seed, "ox") * (tw - w)); oy = int(hashrand(seed, "oy") * (th - h))
    return T[oy:oy + h, ox:ox + w]

# ------------------------------------------------------------------ geometry
def catmull(pts, n=12):
    """Smooth path through control points (Catmull-Rom)."""
    pts = [np.array(p, float) for p in pts]
    if len(pts) < 3: return [tuple(p) for p in pts]
    P = [pts[0]] + pts + [pts[-1]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)))
    out.append(tuple(pts[-1])); return out

def path_len(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))

def path_cut(pts, frac):
    """First `frac` of a polyline by length."""
    if frac >= 1: return list(pts)
    if frac <= 0 or len(pts) < 2: return list(pts[:1])
    total = path_len(pts); target = total * frac; acc = 0; out = [pts[0]]
    for i in range(len(pts) - 1):
        d = math.dist(pts[i], pts[i + 1])
        if acc + d >= target:
            r = (target - acc) / (d + 1e-9)
            out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * r, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * r)); return out
        acc += d; out.append(pts[i + 1])
    return out

def resample(pts, step=4.0):
    total = path_len(pts)
    n = max(2, int(total / step))
    out = []; seg = 0; acc = 0
    cum = [0]
    for i in range(len(pts) - 1): cum.append(cum[-1] + math.dist(pts[i], pts[i + 1]))
    for k in range(n + 1):
        d = total * k / n
        while seg < len(pts) - 2 and cum[seg + 1] < d: seg += 1
        r = (d - cum[seg]) / (cum[seg + 1] - cum[seg] + 1e-9)
        out.append((pts[seg][0] + (pts[seg + 1][0] - pts[seg][0]) * r, pts[seg][1] + (pts[seg + 1][1] - pts[seg][1]) * r))
    return out

def band(pts, w0, w1=None, taper_end=True):
    """Polygon of a ribbon of varying width along a path (stems, tendrils)."""
    pts = resample(pts, 3.0)
    if w1 is None: w1 = w0
    n = len(pts); L, R = [], []
    for i in range(n):
        a = pts[max(i - 1, 0)]; b = pts[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) + 1e-9
        nx, ny = -dy / d, dx / d; t = i / (n - 1)
        w = lerp(w0, w1, t) / 2
        if taper_end and t > 0.92: w *= max(0.35, 1 - (t - 0.92) / 0.08 * 0.65)
        L.append((pts[i][0] + nx * w, pts[i][1] + ny * w)); R.append((pts[i][0] - nx * w, pts[i][1] - ny * w))
    return L + R[::-1]

def rough(poly, amp=1.1, seg=7.0, seed=0, closed=True):
    """Scissor-cut irregularity: straight-ish runs with slight wobble and the odd tiny kink."""
    out = []; n = len(poly); m = n if closed else n - 1
    for i in range(m):
        a, b = poly[i], poly[(i + 1) % n]; d = math.dist(a, b); k = max(1, int(d / seg))
        dx, dy = (b[0] - a[0]) / (d + 1e-9), (b[1] - a[1]) / (d + 1e-9)
        for j in range(k):
            t = j / k; off = (hashrand(seed, i, j) - .5) * 2 * amp
            if hashrand(seed, i, j, "k") > 0.97: off *= 2.4
            out.append((a[0] + (b[0] - a[0]) * t - dy * off, a[1] + (b[1] - a[1]) * t + dx * off))
    if not closed: out.append(poly[-1])
    return out

def fractal1d(n, seed, octaves=5, base=6):
    rng = np.random.default_rng(seed); out = np.zeros(n)
    for o in range(octaves):
        k = base * 2 ** o; v = rng.standard_normal(k + 2)
        x = np.linspace(0, k, n); out += np.interp(x, np.arange(k + 2), v) / (1.7 ** o)
    return out / (np.abs(out).max() + 1e-9)

def rect_poly(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

def round_rect_poly(x0, y0, x1, y1, r, n=6):
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def ellipse_poly(cx, cy, rx, ry, n=48, a0=0):
    return [(cx + rx * math.cos(a0 + 2 * math.pi * k / n), cy + ry * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]

# ------------------------------------------------------------------ masks and paper pieces
def mask_from(polys, size, ss=2, holes=()):
    """Antialiased L mask from polygons (drawn at ss x)."""
    w, h = size; m = Image.new("L", (w * ss, h * ss), 0); d = ImageDraw.Draw(m)
    for p in polys:
        if len(p) >= 3: d.polygon([(x * ss, y * ss) for x, y in p], fill=255)
    for p in holes:
        if len(p) >= 3: d.polygon([(x * ss, y * ss) for x, y in p], fill=0)
    return m.resize((w, h), Image.LANCZOS) if ss > 1 else m

def _shift(a, dy, dx):
    out = np.zeros_like(a); h, w = a.shape
    ys, yd = (slice(0, h - dy), slice(dy, h)) if dy >= 0 else (slice(-dy, h), slice(0, h + dy))
    xs, xd = (slice(0, w - dx), slice(dx, w)) if dx >= 0 else (slice(-dx, w), slice(0, w + dx))
    out[yd, xd] = a[ys, xs]; return out

def paper_piece(mask, color, seed=0, bevel=1.0, rim=2):
    """Fill a mask with paper texture + scissor-cut bevel (light top-left rim, darker bottom-right rim)."""
    w, h = mask.size; m = np.array(mask, np.float32) / 255
    arr = tex_crop(color, w, h, seed).astype(np.float32)
    if bevel:
        hi = np.clip(m - _shift(m, rim, rim), 0, 1); lo = np.clip(m - _shift(m, -rim, -rim), 0, 1)
        arr = arr * (1 - 0.30 * bevel * hi[..., None]) + 255 * 0.30 * bevel * hi[..., None]
        arr = arr * (1 - 0.20 * bevel * lo[..., None])
    rgba = np.dstack([np.clip(arr, 0, 255), m * 255]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")

def piece(polys, color, seed=0, pad=4, holes=(), bevel=1.0, rough_amp=1.0):
    """Build a cut-paper piece from polygons in local coords; returns (img, (ox, oy)) where ox,oy is the
    local position of the image's top-left corner."""
    if rough_amp: polys = [rough(p, rough_amp, seed=seed + i) for i, p in enumerate(polys)]
    xs = [x for p in polys for x, _ in p]; ys = [y for p in polys for _, y in p]
    x0, y0 = math.floor(min(xs)) - pad, math.floor(min(ys)) - pad
    x1, y1 = math.ceil(max(xs)) + pad, math.ceil(max(ys)) + pad
    sz = (max(2, x1 - x0), max(2, y1 - y0))
    loc = [[(x - x0, y - y0) for x, y in p] for p in polys]
    hl = [[(x - x0, y - y0) for x, y in p] for p in holes]
    m = mask_from(loc, sz, holes=hl)
    return paper_piece(m, color, seed, bevel), (x0, y0)

def paint(img, fn):
    """Hand-painted details on a piece: fn(draw, ss) draws at 2x on an RGBA layer clipped to the piece alpha."""
    ss = 2; lay = Image.new("RGBA", (img.width * ss, img.height * ss), (0, 0, 0, 0))
    fn(ImageDraw.Draw(lay), ss)
    lay = lay.resize(img.size, Image.LANCZOS)
    a = np.array(img.getchannel("A"), np.float32) / 255
    la = np.array(lay, np.float32); la[..., 3] *= a
    out = Image.alpha_composite(img, Image.fromarray(la.astype(np.uint8), "RGBA"))
    return out

def torn_sheet(w, h, color, edges="tlbr", seed=0, amp=9, rim_color=(250, 246, 236), rim_w=(3, 9), margin=None):
    """Full sheet whose listed edges are torn (t,l,b,r): coloured layer + white fibrous core rim."""
    m = margin if margin is not None else amp + rim_w[1] + 4
    W2, H2 = w + 2 * m, h + 2 * m
    def edge_pts(side, rimmed):
        n = 160 if side in "tb" else 280
        f = fractal1d(n, seed + "tlbr".index(side) * 17, octaves=6, base=5) * amp
        r = (fractal1d(n, seed + 99 + "tlbr".index(side), octaves=4, base=9) * .5 + .5) * (rim_w[1] - rim_w[0]) + rim_w[0]
        if side not in edges: f = f * 0; r = r * 0
        off = f + (r if rimmed else 0)
        if side == "t": return [(m + w * k / (n - 1), m - off[k]) for k in range(n)]
        if side == "r": return [(m + w + off[k], m + h * k / (n - 1)) for k in range(n)]
        if side == "b": return [(m + w * (1 - k / (n - 1)), m + h + off[k]) for k in range(n)]
        if side == "l": return [(m - off[k], m + h * (1 - k / (n - 1))) for k in range(n)]
    poly_c = sum((edge_pts(s, False) for s in "trbl"), [])
    poly_r = sum((edge_pts(s, True) for s in "trbl"), [])
    mc = mask_from([poly_c], (W2, H2), ss=1)
    mr = mask_from([poly_r], (W2, H2), ss=1).filter(ImageFilter.GaussianBlur(0.7))
    rim = paper_piece(mr, rim_color, seed + 5, bevel=0)
    col = paper_piece(mc, color, seed, bevel=0.6)
    out = Image.alpha_composite(rim, col)
    return out, m

# ------------------------------------------------------------------ compositing
def safe_paste(canvas, img, x, y):
    """alpha_composite with clipping (negative / out-of-bounds positions allowed)."""
    x, y = int(round(x)), int(round(y)); cw, ch = canvas.size; w, h = img.size
    sx0, sy0 = max(0, -x), max(0, -y); dx0, dy0 = max(0, x), max(0, y)
    sx1, sy1 = min(w, cw - x), min(h, ch - y)
    if sx1 <= sx0 or sy1 <= sy0: return
    canvas.alpha_composite(img.crop((sx0, sy0, sx1, sy1)) if (sx0, sy0, sx1, sy1) != (0, 0, w, h) else img, (dx0, dy0))

SHADOW_RGB = (32, 20, 10)
def shadow_of(img, depth=1.0, strength=1.0, blur=None):
    a = img.getchannel("A")
    r = blur if blur is not None else 2.5 + 2.6 * depth
    pad = int(r * 2 + 2)
    big = Image.new("L", (img.width + 2 * pad, img.height + 2 * pad), 0); big.paste(a, (pad, pad))
    big = big.filter(ImageFilter.GaussianBlur(r))
    big = big.point(lambda v: int(v * 0.46 * strength))
    sh = Image.new("RGBA", big.size, SHADOW_RGB + (0,)); sh.putalpha(big)
    return sh, pad

def transform(img, rot=0.0, sx=1.0, sy=1.0):
    if sx != 1 or sy != 1:
        nw, nh = max(1, int(round(img.width * abs(sx)))), max(1, int(round(img.height * abs(sy))))
        img = img.resize((nw, nh), Image.BICUBIC)
        if sx < 0: img = img.transpose(Image.FLIP_LEFT_RIGHT)
        if sy < 0: img = img.transpose(Image.FLIP_TOP_BOTTOM)
    if abs(rot) > 0.01: img = img.rotate(rot, resample=Image.BICUBIC, expand=True)
    return img

def place(canvas, img, x, y, anchor=(0.5, 0.5), rot=0.0, scale=1.0, sx=1.0, sy=1.0, alpha=1.0,
          depth=1.0, shadow=1.0, jit=None):
    """Draw a paper piece with its shadow. (x, y) is where the anchor (fraction of the piece) lands.
    rot in degrees (counter-clockwise, PIL convention). jit = (key, step) for stop-motion boil."""
    if img is None or alpha <= 0.003: return
    w0, h0 = img.width * scale * abs(sx), img.height * scale * abs(sy)
    if w0 < 1 or h0 < 1: return
    if jit is not None:
        jx, jy, jr = jitter(jit[0], jit[1], *(jit[2:] if len(jit) > 2 else ()))
        x += jx; y += jy; rot += jr
    t = transform(img, rot, scale * sx, scale * sy)
    ax, ay = (anchor[0] - 0.5) * w0, (anchor[1] - 0.5) * h0
    a = math.radians(rot); rx = ax * math.cos(a) + ay * math.sin(a); ry = -ax * math.sin(a) + ay * math.cos(a)
    tlx, tly = x - rx - t.width / 2, y - ry - t.height / 2
    if alpha < 1:
        al = t.getchannel("A").point(lambda v: int(v * alpha)); t = t.copy(); t.putalpha(al)
    if shadow > 0:
        sh, pad = shadow_of(t, depth, shadow)
        safe_paste(canvas, sh, tlx - pad + 4.5 * depth, tly - pad + 7.5 * depth)
    safe_paste(canvas, t, tlx, tly)

# ------------------------------------------------------------------ strokes (graphite / ink)
_GRAIN = None
def grain(w, h):
    global _GRAIN
    if _GRAIN is None:
        rng = np.random.default_rng(3); g = rng.uniform(0.45, 1.0, (1024, 1024))
        g = gaussian_filter(g, 0.6); _GRAIN = (g - g.min()) / (g.max() - g.min()) * 0.6 + 0.4
    reps = (h // 1024 + 1, w // 1024 + 1)
    return np.tile(_GRAIN, reps)[:h, :w]

def stroke(canvas, pts, width=4, color=PAL["pencil"], progress=1.0, seed=0, kind="pencil", alpha=1.0,
           arrow=False, wobble=0.8, dash=None, shadow=False):
    """Hand-drawn stroke along pts, revealed up to `progress` (0..1). kind: pencil (grainy) | ink (solid)."""
    if progress <= 0 or len(pts) < 2: return
    pts = resample(pts, 3.0)
    if wobble:
        n = len(pts); f = fractal1d(n, seed, 3, 3) * wobble
        out = []
        for i, p in enumerate(pts):
            a = pts[max(i - 1, 0)]; b = pts[min(i + 1, n - 1)]; d = math.dist(a, b) + 1e-9
            out.append((p[0] - (b[1] - a[1]) / d * f[i], p[1] + (b[0] - a[0]) / d * f[i]))
        pts = out
    full = pts
    pts = path_cut(pts, progress)
    if len(pts) < 2: return
    xs = [p[0] for p in full]; ys = [p[1] for p in full]
    pad = width * 3 + 30
    x0, y0 = int(min(xs) - pad), int(min(ys) - pad); x1, y1 = int(max(xs) + pad), int(max(ys) + pad)
    ss = 2; m = Image.new("L", ((x1 - x0) * ss, (y1 - y0) * ss), 0); d = ImageDraw.Draw(m)
    loc = [((x - x0) * ss, (y - y0) * ss) for x, y in pts]
    if dash:
        on, off = dash; acc = 0; cur = [loc[0]]; drawing = True
        for i in range(1, len(loc)):
            acc += math.dist(loc[i - 1], loc[i]) / ss; cur.append(loc[i])
            if drawing and acc >= on: d.line(cur, fill=255, width=int(width * ss), joint="curve"); cur = [loc[i]]; acc = 0; drawing = False
            elif not drawing and acc >= off: cur = [loc[i]]; acc = 0; drawing = True
        if drawing and len(cur) > 1: d.line(cur, fill=255, width=int(width * ss), joint="curve")
    else:
        d.line(loc, fill=255, width=int(width * ss), joint="curve")
        r = width * ss / 2
        for p in (loc[0], loc[-1]): d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=255)
    if arrow and progress >= 0.999:
        (ax, ay), (bx, by) = loc[-min(len(loc), 6)], loc[-1]; ang = math.atan2(by - ay, bx - ax); L = (width * 4.5 + 14) * ss
        for s in (-1, 1):
            a2 = ang + math.pi + s * 0.5
            d.line([(bx, by), (bx + math.cos(a2) * L, by + math.sin(a2) * L)], fill=255, width=int(width * ss), joint="curve")
    m = m.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    a = np.array(m, np.float32) / 255
    if kind == "pencil": a = a * grain(*m.size)[:m.height, :m.width] * 1.1
    a = np.clip(a * alpha, 0, 1)
    lay = np.zeros((m.height, m.width, 4), np.uint8); lay[..., :3] = color; lay[..., 3] = (a * 255).astype(np.uint8)
    img = Image.fromarray(lay, "RGBA")
    if shadow:
        sh, pad2 = shadow_of(img, 0.4, 0.6); safe_paste(canvas, sh, x0 - pad2 + 2, y0 - pad2 + 3)
    safe_paste(canvas, img, x0, y0)

# ------------------------------------------------------------------ text
def text_img(text, fnt, color, spacing=0, stroke_w=0, stroke_col=None, ink=True):
    """Tight RGBA image of text. ink=True gives a slightly uneven printed-ink alpha."""
    bb = fnt.getbbox(text)
    if spacing:
        widths = [fnt.getlength(c) for c in text]; tw = int(sum(widths) + spacing * (len(text) - 1))
    else: tw = bb[2] - bb[0]
    asc, desc = fnt.getmetrics(); th = asc + desc
    pad = 6 + stroke_w
    im = Image.new("RGBA", (tw + 2 * pad, th + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if spacing:
        x = pad
        for c, cw in zip(text, widths):
            d.text((x, pad), c, font=fnt, fill=color + (255,), stroke_width=stroke_w, stroke_fill=stroke_col); x += cw + spacing
    else:
        d.text((pad - bb[0], pad), text, font=fnt, fill=color + (255,), stroke_width=stroke_w, stroke_fill=stroke_col)
    if ink:
        a = np.array(im.getchannel("A"), np.float32) / 255
        a *= 0.86 + 0.14 * grain(im.width, im.height)
        im.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
    bbox = im.getbbox()
    return im.crop((bbox[0] - 2, 0, bbox[2] + 2, im.height)) if bbox else im

def tag(text, fnt, ink, paper, seed=0, padx=22, pady=12, shape="rect", rough_amp=1.2, notch=False):
    """Paper tag/label: text on a cut paper rectangle."""
    t = text_img(text, fnt, ink)
    w, h = t.width + 2 * padx, t.height + 2 * pady - 8
    if shape == "rect": poly = rect_poly(0, 0, w, h)
    elif shape == "flag":
        poly = [(0, 0), (w + 18, 0), (w + 2, h / 2), (w + 18, h), (0, h)]
    else: poly = round_rect_poly(0, 0, w, h, min(h / 2, 18))
    img, (ox, oy) = piece([poly], paper, seed, rough_amp=rough_amp)
    safe_paste(img, t, -ox + padx, -oy + pady - 6)
    if notch:  # string hole
        d = ImageDraw.Draw(img); cx, cy = -ox + 12, -oy + h / 2
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(0, 0, 0, 0))
    return img

def tape_strip(w=150, h=44, color=(236, 222, 186), seed=0, alpha=0.82):
    """Translucent washi/masking tape with torn ends."""
    n = 18
    l = [(fractal1d(n, seed, 3, 4)[k] * 4, h * k / (n - 1)) for k in range(n)]
    r = [(w + fractal1d(n, seed + 1, 3, 4)[k] * 4, h * (1 - k / (n - 1))) for k in range(n)]
    poly = [(0, 0)] + l[1:-1] + [(0, h), (w, h)] + r[1:-1] + [(w, 0)]
    img, _ = piece([poly], color, seed, bevel=0.3, rough_amp=0)
    a = np.array(img.getchannel("A"), np.float32) * alpha
    img.putalpha(Image.fromarray(a.astype(np.uint8)))
    return img

# ------------------------------------------------------------------ transitions & 3-D-ish paper moves
def fold_panel(img, f, axis="y", back=(226, 214, 188)):
    """Unfold: f=0 panel flipped flat behind the hinge (only its back shows, collapsed), f=1 fully open.
    Hinge at the top edge (axis y) or left edge (axis x). Returns (image, offset_px) to draw at the hinge."""
    ang = math.pi * (1 - clamp(f))       # pi = folded back over, 0 = open
    c = math.cos(ang)
    if axis == "y":
        hgt = max(1, int(abs(c) * img.height))
        if c >= 0:  # front visible, hanging below hinge
            p = img.resize((img.width, hgt), Image.BICUBIC); shade = 0.55 + 0.45 * c
            arr = np.array(p, np.float32); arr[..., :3] *= shade; return Image.fromarray(arr.astype(np.uint8)), 0
        bk = Image.new("RGBA", (img.width, hgt), back + (255,)); bk.putalpha(img.getchannel("A").resize((img.width, hgt)).transpose(Image.FLIP_TOP_BOTTOM))
        arr = np.array(bk, np.float32); arr[..., :3] *= 0.7 + 0.3 * abs(c); return Image.fromarray(arr.astype(np.uint8)), -hgt
    else:
        wid = max(1, int(abs(c) * img.width))
        if c >= 0:
            p = img.resize((wid, img.height), Image.BICUBIC); arr = np.array(p, np.float32); arr[..., :3] *= 0.55 + 0.45 * c
            return Image.fromarray(arr.astype(np.uint8)), 0
        bk = Image.new("RGBA", (wid, img.height), back + (255,)); bk.putalpha(img.getchannel("A").resize((wid, img.height)).transpose(Image.FLIP_LEFT_RIGHT))
        arr = np.array(bk, np.float32); arr[..., :3] *= 0.7 + 0.3 * abs(c); return Image.fromarray(arr.astype(np.uint8)), -wid

def peel(cover, p, corner="tr", back=(232, 221, 196)):
    """Peel `cover` (RGBA) from a corner. p=0 flat, p=1 fully peeled away. Returns RGBA same size + margin m,
    containing the remaining cover and the curled-back flap (back side shaded). Reveal what is under it by
    drawing the result over the content."""
    w, h = cover.size; m = int(max(w, h) * 0.9)
    big = Image.new("RGBA", (w + 2 * m, h + 2 * m), (0, 0, 0, 0)); big.paste(cover, (m, m))
    A = np.array(big, np.float32)
    Hh, Ww = A.shape[:2]
    cx = {"tr": (m + w, m), "tl": (m, m), "br": (m + w, m + h), "bl": (m, m + h)}[corner]
    opp = {"tr": (m, m + h), "tl": (m + w, m + h), "br": (m, m), "bl": (m + w, m)}[corner]
    n = np.array([cx[0] - opp[0], cx[1] - opp[1]], float); diag = np.linalg.norm(n); n /= diag
    # fold line position: distance from the corner along -n
    s = clamp(p) * (diag * 1.15)
    p0 = np.array(cx, float) - n * s
    yy, xx = np.mgrid[0:Hh, 0:Ww].astype(np.float32)
    d = (xx - p0[0]) * n[0] + (yy - p0[1]) * n[1]          # >0 : peeled side
    rest = A.copy(); rest[..., 3] *= (d <= 0)
    # flap: reflect peeled region across the fold line onto the d<0 side
    rx = xx - 2 * d * n[0]; ry = yy - 2 * d * n[1]
    src_a = map_coordinates(A[..., 3], [ry, rx], order=1, cval=0)
    flap_a = src_a * (d < 0) * (np.abs(d) < s + 1)
    shade = 0.78 + 0.22 * np.clip(1 - np.abs(d) / (s + 1e-6), 0, 1)       # highlight near the fold
    flap = np.zeros_like(A); flap[..., 0] = back[0] * shade; flap[..., 1] = back[1] * shade; flap[..., 2] = back[2] * shade
    flap[..., 3] = flap_a
    # flap shadow on the rest
    fs = gaussian_filter(flap_a, 6) * 0.35
    rest_img = Image.fromarray(np.clip(rest, 0, 255).astype(np.uint8), "RGBA")
    shadow = np.zeros_like(A); shadow[..., :3] = SHADOW_RGB; shadow[..., 3] = np.roll(np.roll(fs, 6, 0), 4, 1)
    out = Image.alpha_composite(rest_img, Image.fromarray(np.clip(shadow, 0, 255).astype(np.uint8), "RGBA"))
    out = Image.alpha_composite(out, Image.fromarray(np.clip(flap, 0, 255).astype(np.uint8), "RGBA"))
    return out, m

def torn_split_masks(p, seed=0, angle=8, width=W, height=H):
    """Masks (left, right) for a sheet torn top-to-bottom and pulled apart by p (0..1)."""
    n = 220; f = fractal1d(n, seed, 6, 4) * 26
    xs = [width / 2 + f[k] + (k / (n - 1) - .5) * height * math.tan(math.radians(angle)) for k in range(n)]
    ys = [height * k / (n - 1) for k in range(n)]
    off = e_in(clamp(p)) * width * 0.75
    left = [(0, 0)] + [(x - off, y) for x, y in zip(xs, ys)] + [(0, height)]
    right = [(width, 0)] + [(x + off, y) for x, y in zip(xs, ys)] + [(width, height)]
    return left, right, off, list(zip(xs, ys))
