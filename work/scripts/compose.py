#!/usr/bin/env python3
"""Compose the reel: graded + punched-in talking head, paper-cut overlays and full-screen paper sheets.

  compose.py --stills 0.5,5.9,...        -> edit/stills/*.jpg + contact sheet (for checking)
  compose.py --render [--from A --to B]  -> edit/video_nocap.mp4 (no audio, no captions)
"""
import argparse, math, os, subprocess, sys, time
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from papercut import *
import timeline as TL
import scenes as SC

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "raw", "source.mp4")
SW, SH = 720, 1280
GRADE = ("eq=contrast=1.05:saturation=1.05:gamma=1.03,"
         "curves=master='0/0.012 0.22/0.235 0.5/0.512 0.80/0.79 1/0.965',"
         "colorbalance=rm=0.022:gm=0.004:bm=-0.018:rh=-0.008:bh=0.01")

# ------------------------------------------------------------------ paper transitions
_EDGE = {}
def edge_profile(key, n, amp, seed):
    if key not in _EDGE:
        _EDGE[key] = (fractal1d(n, seed, 6, 5) * amp, (fractal1d(n, seed + 7, 4, 8) * .5 + .5) * 6 + 3)
    return _EDGE[key]

def moved_sheet(img, dx, dy, side, seed=11):
    """The sheet `img` translated by (dx, dy) with its leading `side` edge torn (white fibrous rim + soft shadow)."""
    n = 240; f, r = edge_profile((side, seed), n, 13, seed)
    if side in "tb":
        y_edge = 0 if side == "t" else H
        col = [(W * k / (n - 1), y_edge - (f[k] if side == "t" else -f[k])) for k in range(n)]
        rim = [(W * k / (n - 1), y_edge - ((f[k] + r[k]) if side == "t" else -(f[k] + r[k]))) for k in range(n)]
        far = [(W + 40, H + 40 if side == "t" else -40), (-40, H + 40 if side == "t" else -40)]
    else:
        x_edge = 0 if side == "l" else W
        col = [(x_edge - (f[k] if side == "l" else -f[k]), H * k / (n - 1)) for k in range(n)]
        rim = [(x_edge - ((f[k] + r[k]) if side == "l" else -(f[k] + r[k])), H * k / (n - 1)) for k in range(n)]
        far = [(W + 40 if side == "l" else -40, H + 40), (W + 40 if side == "l" else -40, -40)]
    sh = lambda P: [(x + dx, y + dy) for x, y in P]
    m_col = mask_from([sh(col + far)], (W, H), ss=1)
    m_rim = mask_from([sh(rim + far)], (W, H), ss=1)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow = m_rim.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.42))
    sl = Image.new("RGBA", (W, H), SHADOW_RGB + (0,)); sl.putalpha(shadow)
    out.alpha_composite(sl, (0, 0)) if True else None
    rimimg = Image.new("RGBA", (W, H), PAL["white"] + (255,)); rimimg.putalpha(m_rim)
    out.alpha_composite(rimimg)
    content = Image.new("RGBA", (W, H), (0, 0, 0, 0)); safe_paste(content, img, dx, dy)
    content.putalpha(ImageChops_multiply(content.getchannel("A"), m_col))
    out.alpha_composite(content)
    return out

def ImageChops_multiply(a, b):
    from PIL import ImageChops
    return ImageChops.multiply(a, b)

def torn_halves(img, p, seed=5):
    """Sheet torn top to bottom and pulled apart by p (0 closed .. 1 gone). Each half shows a white fibrous rim."""
    left, right, off, line = torn_split_masks(p, seed)
    rimw = edge_profile(("split", seed), len(line), 1, seed + 3)[1]
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for sgn in (-1, 1):
        o_ = sgn * off
        col_line = [(x + o_, y) for x, y in line]
        rim_line = [(x - sgn * rimw[k] * (1.5 if sgn < 0 else 0.6), y) for k, (x, y) in enumerate(col_line)]
        rim_line_out = [(x + (-sgn) * rimw[k] * (1.5 if sgn < 0 else 0.6), y) for k, (x, y) in enumerate(col_line)]
        edge = -40 + o_ if sgn < 0 else W + 40 + o_
        col_poly = [(edge, -40)] + [(x + sgn * 1.5 * (rimw[k] if sgn < 0 else 0), y) for k, (x, y) in enumerate(col_line)] + [(edge, H + 40)]
        rim_poly = [(edge, -40)] + [(x - sgn * rimw[k] * 1.2, y) for k, (x, y) in enumerate(col_line)] + [(edge, H + 40)]
        m_col = mask_from([col_poly], (W, H), ss=1); m_rim = mask_from([rim_poly], (W, H), ss=1)
        shadow = m_rim.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.40))
        sl = Image.new("RGBA", (W, H), SHADOW_RGB + (0,)); sl.putalpha(shadow); out.alpha_composite(sl)
        rimimg = Image.new("RGBA", (W, H), PAL["white"] + (255,)); rimimg.putalpha(m_rim); out.alpha_composite(rimimg)
        content = Image.new("RGBA", (W, H), (0, 0, 0, 0)); safe_paste(content, img, o_, 0)
        content.putalpha(ImageChops_multiply(content.getchannel("A"), m_col)); out.alpha_composite(content)
    return out

def full_layer(t):
    """Return (RGBA layer, opaque) for the full-screen paper sheet active at t, or (None, False)."""
    for t_in, t_out, enter, exit_, fn in SC.FULL:
        if t_in <= t < t_out + SC.T_OUT:
            if t < t_in + SC.T_IN:
                p = (t - t_in) / SC.T_IN; style = enter; mode = "in"
            elif t < t_out:
                return fn(t, step_of(t)), True
            else:
                p = (t - t_out) / SC.T_OUT; style = exit_; mode = "out"
            img = fn(min(max(t, t_in + 0.001), t_out - 0.001) if mode == "out" else t, step_of(t))
            if style == "slide_up": return moved_sheet(img, 0, H * (1 - e_out(p)), "t"), False
            if style == "slide_left": return moved_sheet(img, W * (1 - e_out(p)), 0, "l"), False
            if style == "slide_right": return moved_sheet(img, -W * (1 - e_out(p)), 0, "r"), False
            if style == "slide_down": return moved_sheet(img, 0, H * e_in(p) * 1.05, "t"), False
            if style == "tear_open": return torn_halves(img, p), False
            if style == "tear_in": return torn_halves(img, 1 - e_out(p)), False
    return None, False

def overlay(t):
    """Paper layer for output time t (already quantized to a stop-motion step)."""
    st = step_of(t)
    lay, opaque = full_layer(t)
    if opaque: return lay, True
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for fn in SC.STAGE: fn(cv, t, st)
    if lay is not None: cv.alpha_composite(lay)
    return cv, False

# ------------------------------------------------------------------ base footage
def zoom_frame(src_rgb, t):
    """720x1280 graded frame -> 1080x1920 with the punch-in for output time t."""
    z = TL.zoom_at(t)
    cw, ch = SW / z, SH / z
    x0 = TL.FX * (SW - cw); y0 = TL.FY * (SH - ch)
    im = Image.fromarray(src_rgb).resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
    return im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=38, threshold=3))

def grab_src(src_t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{src_t:.3f}", "-i", SRC, "-frames:v", "1", "-vf", GRADE,
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.uint8)[:SW * SH * 3].reshape(SH, SW, 3)

def still(t):
    tq = quant(t)
    lay, opaque = overlay(tq)
    if opaque: return lay.convert("RGB")
    src_t = TL.src_of(min(t, TL.CUT_TOTAL - 1 / 30))
    base = zoom_frame(grab_src(src_t), t).convert("RGBA")
    base.alpha_composite(lay)
    return base.convert("RGB")

def base_pipe_cmd():
    parts = []; labels = []
    for i, (a, b) in enumerate(TL.EDL):
        parts.append(f"[0:v]trim=start={a:.4f}:end={b:.4f},setpts=PTS-STARTPTS[v{i}]"); labels.append(f"[v{i}]")
    fc = ";".join(parts) + f";{''.join(labels)}concat=n={len(TL.EDL)}:v=1:a=0[vc];[vc]fps=30,{GRADE},format=rgb24[out]"
    return ["ffmpeg", "-v", "error", "-i", SRC, "-filter_complex", fc, "-map", "[out]", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]

def render(out_path, t_from=0.0, t_to=None, crf=10):
    t_to = t_to or TL.TOTAL
    n_total = int(round(TL.TOTAL * 30)); n_cut = int(round(TL.CUT_TOTAL * 30))
    f0, f1 = int(round(t_from * 30)), int(round(t_to * 30))
    dec = subprocess.Popen(base_pipe_cmd(), stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30",
                            "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-pix_fmt", "yuv420p", out_path],
                           stdin=subprocess.PIPE)
    fsz = SW * SH * 3; last = None; cache_key = None; cache = None; t0 = time.time()
    for i in range(n_total):
        if i < n_cut:
            buf = dec.stdout.read(fsz)
            if len(buf) == fsz: last = np.frombuffer(buf, np.uint8).reshape(SH, SW, 3)
        if i < f0: continue
        if i >= f1: break
        t = i / 30; tq = quant(t)
        if cache_key != tq:
            cache = overlay(tq); cache_key = tq
        lay, opaque = cache
        if opaque: frame = lay.convert("RGB")
        else:
            src = last
            base = zoom_frame(src, t).convert("RGBA"); base.alpha_composite(lay); frame = base.convert("RGB")
        enc.stdin.write(frame.tobytes())
        if i % 60 == 0:
            el = time.time() - t0; done = i - f0 + 1
            print(f"  frame {i}/{f1} t={t:5.2f}s  {el:6.1f}s elapsed, eta {el / done * (f1 - i):6.1f}s", flush=True)
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.kill()
    print("wrote", out_path)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills"); ap.add_argument("--render", action="store_true")
    ap.add_argument("--from", dest="t_from", type=float, default=0.0); ap.add_argument("--to", dest="t_to", type=float)
    ap.add_argument("-o", "--out", default=os.path.join(ROOT, "edit", "video_nocap.mp4"))
    ap.add_argument("--tag", default="s")
    a = ap.parse_args()
    if a.stills:
        od = os.path.join(ROOT, "edit", "stills"); os.makedirs(od, exist_ok=True)
        paths = []
        for ts in a.stills.split(","):
            t = float(ts); t0 = time.time(); im = still(t)
            p = os.path.join(od, f"{a.tag}_{t:06.2f}.jpg"); im.save(p, quality=88); paths.append(p)
            print(f"{t:6.2f}s  {time.time() - t0:5.2f}s  {p}", flush=True)
        # contact sheet
        ims = [Image.open(p).resize((270, 480)) for p in paths]
        cols = min(6, len(ims)); rows = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 274, rows * 504), (20, 20, 20))
        from PIL import ImageDraw
        for k, (im, p) in enumerate(zip(ims, paths)):
            x, y = (k % cols) * 274, (k // cols) * 504; sheet.paste(im, (x + 2, y + 2))
            ImageDraw.Draw(sheet).text((x + 6, y + 484), os.path.basename(p), fill=(255, 255, 0))
        sheet.save(os.path.join(od, f"sheet_{a.tag}.jpg"), quality=88)
        print("sheet", os.path.join(od, f"sheet_{a.tag}.jpg"))
    if a.render:
        render(a.out, a.t_from, a.t_to)
