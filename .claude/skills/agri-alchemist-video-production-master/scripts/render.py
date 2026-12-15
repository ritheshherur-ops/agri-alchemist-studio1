#!/usr/bin/env python3
"""Agri Alchemist reel renderer: plan.json -> finished 9:16 MP4.

Pipeline (production-correctness rules from video-use, kept on purpose):
  1. every segment is rendered on its own (crop, speed, grade, graphics, 30 ms audio fades)
  2. segments are joined with a lossless concat (-c copy)
  3. a final pass adds captions LAST, mixes voice + ducked music + sfx, and
     normalises to -14 LUFS / -1 dBTP (the level every reference was delivered at)

Usage:
  render.py plan.json [-o out.mp4] [--preview] [--keep]
See templates/plan.example.json and references/plan-format.md for the plan format.
"""
import argparse, json, math, os, re, shutil, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONTS = os.path.join(ROOT, "assets", "fonts")
SFX = os.path.join(ROOT, "assets", "sfx")

DEFAULT_BRAND = {
    "name": "AGRI ALCHEMIST",
    "handle": "@agri_alchemist",
    "paper": "#D9C9A6", "paper_dark": "#17150F", "ink": "#1F1B16", "white": "#F7F3EA",
    "accent": "#E8601C",        # saffron orange: line 2 of every headline
    "accent_alt": "#C8302A",    # sindoor red: warnings, myths, "WHY?" beats
    "leaf": "#2F6B3A",          # chlorophyll green: correct / healthy / science-true
    "tape": "#EFE6CF",
    "headline_font": "Anton-Regular.ttf", "mono_font": "SpaceMono-Bold.ttf",
    "caption_font": "Montserrat.ttf", "serif_font": "InstrumentSerif-Italic.ttf",
    # "luxe" look: Cinzel caps (tracked) + Playfair Display italic, champagne-gold hairlines
    "lux_caps_font": "Cinzel-SemiBold.ttf", "lux_serif_font": "PlayfairDisplay-SemiBold.ttf",
    "lux_italic_font": "PlayfairDisplay-SemiBoldItalic.ttf", "gold": "#E9C27A",
}

def tracked(d, xy, text, f, fill, track):
    """Draw text with extra letter spacing (track = px between letters)."""
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill); x += f.getlength(ch) + track

def tracked_len(text, f, track):
    return sum(f.getlength(c) for c in text) + track * max(len(text) - 1, 0)

def luxe_headline_png(brand, lines, W, H, path, colors=None):
    """Luxury headline: line 1 tracked Cinzel caps + gold hairline, line 2 large Playfair italic. Centred."""
    out, y = [], 0
    for i, ln in enumerate(lines):
        first = i == 0 and len(lines) > 1
        col = colors[i] if colors and i < len(colors) else (brand["white"] if first else brand["gold"])
        if first:
            ln = ln.upper(); size = 50; track = 9
            while size > 26 and tracked_len(ln, font(brand, "lux_caps_font", size), track) > W * 0.84: size -= 2
            f = font(brand, "lux_caps_font", size); tw = tracked_len(ln, f, track)
        else:
            size = 128
            while size > 40 and font(brand, "lux_italic_font", size).getlength(ln) > W * 0.86: size -= 4
            f = font(brand, "lux_italic_font", size); tw = f.getlength(ln); track = 0
        lh = int(size * 1.35) + (26 if first else 0)
        im = Image.new("RGBA", (W, lh + 30), (0, 0, 0, 0))
        x = int((W - tw) / 2)
        shd = Image.new("RGBA", im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(shd)
        (tracked(sd, (x + 2, 5), ln, f, (0, 0, 0, 150), track) if first else sd.text((x + 2, 5), ln, font=f, fill=(0, 0, 0, 150)))
        im = Image.alpha_composite(im, shd.filter(ImageFilter.GaussianBlur(7))); d = ImageDraw.Draw(im)
        if first:
            tracked(d, (x, 0), ln, f, hexrgb(col), track)
            ry = int(size * 1.22) + 6; rw = int(min(tw, W * 0.5) * 0.5)
            d.line([(W // 2 - rw // 2, ry), (W // 2 + rw // 2, ry)], fill=hexrgb(brand["gold"], 230), width=2)
            d.ellipse([W // 2 - 4, ry - 4, W // 2 + 4, ry + 4], fill=hexrgb(brand["gold"]))
        else:
            d.text((x, 0), ln, font=f, fill=hexrgb(col))
        p = f"{path}_l{i}.png"; im.save(p); out.append((p, y)); y += lh
    return out, y

def luxe_label_png(brand, text, W, path):
    """Tracked Cinzel caps in a dark translucent capsule with a thin gold border."""
    text = text.upper(); size = 30; track = 6
    while size > 18 and tracked_len(text, font(brand, "lux_caps_font", size), track) > W * 0.70: size -= 2
    f = font(brand, "lux_caps_font", size); tw = int(tracked_len(text, f, track)); padx, h = 40, int(size * 2.3)
    im = Image.new("RGBA", (tw + padx * 2 + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 10 + tw + padx * 2, 10 + h], radius=h // 2, fill=(20, 14, 8, 150),
                        outline=hexrgb(brand["gold"], 235), width=2)
    tracked(d, (10 + padx, 10 + (h - size) // 2 - 4), text, f, hexrgb(brand["white"]), track)
    im.save(path); return path, im.size

def sh(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        sys.stderr.write(" ".join(map(str, cmd))[:2000] + "\n" + r.stderr[-3000:])
        raise SystemExit(f"command failed: {cmd[0]}")
    return r

def probe(path):
    r = sh(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height",
            "-of", "json", path])
    j = json.loads(r.stdout)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    a = any(s["codec_type"] == "audio" for s in j["streams"])
    return dict(dur=float(j["format"]["duration"]), w=v and v["width"], h=v and v["height"], audio=a)

def hexrgb(h, a=255):
    h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (a,)

def font(brand, key, size):
    return ImageFont.truetype(os.path.join(FONTS, brand[key]), size)

# ---------------------------------------------------------------- graphics (PIL -> PNG)
def fit_size(brand, key, text, max_w, start):
    s = start
    while s > 30 and font(brand, key, s).getlength(text) > max_w: s -= 4
    return s

def headline_png(brand, lines, W, H, path, on="footage", colors=None):
    """Two-tone stacked headline (refs 7 & 9): line 1 ink/white, line 2 accent, condensed caps.
    Returns (png, height). Each line is its own PNG so they can animate in one after another."""
    out = []
    first_col = brand["ink"] if on == "paper" else brand["white"]
    y = 0
    for i, ln in enumerate(lines):
        ln = ln.upper()
        base = 118 if i == 0 else 150
        if len(lines) == 1: base = 150
        size = fit_size(brand, "headline_font", ln, W * 0.86, base)
        f = font(brand, "headline_font", size)
        col = (colors[i] if colors and i < len(colors) else
               (first_col if (i == 0 and len(lines) > 1) else brand["accent"]))
        bbox = f.getbbox(ln); lh = bbox[3] + 10
        im = Image.new("RGBA", (W, lh + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        x = int(W * 0.07)
        if on == "footage":  # soft shadow for legibility on real footage
            sh_im = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh_im).text((x + 3, 6), ln, font=f, fill=(0, 0, 0, 170))
            im = Image.alpha_composite(im, sh_im.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(im)
        d.text((x, 0), ln, font=f, fill=hexrgb(col))
        p = f"{path}_l{i}.png"; im.save(p); out.append((p, y)); y += int(size * 0.98)
    return out, y

def label_png(brand, text, W, path, style="tape"):
    """Small monospace caps label (refs 7 & 9 'tape' / 'tag'), e.g. 'SAPTA = 7 · PARNI = LEAVES'."""
    text = text.upper(); size = 34
    while size > 20 and font(brand, "mono_font", size).getlength(text) > W * 0.80: size -= 2
    f = font(brand, "mono_font", size)
    tw = int(f.getlength(text)); pad = 28; h = 78
    im = Image.new("RGBA", (tw + pad * 2 + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if style == "tag":  # solid accent tag, white text
        d.rectangle([10, 10, 10 + tw + pad * 2, 10 + h], fill=hexrgb(brand["accent_alt"])); col = brand["white"]
    else:  # cream tape with torn-looking ends and soft shadow
        shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rectangle([14, 16, 14 + tw + pad * 2, 16 + h], fill=(0, 0, 0, 90))
        im = Image.alpha_composite(im, shadow.filter(ImageFilter.GaussianBlur(5))); d = ImageDraw.Draw(im)
        pts = [(10, 10)] + [(10 + tw + pad * 2 - (6 if k % 2 else 0), 10 + k * h / 6) for k in range(7)] + \
              [(10, 10 + h)] + [(10 + (6 if k % 2 else 0), 10 + h - k * h / 6) for k in range(7)]
        d.polygon(pts, fill=hexrgb(brand["tape"], 245)); col = brand["ink"]
    d.text((10 + pad, 10 + (h - size - 6) // 2), text, font=f, fill=hexrgb(col))
    im.save(path); return path, im.size

def paper_bg(brand, W, H, path, dark=False, header="", fig=None, seed=1):
    """Field-guide paper (refs 7 & 9): warm paper, faint fold grid, monospace header strip."""
    import random; random.seed(seed)
    base = hexrgb(brand["paper_dark"] if dark else brand["paper"])
    im = Image.new("RGBA", (W, H), base)
    noise = Image.effect_noise((W // 2, H // 2), 22).convert("L").resize((W, H))
    tint = Image.new("RGBA", (W, H), (0, 0, 0, 0)); tint.putalpha(noise.point(lambda v: int(abs(v - 128) * 0.35)))
    im = Image.alpha_composite(im, tint)
    d = ImageDraw.Draw(im); line = (0, 0, 0, 22) if not dark else (255, 255, 255, 6)
    for k in range(1, 3): d.line([(W * k // 3, 0), (W * k // 3, H)], fill=line, width=2)
    for k in range(1, 4): d.line([(0, H * k // 4), (W, H * k // 4)], fill=line, width=2)
    vig = Image.new("L", (W, H), 0); ImageDraw.Draw(vig).ellipse([-W * .3, -H * .2, W * 1.3, H * 1.2], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(160)); dark_l = Image.new("RGBA", (W, H), (0, 0, 0, 110))
    dark_l.putalpha(vig.point(lambda v: 110 - int(v * 110 / 255))); im = Image.alpha_composite(im, dark_l)
    if header is not None:
        f = font(brand, "mono_font", 24); c = (0, 0, 0, 130) if not dark else (255, 255, 255, 110)
        d = ImageDraw.Draw(im); y = int(H * 0.055)
        d.text((int(W * .07), y), f"{brand['handle']}  ·  {header.upper()}", font=f, fill=c)
        if fig is not None:
            t = f"FIG. {fig}"; d.text((W - int(W * .07) - f.getlength(t), y), t, font=f, fill=c)
        d.line([(int(W * .07), y + 40), (W - int(W * .07), y + 40)], fill=c, width=2)
    im.convert("RGB").save(path); return path

def scrim_png(W, H, path, top=True):
    """Top gradient so headlines read on bright footage without a box."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); hh = int(H * 0.36)
    for y in range(hh):
        a = int(150 * (1 - y / hh) ** 1.6)
        yy = y if top else H - 1 - y
        d.line([(0, yy), (W, yy)], fill=(0, 0, 0, a))
    im.save(path); return path

def frame_png(W, H, iw, ih, path, brand):
    """White photo border + shadow + two tape strips, placed behind/around an inset clip."""
    b = 18; im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x0, y0 = (W - iw) // 2 - b, 0
    sh_ = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh_).rectangle([x0 + 10, y0 + 16, x0 + iw + 2 * b + 10, y0 + ih + 2 * b + 16], fill=(0, 0, 0, 120))
    im = Image.alpha_composite(im, sh_.filter(ImageFilter.GaussianBlur(14)))
    ImageDraw.Draw(im).rectangle([x0, y0, x0 + iw + 2 * b, y0 + ih + 2 * b], fill=hexrgb("#F4EFE4"))
    im.save(path); return path, x0 + b, y0 + b

# ---------------------------------------------------------------- grades (no CSS-style filters: ffmpeg only)
GRADES = {
    "none": "",
    "natural": "eq=contrast=1.04:saturation=1.06",
    "garden-warm": "eq=contrast=1.06:saturation=1.12:gamma=0.98,colorbalance=rs=.03:gs=.01:bs=-.04:rm=.02:bm=-.02",
    "morning-soft": "eq=contrast=0.97:brightness=0.02:saturation=1.04,colorbalance=rh=.03:bh=-.03",
    "dusk": "eq=contrast=1.08:saturation=1.05,colorbalance=rs=.05:bs=.04:rh=.04:bh=-.05",
    "night-moody": "eq=contrast=1.10:brightness=-0.04:saturation=0.92,colorbalance=bs=.06:bm=.03",
    "macro-pop": "eq=contrast=1.08:saturation=1.18,unsharp=5:5:0.6",
    "archive-bw": "hue=s=0,eq=contrast=1.12",
    # phone footage that looks flat/dull: light denoise, contrast, vibrance, warm highlights, sharpen
    "promo-vivid": "hqdn3d=1.2:1.2:3:3,eq=contrast=1.10:brightness=0.015:saturation=1.08:gamma=0.97,"
                   "vibrance=intensity=0.28,colorbalance=rh=.03:gh=.01:bh=-.03:bs=.02,unsharp=5:5:0.7:5:5:0",
}

# ---------------------------------------------------------------- segment rendering
def render_segment(i, seg, plan, brand, tmp, W, H, fps, preview):
    kind = seg.get("type", "clip")
    out = os.path.join(tmp, f"seg_{i:03d}.mp4")
    inputs, fc, audio_map = [], [], None
    grade = GRADES.get(seg.get("grade", plan.get("grade", "natural")), seg.get("grade", ""))
    speed = float(seg.get("speed", 1.0))

    if kind == "clip":
        src = seg["src"]; p = probe(src)
        t_in, t_out = float(seg.get("in", 0)), float(seg.get("out", p["dur"]))
        dur = (t_out - t_in) / speed
        inputs += ["-ss", f"{t_in:.3f}", "-t", f"{t_out - t_in:.3f}", "-i", src]
        z = float(seg.get("zoom", 1.0)); push = float(seg.get("push", 0.0))  # push: extra zoom reached at end
        fx = float(seg.get("focus_x", 0.5)); fy = float(seg.get("focus_y", 0.45))
        cover = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
        if z != 1 or push:
            zexpr = f"({z}+{push}*t/{max(dur,0.01):.3f})" if push else f"{z}"
            zoomf = (f"scale=w='trunc({W}*{zexpr}/2)*2':h='trunc({H}*{zexpr}/2)*2':eval=frame:flags=lanczos,"
                     f"crop={W}:{H}:x='(iw-{W})*{fx}':y='(ih-{H})*{fy}'")
            cover += "," + zoomf
        vf = f"[0:v]setpts=(PTS-STARTPTS)/{speed},fps={fps},{cover}" + (f",{grade}" if grade else "") + ",setsar=1,format=yuva420p[base]"
        fc.append(vf)
        keep_audio = seg.get("audio", "keep") == "keep" and p["audio"]
        if keep_audio:
            at = []
            s = speed
            while s > 2.0: at.append("atempo=2.0"); s /= 2
            while s < 0.5: at.append("atempo=0.5"); s *= 2
            at.append(f"atempo={s:.4f}")
            fc.append(f"[0:a]asetpts=PTS-STARTPTS,{','.join(at)},aresample=48000,"
                      f"afade=t=in:st=0:d=0.03,afade=t=out:st={max(dur-0.03,0):.3f}:d=0.03[aout]")
            audio_map = "[aout]"
        on = "footage"
    elif kind == "card":  # field-guide paper / dark card, optional inset real clip or photo
        dur = float(seg["dur"]); dark = seg.get("bg", "paper") == "dark"
        bg = paper_bg(brand, W, H, os.path.join(tmp, f"bg_{i}.png"), dark=dark,
                      header=seg.get("header", "FIELD NOTES"), fig=seg.get("fig"), seed=i)
        inputs += ["-loop", "1", "-t", f"{dur:.3f}", "-i", bg]
        fc.append(f"[0:v]fps={fps},scale={W}:{H},format=yuva420p[bg0]")
        last = "[bg0]"
        if seg.get("media"):
            m = seg["media"]; mi = len([x for x in inputs if x == "-i"])
            is_img = m.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
            iw = int(W * float(seg.get("media_w", 0.74))) // 2 * 2
            ih = int(iw * float(seg.get("media_aspect", 1.25))) // 2 * 2
            if is_img: inputs += ["-loop", "1", "-t", f"{dur:.3f}", "-i", m]
            else: inputs += ["-ss", f"{float(seg.get('media_in', 0)):.3f}", "-t", f"{dur * speed:.3f}", "-i", m]
            fr, ox, oy = frame_png(W, H, iw, ih, os.path.join(tmp, f"frame_{i}.png"), brand)
            fi = mi + 1; inputs += ["-loop", "1", "-t", f"{dur:.3f}", "-i", fr]
            my = int(H * float(seg.get("media_y", 0.30)))
            kb = f"scale=w='trunc({iw}*(1.0+0.05*t/{dur:.3f})/2)*2':h='trunc({ih}*(1.0+0.05*t/{dur:.3f})/2)*2':eval=frame,crop={iw}:{ih}"
            fc.append(f"[{mi}:v]setpts=(PTS-STARTPTS)/{speed},fps={fps},scale={iw}:{ih}:force_original_aspect_ratio=increase,crop={iw}:{ih},{kb}"
                      + (f",{grade}" if grade else "") + "[med]")
            fc.append(f"[{fi}:v]format=rgba[frm]")
            fc.append(f"{last}[frm]overlay=0:{my - 18}:shortest=1[c1]")
            fc.append(f"[c1][med]overlay={ox}:{my}:shortest=1[c2]")
            last = "[c2]"
        fc.append(f"{last}null[base]")
        on = "dark" if dark else "paper"
        if seg.get("audio_src"):  # keep the speaker's voice running under a card (no silent gap)
            ai = len([x for x in inputs if x == "-i"])
            inputs += ["-ss", f"{float(seg.get('audio_in', 0)):.3f}", "-t", f"{dur:.3f}", "-i", seg["audio_src"]]
            fc.append(f"[{ai}:a]asetpts=PTS-STARTPTS,aresample=48000,"
                      f"afade=t=in:st=0:d=0.03,afade=t=out:st={max(dur-0.03,0):.3f}:d=0.03[aout]")
            audio_map = "[aout]"
    else:
        raise SystemExit(f"unknown segment type {kind}")

    # graphics: optional scrim, headline lines (staggered rise-in), label
    cur = "[base]"; idx = len([x for x in inputs if x == "-i"])
    if seg.get("headline"):
        if kind == "clip" and seg.get("scrim", float(seg.get("headline_y", 0.11)) < 0.3):
            inputs += ["-loop", "1", "-t", f"{dur:.3f}", "-i", scrim_png(W, H, os.path.join(tmp, f"scrim_{i}.png"))]
            fc.append(f"{cur}[{idx}:v]overlay=0:0:shortest=1[s{i}]"); cur = f"[s{i}]"; idx += 1
        if plan.get("look") == "luxe":
            parts, _ = luxe_headline_png(brand, seg["headline"], W, H, os.path.join(tmp, f"hl_{i}"), colors=seg.get("headline_colors"))
        else:
            parts, _ = headline_png(brand, seg["headline"], W, H, os.path.join(tmp, f"hl_{i}"),
                                    on=on, colors=seg.get("headline_colors"))
        y0 = int(H * float(seg.get("headline_y", 0.11)))
        delays = seg.get("headline_delays") or [0.0 + 0.35 * k for k in range(len(parts))]
        for k, (pth, yoff) in enumerate(parts):
            inputs += ["-loop", "1", "-t", f"{dur:.3f}", "-i", pth]
            d = float(delays[k]); rise = 0.22
            fc.append(f"[{idx}:v]format=rgba,fade=t=in:st={d:.2f}:d={rise}:alpha=1[h{i}_{k}]")
            fc.append(f"{cur}[h{i}_{k}]overlay=0:'{y0 + yoff}+28*max(0\\,1-(t-{d:.2f})/{rise})':shortest=1[o{i}_{k}]")
            cur = f"[o{i}_{k}]"; idx += 1
    if seg.get("label"):
        if seg.get("label_style") == "luxe":
            lp, (lw, lh) = luxe_label_png(brand, seg["label"], W, os.path.join(tmp, f"lb_{i}.png"))
        else:
            lp, (lw, lh) = label_png(brand, seg["label"], W, os.path.join(tmp, f"lb_{i}.png"), seg.get("label_style", "tape"))
        inputs += ["-loop", "1", "-t", f"{dur:.3f}", "-i", lp]
        d = float(seg.get("label_at", 0.6)); ly = int(H * float(seg.get("label_y", 0.74)))
        lx = int(seg.get("label_x", (W - lw) // 2)) if not isinstance(seg.get("label_x"), float) else int(W * seg["label_x"])
        fc.append(f"[{idx}:v]format=rgba,fade=t=in:st={d:.2f}:d=0.15:alpha=1[lb{i}]")
        fc.append(f"{cur}[lb{i}]overlay={lx}:{ly}:shortest=1[L{i}]"); cur = f"[L{i}]"; idx += 1
    fc.append(f"{cur}format=yuv420p[vout]")

    if audio_map is None:  # silent track so concat stays uniform
        inputs += ["-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
        audio_map = f"{idx}:a"
    else:
        fc.append(f"{audio_map}aformat=channel_layouts=stereo:sample_rates=48000[aout2]"); audio_map = "[aout2]"
    cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc),
           "-map", "[vout]", "-map", audio_map, "-t", f"{dur:.3f}", "-r", str(fps),
           "-c:v", "libx264", "-preset", "veryfast" if preview else "medium", "-crf", "26" if preview else "18",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", out]
    sh(cmd)
    return out, probe(out)["dur"]

# ---------------------------------------------------------------- captions (ASS, burned LAST)
def ass_time(t):
    t = max(t, 0); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def build_captions(plan, brand, seg_meta, W, H, path):
    cap = plan.get("captions", {"mode": "off"})
    mode = cap.get("mode", "off")
    if mode == "off": return None
    style = cap.get("style", "clean")
    fontname = {"clean": "Montserrat", "serif": "Instrument Serif", "bold": "Anton", "luxe": "Playfair Display SemiBold"}[style]
    size = int(cap.get("size", {"clean": 70, "serif": 80, "bold": 96, "luxe": 64}[style]))
    col = cap.get("color", brand["white"]); hi = cap.get("highlight", brand["accent"])
    def ass_col(h): h = h.lstrip("#"); return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}"
    def tag_col(h): h = h.lstrip("#"); return f"&H{h[4:6]}{h[2:4]}{h[0:2]}&"
    y_margin = int(H * (1 - float(cap.get("y", 0.70))))
    lines = []
    if cap.get("lines"):  # hand-written captions in OUTPUT time (use for Hinglish / corrected science terms)
        lines = [(float(l["start"]), float(l["end"]), l["text"]) for l in cap["lines"]]
    else:  # from word-level transcripts mapped onto the output timeline
        words = []
        for m in seg_meta:
            seg = m["seg"]
            if seg.get("type", "clip") != "clip" or not seg.get("words_json"): continue
            ws = json.load(open(seg["words_json"]));
            ws = ws.get("words", ws)
            sp = float(seg.get("speed", 1)); t_in = float(seg.get("in", 0)); t_out = float(seg.get("out", 1e9))
            for w in ws:
                if w["s"] >= t_in - 0.02 and w["e"] <= t_out + 0.05:
                    words.append(((w["s"] - t_in) / sp + m["start"], (w["e"] - t_in) / sp + m["start"], w["w"]))
        if plan.get("voiceover", {}).get("words_json"):
            off = float(plan["voiceover"].get("offset", 0))
            for w in json.load(open(plan["voiceover"]["words_json"])).get("words", []):
                words.append((w["s"] + off, w["e"] + off, w["w"]))
        words.sort(); n = int(cap.get("max_words", 4)); grp = []
        for w in words:
            if grp and (len(grp) >= n or w[0] - grp[-1][1] > 0.45 or re.search(r"[.?!,]$", grp[-1][2])):
                lines.append((grp[0][0], grp[-1][1], " ".join(x[2] for x in grp))); grp = []
            grp.append(w)
        if grp: lines.append((grp[0][0], grp[-1][1], " ".join(x[2] for x in grp)))
    keys = [k.lower() for k in cap.get("keywords", [])]
    def fmt(text):
        out = []
        if style == "bold": text = text.upper()
        for tok in text.split():
            bare = re.sub(r"[^\w]", "", tok.lower())
            if bare and bare in keys:
                out.append(f"{{\\fnPlayfair Display SemiBold Italic\\c{tag_col(hi)}}}{tok}{{\\fn{fontname}\\c{tag_col(col)}}}"
                           if style == "luxe" else f"{{\\c{tag_col(hi)}}}{tok}{{\\c{tag_col(col)}}}")
            else: out.append(tok)
        return " ".join(out)
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{fontname},{size},{ass_col(col)},{ass_col(col)},{ass_col(cap.get('outline_color','#101010'))},&H78000000,{0 if style == 'luxe' else 1},0,0,0,100,100,{1 if style == 'luxe' else 0},0,1,{2.2 if style == 'luxe' else (4 if style != 'serif' else 2)},{3 if style == 'luxe' else 2},2,90,90,{y_margin},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    # the headline IS the caption on cards (refs 7 & 9): drop caption lines that sit mostly on a card
    cards_all = [] if cap.get("on_cards", False) else \
        [(m["start"], m["start"] + m["dur"]) for m in seg_meta if m["seg"].get("type") == "card"]
    if not cap.get("on_cards", False):
        cards = [(m["start"], m["start"] + m["dur"]) for m in seg_meta if m["seg"].get("type") == "card"]
        lines = [l for l in lines if not any(a <= (l[0] + l[1]) / 2 < b for a, b in cards)]
        trimmed = []
        for s0, e0, tx in lines:  # a caption that runs into a card stops where the card starts
            for a, b in cards:
                if s0 < a < e0: e0 = a - 0.02
            trimmed.append((s0, e0, tx))
        lines = trimmed
    ev = []; lines.sort()
    for k, (s, e, t) in enumerate(lines):
        e = min(e + 0.05, lines[k + 1][0] - 0.01) if k + 1 < len(lines) else e + 0.3
        for a_, b_ in cards_all:
            if s < a_ < e: e = a_ - 0.02
        ev.append(f"Dialogue: 0,{ass_time(s)},{ass_time(e)},Cap,,0,0,0,,{{\\fad({120 if style == 'luxe' else 60},60)}}{fmt(t)}")
    open(path, "w").write(hdr + "\n".join(ev) + "\n")
    return path

# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("plan"); ap.add_argument("-o", "--out")
    ap.add_argument("--preview", action="store_true"); ap.add_argument("--keep", action="store_true")
    a = ap.parse_args()
    plan = json.load(open(a.plan)); base = os.path.dirname(os.path.abspath(a.plan))
    os.chdir(base)
    brand = dict(DEFAULT_BRAND); bpath = plan.get("brand") or os.path.join(ROOT, "templates", "brand.json")
    if os.path.exists(bpath): brand.update(json.load(open(bpath)))
    W, H = plan.get("size", [1080, 1920]); fps = int(plan.get("fps", 30))
    if a.preview: W, H = W * 2 // 3 // 2 * 2, H * 2 // 3 // 2 * 2
    out = a.out or plan.get("output", "edit/final.mp4"); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="aa_render_")
    try:
        files, meta, t = [], [], 0.0
        for i, seg in enumerate(plan["segments"]):
            f, d = render_segment(i, seg, plan, brand, tmp, W, H, fps, a.preview)
            files.append(f); meta.append(dict(seg=seg, start=t, dur=d)); t += d
            print(f"  seg {i:02d} {seg.get('type','clip'):4s} {d:5.2f}s  -> {t:6.2f}s", flush=True)
        lst = os.path.join(tmp, "list.txt"); open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
        joined = os.path.join(tmp, "joined.mp4")
        sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])
        total = probe(joined)["dur"]
        # ---- audio mix: segment audio (+ voiceover) + ducked music + sfx
        inputs = ["-i", joined]; fc = []; n = 1
        voice = "[0:a]"
        vo = plan.get("voiceover")
        if vo and vo.get("src"):
            inputs += ["-i", vo["src"]]; off = int(float(vo.get("offset", 0)) * 1000)
            fc.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={off}|{off},volume={vo.get('gain_db',0)}dB[vo]")
            fc.append(f"[0:a][vo]amix=inputs=2:duration=first:normalize=0[voice]"); voice = "[voice]"; n += 1
        # clean-up for phone audio: high-pass + gentle de-noise + light compression
        if plan.get("voice_cleanup", True):
            fc.append(f"{voice}highpass=f=80,afftdn=nf=-25,acompressor=threshold=-20dB:ratio=3:attack=5:release=120[vc]"); voice = "[vc]"
        mixes = []
        fc.append(f"{voice}asplit=2[vkey][vmix]"); mixes.append("[vmix]")
        mus = plan.get("music")
        if mus and mus.get("src"):
            src = mus["src"] if os.path.exists(mus["src"]) else os.path.join(SFX, mus["src"])
            inputs += ["-stream_loop", "-1", "-i", src]
            fade_out = max(total - 1.5, 0)
            fc.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total:.3f},volume={mus.get('gain_db', -20)}dB,"
                      f"afade=t=in:st=0:d=0.8,afade=t=out:st={fade_out:.3f}:d=1.5[mraw]")
            if mus.get("duck", True):
                fc.append(f"[mraw][vkey]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[mus]")
            else:
                fc.append("[vkey]anullsink"); fc.append("[mraw]anull[mus]")
            mixes.append("[mus]"); n += 1
        else:
            fc.append("[vkey]anullsink")
        sfx_list = list(plan.get("sfx", []))
        for m in meta:  # per-segment sound on its first frame (e.g. whoosh on a card, paper on a tape label)
            if m["seg"].get("sfx"): sfx_list.append(dict(src=m["seg"]["sfx"], at=m["start"] + float(m["seg"].get("sfx_at", 0)),
                                                        gain_db=m["seg"].get("sfx_gain_db", -14)))
        for k, s in enumerate(sfx_list):
            src = s["src"] if os.path.exists(s["src"]) else os.path.join(SFX, s["src"])
            inputs += ["-i", src]; ms = int(float(s["at"]) * 1000)
            fc.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={s.get('gain_db', -14)}dB,adelay={ms}|{ms}[x{k}]")
            mixes.append(f"[x{k}]"); n += 1
        fc.append(f"{''.join(mixes)}amix=inputs={len(mixes)}:duration=first:normalize=0,atrim=0:{total:.3f}[mix]")
        # ---- captions LAST
        vf = "[0:v]null[v]"
        ass = build_captions(plan, brand, meta, W, H, os.path.join(tmp, "captions.ass"))
        if ass: vf = f"[0:v]ass={ass}:fontsdir={FONTS}[v]"
        fc.insert(0, vf)
        premix = os.path.join(tmp, "premix.mp4")
        sh(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[mix]",
            "-c:v", "libx264", "-preset", "veryfast" if a.preview else "medium", "-crf", "26" if a.preview else "18",
            "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-t", f"{total:.3f}", premix.replace(".mp4", ".mov")])
        premix = premix.replace(".mp4", ".mov")
        # ---- two-pass loudness to -14 LUFS / -1 dBTP
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", premix, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                            "-f", "null", "-"], capture_output=True, text=True)
        js = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
        ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
              f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
        sh(["ffmpeg", "-v", "error", "-y", "-i", premix, "-c:v", "copy", "-af", ln + ",aresample=48000",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out])
        print(f"OK {out}  {probe(out)['dur']:.2f}s  ({len(files)} segments)")
    finally:
        if a.keep: print("kept temp:", tmp)
        else: shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    main()
