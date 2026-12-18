"""Paper-cut botanical and scientific pieces built on papercut.py."""
import math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from papercut import *

# ------------------------------------------------------------------ leaves
def leaf_outline(L, Wd, lobes=0.0, n=14):
    """Cordate (heart-shaped) leaf, petiole attachment at (0,0), apex at (0,-L). lobes adds cucurbit-like lobing."""
    right = [(0.00, 0.02), (0.16, 0.10), (0.36, 0.08), (0.50, -0.10), (0.52, -0.30), (0.44, -0.52),
             (0.30, -0.72), (0.14, -0.88), (0.0, -1.0)]
    pts = catmull([(x * Wd, y * L) for x, y in right], n)
    if lobes:
        out = []
        for i, (x, y) in enumerate(pts):
            u = i / (len(pts) - 1)
            out.append((x * (1 - lobes * 0.22 * (0.5 + 0.5 * math.cos(u * math.pi * 6))), y))
        pts = out
    left = [(-x, y) for x, y in pts[::-1]]
    return pts + left[1:]

@functools.lru_cache(maxsize=64)
def leaf(L=200, Wd=180, seed=0, tone="leaf", lobes=0.0):
    """Two-tone layered leaf: darker base layer, two lighter halves split by the midrib, painted veins.
    Anchor at the petiole: returns (img, anchor_fraction)."""
    base = leaf_outline(L * 1.03, Wd * 1.05, lobes)
    halfR = [(max(x, 3.0), y) for x, y in leaf_outline(L, Wd, lobes) if x >= 0]
    halfL = [(min(x, -3.0), y) for x, y in leaf_outline(L, Wd, lobes) if x <= 0]
    halfR = [(3.0, 0.0)] + halfR + [(3.0, -L * 0.97)]
    halfL = [(-3.0, -L * 0.97)] + halfL + [(-3.0, 0.0)]
    dark = PAL["green_deep"] if tone == "leaf" else PAL["leaf"]
    c1 = PAL[tone]; c2 = tuple(int(v * 0.9) for v in c1)
    img_b, (bx, by) = piece([base], dark, seed, pad=10)
    img_r, (rx, ry) = piece([halfR], c1, seed + 1, pad=10, rough_amp=0.6)
    img_l, (lx, ly) = piece([halfL], c2, seed + 2, pad=10, rough_amp=0.6)
    canvas = img_b.copy()
    safe_paste(canvas, img_r, rx - bx, ry - by); safe_paste(canvas, img_l, lx - bx, ly - by)
    # painted veins (light, slightly transparent)
    def veins(d, ss):
        ox, oy = -bx, -by
        col = PAL["leaf_light"] + (170,)
        for side in (-1, 1):
            for k, (u, ang, ln) in enumerate(((0.12, 62, 0.45), (0.30, 50, 0.42), (0.50, 42, 0.34), (0.68, 36, 0.24))):
                sx, sy = ox, oy - L * u
                a = math.radians(90 - ang)
                ex, ey = sx + side * math.cos(a) * Wd * ln, sy - math.sin(a) * Wd * ln
                mx, my = (sx + ex) / 2 + side * 4, (sy + ey) / 2 + 6
                d.line([(sx * ss, sy * ss), (mx * ss, my * ss), (ex * ss, ey * ss)], fill=col, width=int(2.2 * ss), joint="curve")
    canvas = paint(canvas, veins)
    return canvas, ((0 - bx) / canvas.width, (0 - by) / canvas.height)

def draw_leaf(cv, x, y, L=200, Wd=180, rot=0, seed=0, scale=1.0, sy=1.0, depth=1.2, tone="leaf", lobes=0.0, jit=None, alpha=1.0):
    img, anc = leaf(L, Wd, seed, tone, lobes)
    place(cv, img, x, y, anchor=anc, rot=rot, scale=scale, sy=sy, depth=depth, jit=jit, alpha=alpha)

def bitter_leaf(L=110, seed=0):
    """Deeply 5-lobed leaf (bitter gourd style)."""
    pts = []
    for k in range(5):
        a = math.radians(-90 + (k - 2) * 42)
        tip = (math.cos(a) * L, math.sin(a) * L); nb = math.radians(-90 + (k - 2) * 42 + 21)
        pts += [(math.cos(a - .2) * L * .45, math.sin(a - .2) * L * .45), tip, (math.cos(a + .2) * L * .45, math.sin(a + .2) * L * .45)]
    pts += [(0, L * 0.12)]
    img, (ox, oy) = piece([catmull(pts, 4)], PAL["leaf"], seed, pad=6)
    return img, (-ox / img.width, -oy / img.height)

# ------------------------------------------------------------------ stems and tendrils
def stem(cv, pts, w0=22, w1=12, seed=0, depth=1.0, color=None, jit=None, alpha=1.0):
    """Paper stem ribbon along a path, with a light painted ridge."""
    if len(pts) < 2: return
    poly = band(catmull(pts, 10) if len(pts) > 2 else pts, w0, w1)
    img, (ox, oy) = piece([poly], color or PAL["leaf"], seed, pad=6, rough_amp=0.5)
    place(cv, img, ox, oy, anchor=(0, 0), depth=depth, jit=jit, alpha=alpha)

def tendril(cv, pts, w=8, seed=0, depth=0.8, color=None, jit=None, smooth=True, alpha=1.0, shadow=1.0):
    if len(pts) < 2: return
    path = catmull(pts, 8) if (smooth and len(pts) > 2) else pts
    poly = band(path, w, w * 0.55)
    img, (ox, oy) = piece([poly], color or PAL["leaf_light"], seed, pad=6, rough_amp=0.3, bevel=0.7)
    place(cv, img, ox, oy, anchor=(0, 0), depth=depth, jit=jit, alpha=alpha, shadow=shadow)

def curl_path(x, y, heading, length, curl, turns=1.4, n=60):
    """Tendril path that straightens out over its length then curls at the tip.
    heading in degrees (0 = right, 90 = up), curl 0..1 (0 straight, 1 tight spiral at the tip)."""
    pts = [(x, y)]; a = math.radians(heading); ds = length / n
    for i in range(1, n + 1):
        u = i / n
        k = curl * (u ** 2.4) * turns * 2 * math.pi / length * 3.2      # curvature grows toward the tip
        a += k * ds
        x += math.cos(a) * ds; y -= math.sin(a) * ds; pts.append((x, y))
    return pts

def helix(cx, y_top, y_bot, r, turns, progress=1.0, n_per_turn=28, phase=0.0, start_bottom=False):
    """Coil around a vertical support seen from the side: returns list of (x, y, z) points (z>0 = in front)."""
    N = max(2, int(turns * n_per_turn * progress))
    pts = []
    for i in range(N + 1):
        u = i / max(1, int(turns * n_per_turn))
        th = phase + 2 * math.pi * turns * u
        yy = (y_bot - (y_bot - y_top) * u) if start_bottom else (y_top + (y_bot - y_top) * u)
        pts.append((cx + r * math.cos(th), yy, math.sin(th)))
    return pts

def coil(cv_back, cv_front, cx, y_top, y_bot, r, turns, progress=1.0, w=8, seed=0, phase=0.0, start_bottom=False, color=None):
    """Draw a tendril coil: segments behind the stake on cv_back, in front on cv_front."""
    pts = helix(cx, y_top, y_bot, r, turns, progress, phase=phase, start_bottom=start_bottom)
    runs, cur, front = [], [], None
    for x, y, z in pts:
        f = z >= 0
        if front is None or f == front: cur.append((x, y))
        else:
            cur.append((x, y)); runs.append((front, cur)); cur = [(x, y)]
        front = f
    if cur: runs.append((front, cur))
    for i, (f, run) in enumerate(runs):
        if len(run) < 2: continue
        tgt = cv_front if f else cv_back
        tendril(tgt, run, w=w, seed=seed + i, depth=0.5 if f else 0.2, smooth=False,
                color=(color or PAL["leaf_light"]) if f else tuple(int(v * 0.78) for v in (color or PAL["leaf_light"])))

# ------------------------------------------------------------------ supports, soil
@functools.lru_cache(maxsize=32)
def bamboo(h=520, w=34, seed=0):
    """Bamboo stake: kraft-yellow strip, lighter ridge, darker node bands."""
    img, (ox, oy) = piece([rect_poly(0, 0, w, h)], PAL["bamboo"], seed, pad=6, rough_amp=0.6)
    hi, (hx, hy) = piece([rect_poly(w * 0.18, 4, w * 0.40, h - 4)], (226, 200, 140), seed + 1, pad=2, rough_amp=0.4, bevel=0)
    safe_paste(img, hi, hx - ox, hy - oy)
    d = ImageDraw.Draw(img)
    for k, yy in enumerate(np.arange(h * 0.18, h, h * 0.27)):
        node, (nx, ny) = piece([rect_poly(-2, yy - 5, w + 2, yy + 5)], (150, 118, 70), seed + 10 + k, pad=3, rough_amp=0.5)
        safe_paste(img, node, nx - ox, ny - oy)
    return img

def soil_mound(w=180, h=46, seed=0):
    pts = [(0, h)] + [(w * k / 12, h - math.sin(math.pi * k / 12) * h * (0.75 + 0.25 * hashrand(seed, k))) for k in range(13)] + [(w, h)]
    img, (ox, oy) = piece([pts], PAL["soil"], seed, pad=6, rough_amp=1.4)
    def specks(d, ss):
        for k in range(18):
            x = (hashrand(seed, k, 'x') * w - ox) * ss; y = ((0.55 + 0.4 * hashrand(seed, k, 'y')) * h - oy) * ss
            r = (1.5 + 2.5 * hashrand(seed, k, 'r')) * ss
            d.ellipse([x - r, y - r, x + r, y + r], fill=(130, 96, 70, 200) if k % 2 else (60, 40, 28, 200))
    return paint(img, specks)

# ------------------------------------------------------------------ cells, ions, membrane
def cell_piece(poly, color, seed=0, nucleus=True, outline=None, nuc_r=7, outline_w=4):
    img, (ox, oy) = piece([poly], color, seed, pad=5, rough_amp=0.5)
    if nucleus or outline:
        cx = sum(p[0] for p in poly) / len(poly) - ox; cy = sum(p[1] for p in poly) / len(poly) - oy
        def nuc(d, ss):
            if outline:
                d.polygon([((x - ox) * ss, (y - oy) * ss) for x, y in poly], outline=outline + (255,), width=int(outline_w * ss))
            if nucleus:
                r = nuc_r * ss; d.ellipse([cx * ss - r, cy * ss - r * .8, cx * ss + r, cy * ss + r * .8], fill=PAL["green_deep"] + (200,))
        img = paint(img, nuc)
    return img, (ox, oy)

@functools.lru_cache(maxsize=8)
def ion(r=26, seed=0):
    """Ca2+ token: mustard paper disc with 'Ca2+' in ink (superscript drawn small)."""
    img, (ox, oy) = piece([ellipse_poly(0, 0, r, r, 28)], PAL["mustard"], seed, pad=4, rough_amp=0.5)
    f1 = font("mono", int(r * 0.78)); f2 = font("mono", int(r * 0.46))
    t1 = text_img("Ca", f1, PAL["ink"], ink=False); t2 = text_img("2+", f2, PAL["ink"], ink=False)
    tw = t1.width + t2.width - 6
    x0 = -ox - tw / 2; y0 = -oy - t1.height / 2 + 2
    safe_paste(img, t1, x0, y0); safe_paste(img, t2, x0 + t1.width - 6, y0 - r * 0.22)
    return img

@functools.lru_cache(maxsize=4)
def magnifier(r=170, seed=0):
    """Paper magnifying glass ring + handle (lens left transparent; draw the magnified view under it)."""
    ring_o = ellipse_poly(0, 0, r + 26, r + 26, 64); ring_i = ellipse_poly(0, 0, r, r, 64)
    ring, (ox, oy) = piece([ring_o], PAL["kraft_dark"], seed, pad=8, holes=[ring_i], rough_amp=0.7)
    a = math.radians(-45); hx, hy = math.cos(a) * (r + 20), -math.sin(a) * (r + 20)
    L, hw = r * 1.15, 26
    dx, dy = math.cos(a), -math.sin(a); nx, ny = -dy, dx
    hpoly = [(hx + nx * hw, hy + ny * hw), (hx + dx * L + nx * hw, hy + dy * L + ny * hw),
             (hx + dx * L - nx * hw, hy + dy * L - ny * hw), (hx - nx * hw, hy - ny * hw)]
    handle, (px, py) = piece([round_rect_poly(0, 0, 1, 1, 0)], PAL["soil"], seed, pad=0)  # placeholder (unused)
    handle, (px, py) = piece([hpoly], PAL["soil"], seed + 1, pad=8, rough_amp=0.8)
    x0, y0 = min(ox, px), min(oy, py); x1 = max(ox + ring.width, px + handle.width); y1 = max(oy + ring.height, py + handle.height)
    img = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    safe_paste(img, handle, px - x0, py - y0); safe_paste(img, ring, ox - x0, oy - y0)
    # glint on the ring
    def glint(d, ss):
        cx, cy = -x0 * ss, -y0 * ss; rr = (r + 13) * ss
        d.arc([cx - rr, cy - rr, cx + rr, cy + rr], 200, 250, fill=(255, 240, 210, 150), width=int(5 * ss))
    img = paint(img, glint)
    return img, (-x0, -y0)

def lens_glass(cv, cx, cy, r):
    """Very light glass tint + highlight arc inside the lens."""
    lay = Image.new("RGBA", (int(2 * r + 4), int(2 * r + 4)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse([2, 2, 2 * r + 2, 2 * r + 2], fill=(220, 236, 240, 26))
    d.arc([r * 0.25, r * 0.25, r * 1.75, r * 1.75], 200, 255, fill=(255, 255, 255, 150), width=7)
    safe_paste(cv, lay, cx - r - 2, cy - r - 2)

def circle_mask(size, cx, cy, r):
    m = Image.new("L", (size[0] * 2, size[1] * 2), 0)
    ImageDraw.Draw(m).ellipse([(cx - r) * 2, (cy - r) * 2, (cx + r) * 2, (cy + r) * 2], fill=255)
    return m.resize(size, Image.LANCZOS)

# ------------------------------------------------------------------ cards and type
def headline_strip(text, size=92, ink=PAL["green_deep"], paper=PAL["cream"], seed=0, padx=30, pady=16, max_w=980):
    f = font("anton", size)
    while f.getlength(text) > max_w - 2 * padx and size > 40:
        size -= 4; f = font("anton", size)
    return tag(text, f, ink, paper, seed=seed, padx=padx, pady=pady, rough_amp=1.4)

def cutout_letters(text, size=96, seed=0, palette=None, tile_pad=12):
    """Each letter on its own scissor-cut tile (cutout letter assembly). Returns list of (img, advance)."""
    palette = palette or [(PAL["cream"], PAL["green_deep"]), (PAL["leaf"], PAL["cream"]), (PAL["mustard"], PAL["ink"]),
                          (PAL["kraft"], PAL["ink"]), (PAL["green_deep"], PAL["cream"]), (PAL["terracotta"], PAL["cream"])]
    f = font("anton", size); out = []
    for i, ch in enumerate(text):
        if ch == " ": out.append((None, size * 0.32)); continue
        paper, ink = palette[(i * 7 + seed) % len(palette)]
        t = text_img(ch, f, ink)
        w, h = t.width + 2 * tile_pad, t.height + tile_pad
        jx = [(hashrand(seed, i, k) - .5) * 8 for k in range(4)]
        poly = [(jx[0], jx[1]), (w + jx[2], jx[3] * .6), (w - jx[1] * .5, h + jx[0] * .5), (jx[3] * .5, h - jx[2] * .4)]
        img, (ox, oy) = piece([poly], paper, seed * 100 + i, pad=4, rough_amp=1.0)
        safe_paste(img, t, -ox + tile_pad, -oy + tile_pad * 0.35 - 4)
        out.append((img, w - 4))
    return out

def wrap(text, fnt, max_w):
    words = text.split(); lines = []; cur = ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if fnt.getlength(t) <= max_w: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def def_card(term, etym, definition, w=920, h=470, seed=0, fig="DEFINITION", term_size=84, def_size=34,
             illus=None, illus_w=0, color=None):
    """Textbook definition card: cream paper, dark-green serif term, kraft etymology tape, book-serif definition.
    Returns dict of layers so the scene can reveal parts progressively."""
    color = color or PAL["cream"]
    card, (ox, oy) = piece([rect_poly(0, 0, w, h)], color, seed, pad=8, rough_amp=1.6)
    d = ImageDraw.Draw(card)
    fm = font("mono", 22)
    d.text((-ox + 36, -oy + 26), fig, font=fm, fill=PAL["kraft_dark"] + (255,))
    stroke(card, [(-ox + 36, -oy + 62), (-ox + w - 36, -oy + 62)], width=2, color=PAL["kraft_dark"], seed=seed, wobble=0.4)
    text_w = w - 72 - illus_w
    tf = font("serif", term_size)
    while tf.getlength(term) > text_w and term_size > 40:
        term_size -= 4; tf = font("serif", term_size)
    term_img = text_img(term, tf, PAL["green_deep"])
    et_img = tag(etym, font("mono", 25), PAL["ink"], PAL["kraft"], seed=seed + 3, padx=16, pady=9, rough_amp=0.9) if etym else None
    bf = font("book", def_size, 400)
    lines = wrap(definition, bf, text_w)
    def_imgs = [text_img(l, bf, PAL["ink"]) for l in lines]
    layout = dict(card=card, origin=(ox, oy), w=w, h=h, term=term_img, term_pos=(36, 78), etym=et_img,
                  etym_pos=(36, 78 + term_img.height + 8), defs=def_imgs,
                  def_pos=(38, 78 + term_img.height + 8 + (et_img.height + 14 if et_img else 0)),
                  line_h=int(def_size * 1.42))
    return layout

def compose_card(layout, reveal_term=1.0, reveal_etym=1.0, reveal_def=1.0, highlight=None):
    """Render a def_card layout with progressive reveal (typewriter for the definition). highlight: list of
    (line_index, x0_frac, x1_frac, progress) mustard highlighter strips under words."""
    card = layout["card"].copy(); ox, oy = layout["origin"]
    if highlight:
        for li, f0, f1, pr in highlight:
            if pr <= 0 or li >= len(layout["defs"]): continue
            im = layout["defs"][li]; x0 = layout["def_pos"][0] - ox + im.width * f0
            x1 = x0 + (im.width * (f1 - f0)) * clamp(pr)
            y = layout["def_pos"][1] - oy + li * layout["line_h"] + im.height * 0.55
            hl, (hx, hy) = piece([rect_poly(x0, y - 15, x1, y + 15)], PAL["mustard"], 77 + li, pad=2, rough_amp=1.2, bevel=0)
            a = np.array(hl.getchannel("A"), np.float32) * 0.55; hl.putalpha(Image.fromarray(a.astype(np.uint8)))
            safe_paste(card, hl, hx, hy)
    if reveal_term > 0:
        t = layout["term"]
        if reveal_term < 1: t = t.crop((0, 0, max(1, int(t.width * reveal_term)), t.height))
        safe_paste(card, t, layout["term_pos"][0] - ox, layout["term_pos"][1] - oy)
    if layout["etym"] is not None and reveal_etym > 0:
        e = layout["etym"]
        if reveal_etym < 1: e = e.crop((0, 0, max(1, int(e.width * reveal_etym)), e.height))
        safe_paste(card, e, layout["etym_pos"][0] - ox, layout["etym_pos"][1] - oy)
    if reveal_def > 0:
        total = sum(im.width for im in layout["defs"]); shown = total * reveal_def
        for i, im in enumerate(layout["defs"]):
            if shown <= 0: break
            part = im if shown >= im.width else im.crop((0, 0, int(shown), im.height))
            safe_paste(card, part, layout["def_pos"][0] - ox, layout["def_pos"][1] - oy + i * layout["line_h"])
            shown -= im.width
    return card

def sheet_bg(fig_text, seed=0, color=None, grid=True):
    """Full-screen field-notes sheet: warm off-white paper, faint pencil grid, mono header strip, vignette."""
    color = color or PAL["paper"]
    arr = tex_crop(color, W, H, seed).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = ((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.70)) ** 2
    arr *= (1 - 0.13 * np.clip(v, 0, 1.4))[..., None]
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    if grid:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for x in range(60, W, 60): d.line([(x, 0), (x, H)], fill=(120, 140, 150, 16), width=1)
        for y in range(60, H, 60): d.line([(0, y), (W, y)], fill=(120, 140, 150, 16), width=1)
        img = Image.alpha_composite(img, lay)
    d = ImageDraw.Draw(img); fm = font("mono", 24)
    d.text((70, 104), "@agri_alchemist  ·  FIELD NOTES", font=fm, fill=(90, 74, 56, 200))
    tw = fm.getlength(fig_text); d.text((W - 70 - tw, 104), fig_text, font=fm, fill=(90, 74, 56, 200))
    stroke(img, [(70, 146), (W - 70, 146)], width=2, color=(110, 92, 70), seed=seed + 4, wobble=0.6, alpha=0.7)
    return img

def bubble(text, size=86, seed=0, paper=PAL["cream"], ink=PAL["green_deep"]):
    f = font("anton", size); t = text_img(text, f, ink)
    w, h = t.width + 80, t.height + 50
    body = round_rect_poly(0, 0, w, h, 46, 8)
    tail = [(w * 0.42, h - 4), (w * 0.52, h + 62), (w * 0.60, h - 4)]
    img, (ox, oy) = piece([body, tail], paper, seed, pad=8, rough_amp=1.2)
    safe_paste(img, t, -ox + 40, -oy + 18)
    return img, (w * 0.52 - ox) / img.width, (h + 62 - oy) / img.height

def star_burst(r=40, seed=0, color=None):
    pts = []
    for k in range(16):
        rr = r if k % 2 == 0 else r * 0.45
        a = 2 * math.pi * k / 16; pts.append((math.cos(a) * rr, math.sin(a) * rr))
    img, _ = piece([pts], color or PAL["mustard"], seed, pad=4, rough_amp=0.8)
    return img

def sprout_emblem(s=1.0, seed=0):
    """Brand mark: two cut-paper leaves rising from a soil arc inside a kraft ring."""
    cv = Image.new("RGBA", (int(220 * s), int(220 * s)), (0, 0, 0, 0)); c = 110 * s
    ring, (ox, oy) = piece([ellipse_poly(c, c, 100 * s, 100 * s, 56)], PAL["green_deep"], seed, pad=0,
                           holes=[ellipse_poly(c, c, 88 * s, 88 * s, 56)], rough_amp=0.6)
    safe_paste(cv, ring, ox, oy)
    soil, (sx, sy) = piece([[(c - 70 * s, c + 52 * s)] + [(c - 70 * s + 140 * s * k / 10, c + 52 * s - math.sin(math.pi * k / 10) * 26 * s) for k in range(11)] + [(c + 70 * s, c + 52 * s)]],
                           PAL["soil"], seed + 1, pad=0, rough_amp=0.8)
    safe_paste(cv, soil, sx, sy)
    stem_p = band([(c, c + 34 * s), (c - 2 * s, c), (c, c - 30 * s)], 9 * s, 6 * s, taper_end=False)
    st, (tx, ty) = piece([stem_p], PAL["leaf"], seed + 2, pad=0, rough_amp=0.3)
    safe_paste(cv, st, tx, ty)
    for side in (-1, 1):
        img, anc = leaf(int(70 * s), int(56 * s), seed + 5 + side, "leaf")
        place(cv, img, c, c - 18 * s, anchor=anc, rot=-side * 52, depth=0.4, shadow=0.6)
    return cv


@functools.lru_cache(maxsize=4)
def vellum(w=980, h=670, seed=0, opacity=0.66):
    """Translucent tracing-paper panel with torn edges: lifts paper pieces off the busy background while the
    footage still shows through."""
    sheet, m = torn_sheet(w, h, (250, 248, 241), edges="tlbr", seed=seed, amp=7, rim_color=(255, 255, 255), rim_w=(2, 6))
    a = np.array(sheet.getchannel("A"), np.float32) * opacity
    sheet.putalpha(Image.fromarray(a.astype(np.uint8)))
    return sheet

def word_span(text, word, fnt, max_w):
    """(line_index, x0_frac, x1_frac) of `word` in `text` wrapped to max_w."""
    lines = wrap(text, fnt, max_w)
    for i, l in enumerate(lines):
        j = l.find(word)
        if j >= 0:
            tot = fnt.getlength(l) or 1
            return i, fnt.getlength(l[:j]) / tot, fnt.getlength(l[:j + len(word)]) / tot
    return 0, 0.0, 0.0
