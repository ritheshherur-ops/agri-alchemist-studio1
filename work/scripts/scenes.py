"""All paper-cut scenes of the reel, timed to the speaker's words (source times mapped through timeline.o)."""
import math, functools
import numpy as np
from PIL import Image, ImageDraw
from papercut import *
from assets import *
from timeline import o, CUT_TOTAL, TOTAL

# ------------------------------------------------------------------ timing helpers
def pin(t, t0, d=0.34): return e_snap(prog(t, t0, d))
def pout(t, t0, d=0.30): return e_in(prog(t, t0, d))
def on(t, a, b): return a <= t < b

SFX = []          # (time, name, gain_db) collected by the scenes; audio mix reads them
def sfx(t, name, gain=-14): SFX.append((round(t, 3), name, gain))

def ca_text(size=40, suffix="", color=PAL["ink"], fname="mono"):
    """'Ca2+' with a real superscript, plus an optional suffix."""
    f1, f2 = font(fname, size), font(fname, int(size * 0.56))
    a = text_img("Ca", f1, color); b = text_img("2+", f2, color)
    c = text_img(suffix, f1, color) if suffix else None
    w = a.width + b.width - 4 + (c.width + 8 if c else 0); h = a.height
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); im.alpha_composite(a, (0, 0))
    im.alpha_composite(b, (a.width - 4, 0))
    if c: im.alpha_composite(c, (a.width + b.width + 4, 0))
    return im

def ca_tag(size=40, suffix=" SIGNALS", paper=PAL["mustard"], seed=0):
    t = ca_text(size, suffix)
    w, h = t.width + 44, t.height + 8
    img, (ox, oy) = piece([rect_poly(0, 0, w, h)], paper, seed, rough_amp=1.2)
    img.alpha_composite(t, (int(-ox + 22), int(-oy + 0)))
    return img

def hand(text, size=54, color=PAL["green_deep"], bold=False):
    return text_img(text, font("hand_b" if bold else "hand", size), color)

def reveal_wipe(img, p):
    if p >= 1: return img
    if p <= 0: return None
    return img.crop((0, 0, max(1, int(img.width * p)), img.height))

# ================================================================== STAGE (over the speaker)
T_HOOK_END = o(3.44)
T_P3_TERM = o(8.10)
T_F1_IN = o(9.28) - 0.02

def s_hook(cv, t, st):
    if t >= T_F1_IN + 0.5: return
    L1 = headline_strip("HOW DO CLIMBERS", 92, PAL["green_deep"], PAL["cream"], seed=11)
    L2 = headline_strip("KNOW WHERE TO GRAB?", 92, PAL["cream"], PAL["green_deep"], seed=12)
    x1 = lerp(-700, 540, pin(t, 0.0, 0.34)); x1 = lerp(x1, -800, pout(t, T_HOOK_END + 0.06, 0.32))
    x2 = lerp(1800, 540, pin(t, 0.20, 0.34)); x2 = lerp(x2, 1900, pout(t, T_HOOK_END + 0.12, 0.32))
    if x1 > -600: place(cv, L1, x1, 172, rot=-1.4, depth=1.3, jit=("L1", st))
    if x2 < 1700: place(cv, L2, x2, 326, rot=1.0, depth=1.5, jit=("L2", st))
    if 0.6 <= t < T_HOOK_END + 0.06:
        place(cv, tape_strip(110, 40, seed=3), x1 - L1.width / 2 - 6, 96, rot=-35, depth=0.3, shadow=0.5)
        place(cv, tape_strip(110, 40, seed=4), x2 + L2.width / 2 + 8, 244, rot=32, depth=0.3, shadow=0.5)
    # vine sliding in from the right edge, tendril unfurling and searching
    g = prog(t, 0.12, 0.45)
    if g > 0:
        path = catmull([(1150, 700), (1040, 640), (950, 600), (870, 572)], 10)
        stem(cv, path_cut(path, e_out(g)), 24, 15, seed=21, depth=1.2)
        lp = pin(t, 0.55, 0.3)
        if lp > 0: draw_leaf(cv, 1005, 625, 190, 170, rot=-28, seed=22, sy=lp, depth=1.3, jit=("lf", st))
        if t > 0.6:
            u = prog(t, 0.6, 0.9)
            curl = lerp(1.0, 0.42, e_out(u))
            head = 172
            if t > 1.5:
                head += 9 * math.sin((t - 1.5) * 4.2); curl += 0.07 * math.sin((t - 1.5) * 3.1)
            length = lerp(120, 330, e_out(u))
            tendril(cv, curl_path(872, 570, head, length, curl, turns=1.3), w=14, seed=23, depth=1.0, jit=("td", st), color=PAL["leaf"])
    # "?" tag drops in on its thread
    q = pin(t, 1.0, 0.36)
    if q > 0 and t < T_F1_IN + 0.5:
        qy = lerp(-120, 600, q); sw = 9 * math.exp(-2.6 * max(0, t - 1.36)) * math.sin(9 * max(0, t - 1.36))
        stroke(cv, [(300, 405), (300, qy - 60)], width=3, color=PAL["pencil"], seed=5, wobble=0.3)
        qt = tag("?", font("anton", 120), PAL["ink"], PAL["mustard"], seed=31, padx=30, pady=10)
        place(cv, qt, 300, qy - 70, anchor=(0.5, 0.0), rot=sw, depth=1.6, jit=("q", st, 0.6, 0.2))
    # P3: the term arrives, the tip starts to circle
    if t >= T_P3_TERM - 0.05:
        p = pin(t, T_P3_TERM - 0.05, 0.34)
        term = headline_strip("CIRCUMNUTATION", 100, PAL["green_deep"], PAL["cream"], seed=41)
        hl = prog(t, T_P3_TERM + 0.25, 0.3)
        x = lerp(-700, 540, p)
        if hl > 0:
            hlimg, _ = piece([rect_poly(0, 0, (term.width - 40) * hl, 26)], PAL["mustard"], 42, rough_amp=1.2, bevel=0)
            place(cv, hlimg, x - term.width / 2 + 20, 290, anchor=(0, 0.5), rot=-1.0, depth=0.5)
        place(cv, term, x, 220, rot=-1.0, depth=1.4, jit=("term", st))
        e = ellipse_poly(560, 515, 130, 42, 40, a0=math.pi * 0.6)
        stroke(cv, e + e[:6], width=4, color=PAL["pencil"], progress=prog(t, T_P3_TERM + 0.2, 0.75), seed=7,
               dash=(14, 9), arrow=True)

T_P5 = o(11.98)
def s_def_circ(cv, t, st):
    if not on(t, T_P5, o(14.68) + 0.3): return
    lay = _circ_card()
    p = pin(t, T_P5 + 0.03, 0.36); pexit = pout(t, o(14.68) - 0.05, 0.3)
    y = lerp(-420, 400, p); y = lerp(y, -460, pexit); rot = lerp(-7, -1.2, p)
    card = compose_card(lay, 1.0, prog(t, T_P5 + 0.45, 0.25), prog(t, T_P5 + 0.6, 1.0))
    place(cv, card, 540, y, rot=rot, depth=1.8, jit=("dc", st, 0.8, 0.2))
    if t > T_P5 + 0.42:
        place(cv, tape_strip(120, 40, seed=8), 290, y - 236, rot=-5, depth=0.3, shadow=0.5)
        place(cv, tape_strip(120, 40, seed=9), 790, y - 238, rot=4, depth=0.3, shadow=0.5)

@functools.lru_cache(maxsize=1)
def _circ_card():
    return def_card("Circumnutation", "CIRCUM = AROUND · NUTARE = TO NOD",
                    "The slow circling movement of a growing shoot or tendril tip.", w=940, h=470, seed=51,
                    fig="DEFINITION  ·  FIG. 1")

T_P6 = o(14.12); T_STAKE = o(16.52); T_TOUCH = o(18.88); T_F2_IN = o(19.72) - 0.05
def stage_panel(cv, t, t_in, t_out, st, key="vp", seed=401):
    """Vellum (tracing paper) panel in the sky zone: slides in, sits, lifts away upward."""
    if not on(t, t_in, t_out + 0.4): return 0.0
    p = pin(t, t_in, 0.34); pe = pout(t, t_out, 0.32)
    y = lerp(-500, 468, p) - pe * 1000
    place(cv, vellum(990, 690, seed), 540, y, rot=lerp(-4, -0.6, p), depth=1.0, shadow=0.55, jit=(key, st, 0.4, 0.1))
    return p * (1 - pe)

def s_contact(cv, t, st):
    if not on(t, T_P6 + 0.4, T_F2_IN + 0.5): return
    a0 = T_P6 + 0.5
    stage_panel(cv, t, T_P6 + 0.35, T_F2_IN + 0.6, st, "vp1", 401)
    pv = pin(t, a0, 0.4)
    place(cv, soil_mound(190, 44, 61), 230, 770, anchor=(0.5, 1), depth=0.8, sy=max(pv, 0.01))
    if pv > 0.05:
        stem(cv, [(230, 758), (212, 680), (240, 590), (300, 515)], 24, 14, seed=62, depth=1.1)
        draw_leaf(cv, 220, 672, 150, 136, rot=38, seed=63, depth=1.2, sy=pv)
        draw_leaf(cv, 250, 585, 130, 118, rot=-34, seed=64, depth=1.2, sy=pv, lobes=1.0)
    ps = pin(t, T_STAKE, 0.4)
    if ps > 0:
        place(cv, bamboo(480, 36, 2), 772, 765, anchor=(0.5, 1), sy=max(ps, 0.02), depth=1.4)
        place(cv, soil_mound(170, 40, 65), 772, 775, anchor=(0.5, 1), depth=0.8)
    if pv > 0.3:
        drift = e_io(prog(t, T_STAKE + 0.1, T_TOUCH - T_STAKE - 0.1))
        def tip_of(tt):
            dd = e_io(prog(tt, T_STAKE + 0.1, T_TOUCH - T_STAKE - 0.1)); th = math.pi + (tt - a0) * 2 * math.pi / 1.5
            return (lerp(470, 640, dd) + 118 * math.cos(th), 420 + 34 * math.sin(th))
        tip = tip_of(t) if t < T_TOUCH else (752, 422)
        if t < T_TOUCH + 0.1:
            trail = [tip_of(t - k * 0.04) for k in range(36) if t - k * 0.04 >= a0]
            if len(trail) > 3: stroke(cv, trail[::-1], width=4, color=PAL["pencil"], seed=67, dash=(10, 8), alpha=0.85)
        mid = ((300 + tip[0]) / 2, min(515, tip[1]) - 40)
        tendril(cv, [(300, 515), mid, tip], w=13, seed=66, depth=1.0, jit=("ct", st, 0.6, 0.15), color=PAL["leaf"])
        if t >= T_TOUCH:
            b = pin(t, T_TOUCH, 0.25); fade = 1 - prog(t, T_TOUCH + 0.4, 0.3)
            if fade > 0: place(cv, star_burst(50, 68), 754, 422, scale=max(b, 0.05), depth=0.6, alpha=fade)
            if t > T_TOUCH + 0.08:
                place(cv, hand("touch!", 70, PAL["terracotta"], True), 900, 300, rot=-6, depth=0, shadow=0, jit=("tch", st, 0.5, 0.2))

T_P8 = o(22.10); T_MECH = o(24.22); T_SENSE = o(27.18); T_F3_IN = o(27.94) - 0.04
def s_mechano(cv, t, st):
    if not on(t, T_P8 - 0.1, T_F3_IN + 0.5): return
    # "NEXT PHASE" tab
    if t < T_MECH:
        p = pin(t, T_P8 + 0.05, 0.3); pe = pout(t, T_MECH - 0.5, 0.25)
        nt = tag("NEXT PHASE  →", font("mono", 40), PAL["cream"], PAL["green_deep"], seed=71, padx=26, pady=14)
        place(cv, nt, lerp(-500, 540, p), lerp(300, -200, pe), rot=-2, depth=1.3, jit=("np", st))
    lay = _mech_card()
    a = T_MECH - 0.42
    if t >= a:
        pd = pin(t, a, 0.3)                       # folded card drops in
        un = e_out(prog(t, a + 0.3, 0.4))         # bottom half unfolds
        card = compose_card(lay, prog(t, T_MECH, 0.35), prog(t, T_MECH + 0.4, 0.25), prog(t, T_MECH + 0.55, 0.9))
        # mini vignette on the right: tendril touching a stake, sense ripples
        vig = card.copy(); ox, oy = lay["origin"]; vx, vy = -ox + lay["w"] - 150, -oy + lay["h"] - 90
        place(vig, bamboo(230, 22, 7), vx + 40, vy, anchor=(0.5, 1), depth=0.6)
        tendril(vig, [(vx - 120, vy - 60), (vx - 50, vy - 120), (vx + 28, vy - 140)], w=8, seed=72, depth=0.4)
        if t >= T_SENSE:
            for k in range(3):
                r = 22 + k * 22 + 30 * prog(t, T_SENSE + k * 0.12, 0.5)
                al = 1 - prog(t, T_SENSE + 0.6 + k * 0.1, 0.4)
                if al > 0 and t >= T_SENSE + k * 0.12:
                    arc = [(vx + 28 + r * math.cos(math.radians(a2)), vy - 140 + r * math.sin(math.radians(a2))) for a2 in range(140, 230, 6)]
                    stroke(vig, arc, width=3, color=PAL["terracotta"], seed=73 + k, alpha=al, wobble=0.3)
        card = vig
        top_h = int(card.height * 0.46)
        top = card.crop((0, 0, card.width, top_h)); bot = card.crop((0, top_h, card.width, card.height))
        y0 = lerp(-300, 180, pd) + 0                   # top edge of the card on screen
        cw = card.width
        place(cv, top, 540, y0, anchor=(0.5, 0), depth=1.6, rot=0, jit=("mc", st, 0.5, 0.0))
        if un > 0:
            fb, off = fold_panel(bot, un, "y")
            if off >= 0: place(cv, fb, 540, y0 + top_h, anchor=(0.5, 0), depth=1.6 * un + 0.2)
            else: place(cv, fb, 540, y0 + top_h + off, anchor=(0.5, 0), depth=0.4, shadow=0.5)
        else:
            fb, off = fold_panel(bot, 0.0, "y"); place(cv, fb, 540, y0 + top_h + off, anchor=(0.5, 0), depth=0.4, shadow=0.5)

@functools.lru_cache(maxsize=1)
def _mech_card():
    return def_card("Mechanosensing", "TOUCH · PRESSURE · STRETCH",
                    "Sensing a mechanical force, such as touch or pressure.", w=940, h=470, seed=75,
                    fig="DEFINITION  ·  FIG. 2", illus_w=230)

T_P11 = o(30.98); T_TENDRIL = o(32.16); T_TURN = o(34.20); T_P12 = o(35.18); T_TOUCH2 = o(36.40)
T_SPIRAL = o(38.62); T_P13 = o(39.82); T_DIFF = o(40.82); T_F4_IN = o(41.80) - 0.05
T_P17 = o(51.16); T_CLING = o(53.08); T_P18 = o(54.20)
STK_X, STK_TOP, STK_BOT = 790, 250, 780
def tendril_tip(t):
    """Tip target over P11-P12: reach up, turn toward the stake, touch it."""
    a = prog(t, T_P11 + 0.3, T_TENDRIL - T_P11)
    b = e_io(prog(t, T_TENDRIL + 0.6, T_TURN - T_TENDRIL))
    c = e_io(prog(t, T_P12 + 0.2, T_TOUCH2 - T_P12 - 0.2))
    p0 = (lerp(360, 520, e_out(a)), lerp(450, 250, e_out(a)))
    p1 = (lerp(p0[0], 690, b), lerp(p0[1], 340, b))
    p2 = (lerp(p1[0], STK_X - 18, c), lerp(p1[1], 430, c))
    return p2

def s_climb(cv, t, st):
    T_EXIT = T_REVEAL_PRE - 0.7
    if not on(t, T_P11 - 0.1, T_EXIT + 0.6): return
    if on(t, T_F4_IN + 0.5, T_P17 - 0.05): return          # hidden under the differential growth sheet
    stage_panel(cv, t, T_P11 - 0.05, T_EXIT, st, "vp2", 402)
    pv = pin(t, T_P11 + 0.02, 0.38); ex = pout(t, T_EXIT, 0.32)
    dy = -ex * 1000
    if pv <= 0: return
    back = Image.new("RGBA", (W, H), (0, 0, 0, 0)); front = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ps = pin(t, T_P11 + 0.15, 0.4)
    if ps > 0: place(cv, soil_mound(180, 42, 81), STK_X, STK_BOT + 10 + dy, anchor=(0.5, 1), depth=0.8)
    place(cv, soil_mound(200, 46, 82), 190, 792 + dy, anchor=(0.5, 1), depth=0.8, sy=max(pv, 0.02))
    stem(cv, [(190, 780 + dy), (175, 690 + dy), (215, 580 + dy), (330, 470 + dy)], 24, 14, seed=83, depth=1.1)
    draw_leaf(cv, 180, 680 + dy, 170, 150, rot=40, seed=84, depth=1.2, sy=pv)
    draw_leaf(cv, 230, 570 + dy, 150, 135, rot=-30, seed=85, depth=1.2, sy=pv, lobes=1.0)
    draw_leaf(cv, 330, 470 + dy, 110, 100, rot=-10, seed=86, depth=1.2, sy=pv)
    tip = tendril_tip(t); tip = (tip[0], tip[1] + dy)
    TC = PAL["leaf"]
    mid = ((330 + tip[0]) / 2 - 10, min(470 + dy, tip[1]) - 50)
    if t < T_TOUCH2:
        curlpts = curl_path(tip[0], tip[1], math.degrees(math.atan2(-(tip[1] - mid[1]), tip[0] - mid[0])), 60,
                            lerp(0.9, 0.2, prog(t, T_TENDRIL, 2.0)), turns=1.0, n=14)
        tendril(cv, [(330, 470 + dy), mid, tip] + curlpts[1:], w=13, seed=87, depth=1.0, jit=("tc", st, 0.5, 0.1), color=TC)
    else:
        sp = prog(t, T_CLING - 0.3, 0.8) if t > T_P17 else 0
        free = catmull([(330, 470 + dy), mid, tip], 14)
        if sp > 0:
            pts = resample(free, 6); out = []
            for i, (x, y) in enumerate(pts):
                u = i / (len(pts) - 1); env = math.sin(math.pi * u)
                out.append((x, y + math.sin(u * 2 * math.pi * 4) * 14 * env * sp))
            free = out
        tendril(cv, free, w=13, seed=88, depth=1.0, smooth=False, color=TC)
        turns = 2.2 * e_out(prog(t, T_TOUCH2 + 0.6, T_SPIRAL - T_TOUCH2 + 0.4)) + 0.8 * prog(t, T_CLING - 0.2, 0.6)
        if turns > 0.05:
            coil(back, front, STK_X, 430 + dy, 430 + dy + 60 * max(turns, 0.3), 32, max(turns, 0.05), 1.0, w=13,
                 seed=89, phase=math.pi, color=TC)
    cv.alpha_composite(back)
    if ps > 0: place(cv, bamboo(STK_BOT - STK_TOP, 36, 3), STK_X, STK_BOT + dy, anchor=(0.5, 1), sy=max(ps, 0.02), depth=1.4)
    cv.alpha_composite(front)
    if on(t, T_TOUCH2, T_TOUCH2 + 0.6):
        b = pin(t, T_TOUCH2, 0.22); fade = 1 - prog(t, T_TOUCH2 + 0.35, 0.25)
        place(cv, star_burst(48, 90), STK_X - 16, 432 + dy, scale=max(b, .05), depth=0.6, alpha=fade)
    if on(t, T_TENDRIL, T_P12 + 0.3):
        p = pin(t, T_TENDRIL, 0.3); pe = pout(t, T_P12, 0.25)
        lab = tag("TENDRIL", font("mono", 44), PAL["ink"], PAL["cream"], seed=91, padx=20, pady=10)
        place(cv, lab, lerp(-300, 330, p), lerp(215, -150, pe), rot=-3, depth=1.2, jit=("tl", st))
        if pe == 0: stroke(cv, [(420, 248), (470, 290), (500, 330)], width=5, progress=prog(t, T_TENDRIL + 0.25, 0.35), seed=92, arrow=True)
    if on(t, T_TURN - 0.7, T_TURN + 0.9):
        arc = [(520 + 150 * math.cos(math.radians(a2)), 330 + 120 * math.sin(math.radians(a2))) for a2 in range(-140, -30, 5)]
        al = 1 - prog(t, T_TURN + 0.5, 0.35)
        stroke(cv, arc, width=5, progress=prog(t, T_TURN - 0.7, 0.6), seed=93, arrow=True, dash=(12, 8), alpha=al)
    if on(t, T_CLING, T_EXIT + 0.3):
        place(cv, hand("clings!", 68, PAL["terracotta"], True), 590, 650 + dy, rot=-6, depth=0, shadow=0, jit=("cl", st, 0.5, 0.2))
        stroke(cv, [(680, 625), (725, 600), (752, 565)], width=4, progress=prog(t, T_CLING + 0.1, 0.25), seed=97, arrow=True,
               alpha=1 - ex)
    # P13 term: two strips, the second unfolds down from the first; a note tag below
    if on(t, T_DIFF - 0.35, T_F4_IN + 0.5):
        pd = pin(t, T_DIFF - 0.35, 0.3); un = e_out(prog(t, T_DIFF - 0.05, 0.35))
        top = headline_strip("DIFFERENTIAL", 104, PAL["cream"], PAL["green_deep"], seed=94)
        bot = headline_strip("GROWTH", 104, PAL["ink"], PAL["mustard"], seed=95)
        yt = lerp(-200, 182, pd)
        if un > 0:
            fb, off = fold_panel(bot, un, "y")
            yb = yt + top.height / 2 - 10
            place(cv, fb, 540, yb + (off if off < 0 else 0), anchor=(0.5, 0), depth=1.4 * un + 0.2)
        place(cv, top, 540, yt, rot=-1.2, depth=1.6, jit=("dg1", st))
        if t > T_DIFF + 0.35:
            nt = tag("= unequal growth on two sides", font("hand_b", 46), PAL["green_deep"], PAL["cream"], seed=96, padx=20, pady=6)
            place(cv, nt, 540, 520, rot=-1.5, depth=1.0, alpha=prog(t, T_DIFF + 0.35, 0.15))

T_REVEAL_PRE = o(56.08); T_THIG = o(57.20); T_P19 = o(58.18); T_DIR = o(59.76); T_TOUCH3 = o(62.18)
T_F5_IN = o(63.52) - 0.05
LETTERS_Y = 220
def s_reveal(cv, t, st):
    if not on(t, T_REVEAL_PRE - 0.1, T_F5_IN + 0.5): return
    tiles = _thig_tiles()
    total_w = sum(a for _, a in tiles); x0 = 540 - total_w / 2
    # anticipation: a dashed slot is pencilled in, the magnifier glides in during the pause
    if t < T_THIG + 0.4:
        sl = rect_poly(x0 - 20, LETTERS_Y - 78, x0 + total_w + 20, LETTERS_Y + 78)
        stroke(cv, sl + sl[:1], width=4, progress=prog(t, T_REVEAL_PRE, 0.55), seed=101, dash=(16, 10),
               alpha=1 - prog(t, T_THIG + 0.1, 0.3))
    n = len(tiles)
    shown = 0
    if t >= T_THIG:
        k_now = (t - T_THIG) * SM_FPS * 1.0 + 1
        x = x0
        for i, (img, adv) in enumerate(tiles):
            if img is not None and i < k_now:
                d = clamp((k_now - i) / 2.0); yy = lerp(LETTERS_Y - 90, LETTERS_Y, e_snap(d))
                rot = (hashrand("tl", i) - .5) * 9
                place(cv, img, x + adv / 2, yy, rot=rot, depth=lerp(2.4, 1.0, d), jit=(f"lt{i}", st % 3, 0.7, 0.25))
                shown += 1
            x += adv
        ul = prog(t, T_THIG + 1.0, 0.35)
        if ul > 0: stroke(cv, [(x0, LETTERS_Y + 78), (x0 + total_w, LETTERS_Y + 74)], width=6, progress=ul,
                          color=PAL["terracotta"], seed=102, kind="ink", wobble=1.5)
    # magnifier: glides in during the pause, sweeps across after the reveal
    mg, off = magnifier(110)
    if on(t, T_THIG - 0.42, T_THIG + 1.9):
        if t < T_THIG + 1.0: mx, my = lerp(1300, 960, e_out(prog(t, T_THIG - 0.42, 0.4))), 330
        else: mx, my = lerp(960, -300, e_io(prog(t, T_THIG + 1.0, 0.9))), 330
        place(cv, mg, mx, my, anchor=(off[0] / mg.width, off[1] / mg.height), depth=2.2, rot=0, jit=("mg", st))
        lens_glass(cv, mx, my, 110)
    # definition card unfolds below the word
    if t >= T_P19 - 0.05:
        lay = _thig_card()
        un = e_out(prog(t, T_P19, 0.42))
        hl = [_span("direction") + (prog(t, T_DIR, 0.35),), _span("touch") + (prog(t, T_TOUCH3, 0.35),)]
        card = compose_card(lay, 1.0, prog(t, T_P19 + 0.4, 0.3), prog(t, T_P19 + 0.6, 1.5), highlight=hl)
        if t > T_TOUCH3 + 0.1:
            ox, oy = lay["origin"]; e = lay["etym"]; ex_, ey_ = lay["etym_pos"]
            circ = ellipse_poly(ex_ - ox + e.width * 0.25, ey_ - oy + e.height * 0.5, e.width * 0.30, e.height * 0.75, 40, a0=-2.4)
            card = card.copy(); stroke(card, circ + circ[:5], width=4, color=PAL["terracotta"], progress=prog(t, T_TOUCH3 + 0.1, 0.5), seed=103)
        fb, offy = fold_panel(card, un, "y")
        if offy >= 0: place(cv, fb, 540, LETTERS_Y + 100, anchor=(0.5, 0), depth=1.5 * un + 0.2, jit=("tc2", st, 0.4, 0.0))

@functools.lru_cache(maxsize=1)
def _thig_tiles(): return cutout_letters("THIGMOTROPISM", 98, seed=3)

@functools.lru_cache(maxsize=1)
def _thig_card():
    return def_card("", "THIGMA = TOUCH  ·  TROPOS = TURNING",
                    "Growth or turning of a plant in a direction set by touch.", w=940, h=330, seed=111,
                    fig="DEFINITION  ·  GREEK ROOTS", term_size=10, def_size=38)

THIG_DEF = "Growth or turning of a plant in a direction set by touch."
@functools.lru_cache(maxsize=4)
def _span(word): return word_span(THIG_DEF, word, font("book", 38, 400), 940 - 72)

T_P24 = o(70.14); T_CLIMB = o(70.56); T_P25 = o(73.56); T_COMMENT = o(74.38); T_END = o(75.32)
def s_climbers(cv, t, st):
    if not on(t, T_P24 - 0.1, T_P25 + 0.5): return
    stage_panel(cv, t, T_P24 + 0.2, T_P25 - 0.1, st, "vp3", 403)
    pe = pout(t, T_P25 - 0.1, 0.32); dy = -pe * 1000
    L1 = headline_strip("MOST CLIMBERS", 92, PAL["green_deep"], PAL["cream"], seed=121)
    L2 = headline_strip("USE THIGMOTROPISM", 84, PAL["cream"], PAL["green_deep"], seed=122)
    place(cv, L1, lerp(-700, 540, pin(t, T_P24 + 0.05)), 150 + dy, rot=-1.3, depth=1.3, jit=("mc1", st))
    place(cv, L2, lerp(1800, 540, pin(t, T_P24 + 0.30)), 292 + dy, rot=0.9, depth=1.5, jit=("mc2", st))
    for k, (x, name, kind) in enumerate(((205, "PEA", "pea"), (540, "CUCUMBER", "cucumber"), (875, "BITTER GOURD", "gourd"))):
        p = pin(t, T_CLIMB + k * 0.32, 0.42)
        if p <= 0: continue
        mini_climber(cv, x, 800 + dy, kind, p, st, seed=130 + k * 10, h=330)
        nt = tag(name, font("mono", 30), PAL["ink"], PAL["cream"], seed=131 + k, padx=14, pady=8)
        place(cv, nt, x, 418 + dy, rot=(k - 1) * 3, depth=1.0, alpha=clamp(p * 2))

def mini_climber(cv, x, base_y, kind, p, st, seed=0, h=270):
    """Small pop-up tendril climber on a bamboo stake (pea, cucumber or bitter gourd)."""
    k = h / 270
    place(cv, soil_mound(int(150 * k), int(36 * k), seed), x, base_y + 8, anchor=(0.5, 1), depth=0.7)
    s = clamp((p - 0.25) / 0.75)
    top = base_y - h * 0.92 * s
    back = Image.new("RGBA", (W, H), (0, 0, 0, 0)); front = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if s > 0:
        coil(back, front, x + 30, top + 30, top + 30 + 50 * k, 16 * k, 2.0, s, w=8, seed=seed + 2, color=PAL["leaf"])
        cv.alpha_composite(back)
    place(cv, bamboo(h, int(20 * k), seed % 7), x + 30, base_y, anchor=(0.5, 1), sy=max(p, 0.02), depth=1.1)
    if p < 0.25: return
    stem(cv, [(x - 4, base_y), (x - 16, base_y - h * 0.35 * s), (x + 8, base_y - h * 0.65 * s), (x + 22, top)], int(12 * k), int(7 * k), seed=seed + 1, depth=0.8)
    cv.alpha_composite(front)
    if kind == "pea":
        for j, (yy, side) in enumerate(((0.30, -1), (0.48, 1), (0.66, -1))):
            for q in (0, 1):
                draw_leaf(cv, x - 8, base_y - h * yy * s, 46, 34, rot=side * (55 + q * 25), seed=seed + 10 + j * 2 + q, depth=0.7, scale=s * k, tone="leaf")
        fl, _ = piece([ellipse_poly(0, 0, 16, 12, 18), ellipse_poly(-10, 6, 9, 9, 14), ellipse_poly(10, 6, 9, 9, 14)], PAL["white"], seed + 20)
        place(cv, fl, x - 4, base_y - h * 0.86 * s, scale=s * k, depth=0.6)
    elif kind == "cucumber":
        for j, (yy, side) in enumerate(((0.28, -1), (0.55, 1))):
            draw_leaf(cv, x - 6, base_y - h * yy * s, 92, 86, rot=side * 50, seed=seed + 10 + j, depth=0.8, scale=s * k, lobes=1.0)
        fr, _ = piece([band([(0, 0), (6, 40), (4, 80)], 26, 22, taper_end=False)], (70, 120, 52), seed + 21)
        fr = paint(fr, lambda d, ss: [d.ellipse([(6 + (k % 2) * 8) * ss, (8 + k * 14) * ss, (9 + (k % 2) * 8) * ss, (11 + k * 14) * ss], fill=(200, 220, 150, 200)) for k in range(5)])
        place(cv, fr, x - 40, base_y - h * 0.45 * s, rot=12, scale=s * k, depth=0.7)
        place(cv, star_burst(16, seed + 22, PAL["mustard"]), x + 46, base_y - h * 0.72 * s, scale=s * k, depth=0.5)
    else:
        for j, (yy, side) in enumerate(((0.30, -1), (0.58, 1))):
            img, anc = bitter_leaf(62, seed + 10 + j)
            place(cv, img, x - 6, base_y - h * yy * s, anchor=anc, rot=side * 45, scale=s * k, depth=0.8)
        fr, _ = piece([band([(0, 0), (4, 45), (0, 90)], 30, 8, taper_end=False)], (86, 140, 58), seed + 21)
        fr = paint(fr, lambda d, ss: [d.ellipse([(8 + (k % 3) * 6) * ss, (8 + k * 9) * ss, (12 + (k % 3) * 6) * ss, (12 + k * 9) * ss], fill=(150, 190, 100, 230)) for k in range(8)])
        place(cv, fr, x + 50, base_y - h * 0.42 * s, rot=-10, scale=s * k, depth=0.7)
        place(cv, star_burst(14, seed + 22, PAL["mustard"]), x - 44, base_y - h * 0.76 * s, scale=s * k, depth=0.5)

def s_cta(cv, t, st):
    if not on(t, T_P25 - 0.05, TOTAL): return
    pe = pout(t, T_END - 0.08, 0.2)          # pop away (shrink) before the brand card lands
    b, ax, ay = _bubble()
    p = pin(t, T_P25, 0.36)
    if p > 0 and pe < 1:
        place(cv, b, 540, 560, anchor=(ax, ay), scale=max(p * (1 - pe), 0.02), depth=1.5 * (1 - pe), jit=("bb", st))
    if t >= T_COMMENT - 0.1 and pe < 1:
        q = pin(t, T_COMMENT - 0.1, 0.3)
        ct = tag("TELL ME IN THE COMMENTS", font("anton", 60), PAL["cream"], PAL["terracotta"], seed=141, padx=26, pady=12)
        place(cv, ct, lerp(1700, 560, q) + pe * 1200, 690, rot=-2.5, depth=1.4, jit=("ct", st))
        stroke(cv, catmull([(860, 760), (960, 880), (990, 1040)]), width=6, color=PAL["cream"], progress=prog(t, T_COMMENT + 0.25, 0.4),
               seed=142, arrow=True, kind="ink", shadow=True, alpha=1 - prog(t, T_END - 0.08, 0.1))
    # brand signature over the final frame
    if t >= T_END + 0.15:
        signature(cv, t - (T_END + 0.15), st)

@functools.lru_cache(maxsize=1)
def _bubble(): return bubble("GOT IT?", 104, seed=143)

def _fit_letters(text, max_w, size=64):
    while size > 30:
        tiles = cutout_letters(text, size, seed=5)
        if sum(a for _, a in tiles) <= max_w: return tiles
        size -= 2
    return tiles

@functools.lru_cache(maxsize=1)
def _sig_parts():
    card, m = torn_sheet(820, 420, PAL["kraft"], edges="tlbr", seed=151, amp=7)
    letters = _fit_letters("AGRI ALCHEMIST", 560)
    name = hand("Rithesh Herur", 74, PAL["green_deep"], True)
    handle = text_img("@agri_alchemist", font("mono", 28), PAL["ink"])
    return card, letters, name, handle, sprout_emblem(0.95, 152)

def signature(cv, lt, st):
    card, letters, name, handle, em = _sig_parts()
    p = pin(lt, 0.0, 0.36)
    cy = lerp(-400, 440, p)
    place(cv, card, 540, cy, rot=-1.5, depth=2.0, jit=("sig", st, 0.5, 0.15))
    if lt > 0.3:
        place(cv, tape_strip(140, 44, seed=153), 540, cy - 215, rot=-3, depth=0.3, shadow=0.5)
    ep = pin(lt, 0.35, 0.3)
    if ep > 0: place(cv, em, 245, cy - 10, scale=max(ep, 0.05), depth=0.8)
    k_now = (lt - 0.45) * SM_FPS + 1; x = 362
    for i, (img, adv) in enumerate(letters):
        if img is not None and i < k_now:
            d = clamp((k_now - i) / 2.0)
            place(cv, img, x + adv / 2, lerp(cy - 120, cy - 62, e_snap(d)), rot=(hashrand("sg", i) - .5) * 7, depth=lerp(2, 0.8, d))
        x += adv
    w = prog(lt, 1.2, 0.5)
    nm = reveal_wipe(name, w)
    if nm is not None: place(cv, nm, 372, cy + 40, anchor=(0, 0.5), depth=0, shadow=0)
    if lt > 1.55: place(cv, handle, 376, cy + 128, anchor=(0, 0.5), depth=0, shadow=0, alpha=prog(lt, 1.55, 0.2))

STAGE = [s_hook, s_def_circ, s_contact, s_mechano, s_climb, s_reveal, s_climbers, s_cta]

# ================================================================== FULL-SCREEN PAPER SHEETS
@functools.lru_cache(maxsize=8)
def _sheet(fig, seed): return sheet_bg(fig, seed)

def f_circ(t, st):
    """FIG 1: the growing tip sweeps in circles (circumnutation)."""
    cv = _sheet("FIG. 1 · CIRCUMNUTATION", 201).copy(); lt = t - T_F1_IN
    cam = math.sin(lt * 0.9) * 8
    soil, m = _soil_band(); place(cv, soil, 540 + cam * 0.4, 1440 - m, anchor=(0.5, 0), depth=1.0, shadow=0.8)
    pv = pin(lt, 0.25, 0.4)
    nx, ny = 540 + cam, 1010
    stem(cv, [(540 + cam * .6, 1450), (528 + cam * .7, 1280), (552 + cam * .8, 1130), (nx, ny)], 30, 22, seed=211, depth=1.2)
    draw_leaf(cv, 532 + cam * .7, 1290, 240, 220, rot=48, seed=212, depth=1.3, sy=max(pv, 0.02))
    draw_leaf(cv, 550 + cam * .8, 1140, 210, 190, rot=-44, seed=213, depth=1.3, sy=max(pv, 0.02), lobes=1.0)
    # the tip moving on a rising ellipse (time-lapse)
    def tip_at(tt):
        th = math.pi * 0.5 + (tt - T_F1_IN - 0.4) * 2 * math.pi / 1.8
        cyy = 640 - 26 * max(0, tt - T_F1_IN)
        return (540 + cam + 225 * math.cos(th), cyy + 62 * math.sin(th)), math.sin(th)
    if lt > 0.35:
        trail = [tip_at(T_F1_IN + 0.4 + k * 0.03)[0] for k in range(int((lt - 0.4) / 0.03) + 1)]
        if len(trail) > 2: stroke(cv, trail, width=4, color=PAL["pencil"], seed=214, dash=(13, 9), arrow=True)
    (tx, ty), z = tip_at(t) if lt > 0.4 else ((540 + cam, 640), 1.0)
    mid = (lerp(nx, tx, 0.35), (ny + ty) / 2 + 40)
    stem(cv, [(nx, ny), mid, (tx, ty)], 22, 12, seed=215, depth=1.0 + 0.4 * z, jit=("ft", st, 0.6, 0.1))
    draw_leaf(cv, tx, ty, 70, 44, rot=math.degrees(math.atan2(-(ty - mid[1]), tx - mid[0])) - 90, seed=216, depth=1.0, scale=0.9 + 0.1 * z)
    place(cv, tag("TIME-LAPSE", font("mono", 30), PAL["cream"], PAL["terracotta"], seed=217, padx=16, pady=8), 860, 232, rot=3, depth=1.0)
    nt = pin(lt, 0.55, 0.3)
    if nt > 0:
        place(cv, hand("the growing tip sweeps in circles", 56, PAL["green_deep"], True), 540, 330, rot=-1.5, depth=0, shadow=0, alpha=clamp(nt * 1.5))
        stroke(cv, [(170, 372), (910, 366)], width=4, color=PAL["mustard"], progress=prog(lt, 0.75, 0.35), seed=218, kind="ink")
    return cv

@functools.lru_cache(maxsize=1)
def _soil_band():
    img, m = torn_sheet(1200, 560, PAL["soil"], edges="t", seed=231, amp=14, rim_color=(150, 112, 80))
    def specks(d, ss):
        for k in range(160):
            x = hashrand(232, k, 'x') * img.width * ss; y = (m + 30 + hashrand(232, k, 'y') * 500) * ss
            r = (2 + 4 * hashrand(232, k, 'r')) * ss
            d.ellipse([x - r, y - r, x + r, y + r], fill=(130, 96, 70, 190) if k % 3 else (58, 38, 26, 200))
    return paint(img, specks), m

CPX, CPY = 776, 520            # FIG 2 contact point (tendril on stake)
LX, LY, LR = 540, 1100, 280     # FIG 2 magnified callout circle

@functools.lru_cache(maxsize=2)
def _ring(R, seed=246):
    ring, _ = piece([ellipse_poly(0, 0, R + 20, R + 20, 72)], PAL["kraft_dark"], seed, pad=8,
                    holes=[ellipse_poly(0, 0, R, R, 72)], rough_amp=0.7)
    return ring

@functools.lru_cache(maxsize=1)
def _lens_base():
    R = LR; S = 2 * R + 20; c = R + 10
    lens = Image.new("RGBA", (S, S), (204, 224, 160, 255))
    xc = c + int(0.56 * R)
    stake, (ox, oy) = piece([rect_poly(xc, -30, S + 30, S + 30)], PAL["bamboo"], 247, pad=4, rough_amp=1.2)
    safe_paste(lens, stake, ox, oy)
    d = ImageDraw.Draw(lens)
    for k in range(7):
        x = xc + 20 + k * 22; d.line([(x, 0), (x + 4, S)], fill=PAL["kraft_dark"] + (80,), width=3)
    lab = text_img("STAKE", font("mono", 26), PAL["ink"]).rotate(90, expand=True, resample=Image.BICUBIC)
    safe_paste(lens, lab, xc + 52, c + 60)
    return lens, xc

@functools.lru_cache(maxsize=512)
def _lcell(cx, cy, colr, seed):
    return cell_piece(round_rect_poly(cx - 33, cy - 21, cx + 33, cy + 21, 12), colr, seed=seed, nuc_r=8)

def f_calcium(t, st):
    """FIG 2: textbook callout. The tendril touches the stake; the magnified contact point shows a calcium
    (Ca2+) wave spreading from the contact surface into the tendril cells."""
    cv = _sheet("FIG. 2 · CALCIUM SIGNAL", 241).copy(); lt = t - T_F2_IN
    T_CA = o(21.04)
    # small scene: plant, tendril touching a stake
    place(cv, soil_mound(190, 44, 249), 190, 792, anchor=(0.5, 1), depth=0.8)
    stem(cv, [(190, 780), (172, 702), (205, 624), (290, 566)], 22, 13, seed=250, depth=1.1)
    draw_leaf(cv, 182, 692, 140, 126, rot=38, seed=251, depth=1.2)
    draw_leaf(cv, 215, 614, 120, 108, rot=-32, seed=252, depth=1.2, lobes=1.0)
    place(cv, bamboo(440, 46, 12), 800, 780, anchor=(0.5, 1), depth=1.3)
    place(cv, soil_mound(170, 40, 248), 800, 792, anchor=(0.5, 1), depth=0.8)
    tendril(cv, [(290, 566), (520, 468), (CPX - 4, CPY)], w=12, seed=253, depth=1.0, color=PAL["leaf"])
    if t >= T_CA:                                   # ripples at the real contact point
        for j in range(2):
            rr = 26 + ((t - T_CA) * 80 + j * 40) % 80
            ring = ellipse_poly(CPX, CPY, rr, rr, 36)
            stroke(cv, ring + ring[:1], width=4, color=PAL["mustard"], seed=258 + j, kind="ink", alpha=1 - (rr - 26) / 80)
    pc = prog(lt, 0.28, 0.3)
    if pc > 0:
        circ = ellipse_poly(CPX, CPY, 54, 54, 40, a0=-2.0)
        stroke(cv, circ + circ[:4], width=4, progress=pc, seed=254)
    # callout lines from the small circle to the big one
    pl = prog(lt, 0.5, 0.3)
    if pl > 0:
        for sgn in (-1, 1):
            stroke(cv, [(CPX + sgn * 54, CPY + 8), (LX + sgn * (LR + 10), LY - 40)], width=3, progress=pl, seed=255 + sgn, dash=(12, 8))
    # magnified view
    pm = pin(lt, 0.62, 0.38)
    if pm > 0:
        base, xc = _lens_base(); lens = base.copy(); R = LR; c = R + 10
        wave = (t - T_CA) * 620 if t >= T_CA else -1
        for row in range(-6, 7):
            for col in range(-7, 5):
                cx = c + col * 76 + (row % 2) * 38; cy = c + row * 50
                if cx + 34 > xc - 6 or math.hypot(cx - c, cy - c) > R + 40: continue
                dist = math.hypot(cx - xc, cy - c)
                colr = (176, 204, 120)
                if 0 <= dist <= wave: colr = (240, 200, 90) if dist > wave - 110 else PAL["mustard"]
                img, (ox, oy) = _lcell(cx, cy, colr, 300 + row * 20 + col)
                safe_paste(lens, img, ox, oy)
        if t < T_CA + 0.2:
            place(lens, text_img("TENDRIL CELLS", font("mono", 24), PAL["ink"]), c - R * 0.36, c - R * 0.70, depth=0, shadow=0)
        if wave > 0:
            for j in range(3):
                rr = wave - j * 120
                if 20 < rr < 2 * R:
                    arc = [(xc + rr * math.cos(math.radians(a2)), c + rr * math.sin(math.radians(a2))) for a2 in range(95, 266, 5)]
                    stroke(lens, arc, width=4, color=PAL["terracotta"], seed=259 + j, kind="ink", alpha=0.75 - j * 0.2, wobble=0.6)
            for k in range(11):
                ix = xc - 44 - (2 * R - 60) * hashrand(260, k, "d"); iy = c + (hashrand(260, k, "y") - 0.5) * 1.5 * R
                if math.hypot(ix - xc, iy - c) < wave - 30:
                    place(lens, ion(26, k), ix, iy, depth=0.4, jit=(f"li{k}", st))
        stroke(lens, [(xc, 0), (xc, 2 * R + 20)], width=5, color=PAL["red"], seed=261, kind="ink", alpha=0.8)
        lens.putalpha(circle_mask(lens.size, c, c, R))
        x = lerp(CPX, LX, pm); y = lerp(CPY, LY, pm); sc = lerp(0.2, 1.0, pm)
        place(cv, lens, x, y, scale=sc, depth=0.4, shadow=0.4)
        place(cv, _ring(LR), x, y, scale=sc, depth=1.6, jit=("rg2", st, 0.4, 0.1))
        if pm >= 1:
            lens_glass(cv, x, y, LR)
            place(cv, hand("magnified", 46, PAL["kraft_dark"], True), LX - LR + 20, LY + LR + 6, rot=-4, depth=0, shadow=0)
    if t >= T_CA:
        p = pin(t, T_CA + 0.05, 0.3)
        place(cv, ca_tag(56, " SIGNALS", seed=244), lerp(-400, 330, p), 250, rot=-2, depth=1.4, jit=("ct2", st))
        if t > T_CA + 0.3:
            place(cv, hand("touch sets off a calcium wave", 52, PAL["green_deep"], True), 400, 345, rot=-1, depth=0, shadow=0,
                  alpha=prog(t, T_CA + 0.3, 0.2))
    else:
        a = clamp(prog(lt, 0.3, 0.2))
        place(cv, tag("CONTACT POINT", font("mono", 34), PAL["ink"], PAL["cream"], seed=245, padx=18, pady=10),
              480, 330, rot=-2, depth=1.2, alpha=a)
        if a > 0: stroke(cv, [(610, 360), (680, 410), (728, 478)], width=4, progress=prog(lt, 0.4, 0.25), seed=257, arrow=True)
    return cv

MEM_Y = 940
def f_channel(t, st):
    """FIG 3: stretch opens a touch-sensitive Ca2+ channel; calcium flows into the cell."""
    cv = _sheet("FIG. 3 · CALCIUM CHANNEL", 251).copy(); lt = t - T_F3_IN
    T_CHAN, T_ON = o(29.26), o(29.74)
    out_s, m1 = _zone_sheet("out"); in_s, m2 = _zone_sheet("in")
    place(cv, out_s, 540, 168 - m1, anchor=(0.5, 0), depth=0.8)
    place(cv, in_s, 540, MEM_Y + 40 - m2, anchor=(0.5, 0), depth=0.8)
    place(cv, text_img("OUTSIDE THE CELL", font("mono", 32), PAL["ink"]), 80, 222, anchor=(0, 0.5), depth=0, shadow=0)
    place(cv, text_img("INSIDE THE CELL", font("mono", 32), PAL["ink"]), 80, MEM_Y + 115, anchor=(0, 0.5), depth=0, shadow=0)
    gl = prog(t, T_ON + 0.5, 0.9)
    if gl > 0:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = 120 + 380 * gl
        for k in range(5):
            rr = r * (1 - k * 0.16)
            d.ellipse([540 - rr, MEM_Y + 60 - rr * 0.55, 540 + rr, MEM_Y + 60 + rr * 0.55], fill=PAL["mustard"] + (int(26 * gl),))
        lay = lay.crop((0, MEM_Y + 40, W, H)); safe_paste(cv, lay, 0, MEM_Y + 40)
    core, _ = piece([rect_poly(0, 0, 1180, 50)], PAL["kraft"], 252, rough_amp=1.0)
    place(cv, core, 540, MEM_Y, depth=0.6)
    n_heads = 30; k_now = (lt - 0.1) * SM_FPS * 3
    op = e_out(prog(t, T_ON, 0.3))
    for row, yy in ((0, MEM_Y - 35), (1, MEM_Y + 35)):
        for k in range(n_heads):
            x = 18 + k * 36.5
            if abs(x - 540) < 70 + op * 34: continue
            if k + row * 4 > k_now: continue
            place(cv, _head(), x, yy, depth=0.5, shadow=0.7)
    for side in (-1, 1):
        place(cv, _chan_half(side), 540 + side * (40 + op * 34), MEM_Y, depth=1.3, jit=(f"ch{side}", st, 0.5, 0.2))
    ions_out = [(150, 400), (300, 530), (470, 330), (640, 480), (820, 370), (930, 560), (240, 660), (720, 640), (420, 640)]
    passers = [3, 2, 7, 8]
    for k, (x, y) in enumerate(ions_out):
        pos = (x, y)
        if k in passers and t >= T_ON + 0.15:
            j = passers.index(k); a = T_ON + 0.15 + j * 0.25; u = prog(t, a, 0.5)
            if u > 0:
                path = [(x, y), (540, MEM_Y - 120), (540, MEM_Y + 120), (300 + j * 100, MEM_Y + 260 + (j % 2) * 80)]
                seg = min(2, int(u * 3)); uu = u * 3 - seg
                pos = (lerp(path[seg][0], path[seg + 1][0], uu), lerp(path[seg][1], path[seg + 1][1], uu))
        place(cv, ion(38, k), pos[0], pos[1], depth=0.7, jit=(f"io{k}", st, 1.2, 0.0))
    if t >= T_CHAN - 0.05:
        p = pin(t, T_CHAN - 0.05, 0.3)
        place(cv, ca_tag(44, " CHANNEL", paper=PAL["cream"], seed=253), lerp(1500, 810, p), MEM_Y + 160, rot=2, depth=1.3, jit=("cl3", st))
        if p >= 1: stroke(cv, [(720, MEM_Y + 125), (650, MEM_Y + 85), (608, MEM_Y + 50)], width=4,
                          progress=prog(t, T_CHAN + 0.25, 0.3), seed=254, arrow=True)
    if t >= T_ON - 0.45:
        a = prog(t, T_ON - 0.45, 0.3)
        for side in (-1, 1):
            stroke(cv, [(540 + side * 115, MEM_Y - 85), (540 + side * 310, MEM_Y - 85)], width=7, color=PAL["red"],
                   progress=a, seed=255 + side, arrow=True, kind="ink", shadow=True)
        place(cv, hand("touch stretches the membrane", 50, PAL["red"], True), 540, MEM_Y - 150, depth=0, shadow=0, alpha=a)
    if t >= T_ON + 0.1:
        p = pin(t, T_ON + 0.1, 0.25)
        place(cv, tag("OPEN", font("anton", 72), PAL["cream"], PAL["red"], seed=256, padx=22, pady=6), 850, MEM_Y + 290,
              rot=-8, scale=lerp(1.6, 1.0, p), depth=1.5, alpha=clamp(p * 2))
    if t >= T_ON + 0.9:
        place(cv, hand("calcium rises inside = signal", 52, PAL["green_deep"], True), 500, MEM_Y + 420, rot=-1, depth=0, shadow=0,
              alpha=prog(t, T_ON + 0.9, 0.2))
    return cv

@functools.lru_cache(maxsize=2)
def _zone_sheet(which):
    if which == "out": return torn_sheet(1160, 800, (214, 230, 232), edges="tb", seed=261, amp=10)
    return torn_sheet(1160, 820, (232, 234, 204), edges="t", seed=262, amp=10)

@functools.lru_cache(maxsize=1)
def _head():
    img, _ = piece([ellipse_poly(0, 0, 15, 15, 20)], PAL["cream"], 263, rough_amp=0.5); return img

@functools.lru_cache(maxsize=2)
def _chan_half(side):
    poly = [(-34, -70), (10, -78), (34, -50), (26, 0), (34, 50), (10, 78), (-34, 70), (-46, 0)]
    if side < 0: poly = [(-x, y) for x, y in poly]
    img, _ = piece([catmull(poly + poly[:1], 4)], PAL["green_deep"], 264 + side, rough_amp=0.8)
    return img

T_P14 = o(41.86); T_SIDE1 = o(42.62); T_KAM = o(43.72); T_ELONG1 = o(44.46); T_P15 = o(45.30); T_SIDE2 = o(45.86)
T_ZYADA = o(46.78); T_ELONG2 = o(47.48); T_P16 = o(48.46); T_CURVE = o(49.82)
CX, CY, R_STK, ROW = 540, 1000, 105, 62
def f_diff(t, st):
    """FIG 4: differential growth. Contact-side cells barely elongate, outer cells elongate a lot, so the
    band must bend: the outer row is longer by (row width x bend angle)."""
    cv = _sheet("FIG. 4 · DIFFERENTIAL GROWTH", 271).copy(); lt = t - T_F4_IN
    n = 10
    li = lerp(80, 83, e_io(prog(t, T_KAM, 1.2)))
    lo = lerp(80, 104, e_io(prog(t, T_ZYADA - 0.2, 1.5))); lo = lerp(lo, 121, e_io(prog(t, T_P16 + 0.2, 1.6)))
    hl_in = t >= T_SIDE1; hl_out = t >= T_SIDE2
    # legend
    for k, (tt, txt, colr, oc) in enumerate(((T_SIDE1, "CONTACT SIDE: elongates LESS", (176, 204, 120), PAL["mustard"]),
                                            (T_SIDE2, "OUTER SIDE: elongates MORE", PAL["leaf"], PAL["terracotta"]))):
        if t >= tt - 0.05:
            p = pin(t, tt - 0.05, 0.3); y = 250 + k * 92
            chip, (ox, oy) = cell_piece(round_rect_poly(0, 0, 70, 44, 12), colr, seed=272 + k, outline=oc)
            place(cv, chip, lerp(-200, 110, p), y, depth=0.8)
            place(cv, text_img(txt, font("mono", 33), PAL["ink"]), lerp(-100, 170, p), y, anchor=(0, 0.5), depth=0, shadow=0)
    # band slides in from the left, stake pops up
    ps = pin(lt, 0.25, 0.35)
    place(cv, _stake_xsec(), CX, CY, scale=max(ps, 0.05), depth=1.4, jit=("stx", st % 3, 1.0, 0.6))
    slide = lerp(-900, 0, e_out(prog(lt, 0.15, 0.45)))
    cells = band_cells(li, lo, n)
    for row, k, poly in cells:
        poly = [(x + slide, y) for x, y in poly]
        colr = (176, 204, 120) if row == 0 else PAL["leaf"]
        oc = (PAL["mustard"] if (row == 0 and hl_in) else PAL["terracotta"] if (row == 1 and hl_out) else None)
        img, (ox, oy) = cell_piece(poly, colr, seed=280 + row * 20 + k, outline=oc, nuc_r=10, outline_w=5)
        place(cv, img, ox, oy, anchor=(0, 0), depth=0.9, jit=(f"cell{row}_{k}", st % 3, 1.3, 0.35))
    if ps > 0.5: place(cv, text_img("SUPPORT", font("mono", 30), PAL["ink"]), CX, CY, depth=0, shadow=0)
    # growth arrows + notes
    if on(t, T_KAM + 0.2, T_P15):
        a = prog(t, T_KAM + 0.2, 0.3)
        place(cv, hand("a little", 60, PAL["kraft_dark"], True), 230, 1030, rot=-4, depth=0, shadow=0, alpha=a)
        stroke(cv, [(250, 985), (290, 940), (330, 905)], width=5, progress=a, seed=291, arrow=True)
    if t >= T_ZYADA:
        a = prog(t, T_ZYADA, 0.3)
        place(cv, hand("a lot!", 66, PAL["terracotta"], True), 880, 600, rot=5, depth=0, shadow=0, alpha=a)
        tgt = [c for c in cells if c[0] == 1 and c[1] == 8][0][2]
        tx = sum(q[0] for q in tgt) / len(tgt); ty = sum(q[1] for q in tgt) / len(tgt)
        sx_, sy_ = 860, 650; dx_, dy_ = tx - sx_, ty - sy_; L_ = math.hypot(dx_, dy_) + 1e-6
        ex_, ey_ = tx - dx_ / L_ * 52, ty - dy_ / L_ * 52
        stroke(cv, [(sx_, sy_), ((sx_ + ex_) / 2 - 12, (sy_ + ey_) / 2), (ex_, ey_)], width=5, progress=a, seed=292, arrow=True)
        for k in (6, 7, 8):
            row, kk, poly = [c for c in cells if c[0] == 1 and c[1] == k][0]
            a0 = poly[0]; a1 = poly[len(poly) // 2 - 1]
            mx_, my_ = (a0[0] + a1[0]) / 2, (a0[1] + a1[1]) / 2
            dx, dy = a1[0] - a0[0], a1[1] - a0[1]; L = math.hypot(dx, dy) + 1e-6
            cxk = sum(p[0] for p in poly) / len(poly); cyk = sum(p[1] for p in poly) / len(poly)
            ux, uy = dx / L, dy / L; s = 0.36 * L
            if t < T_P16 + 1.0:
                for sgn in (-1, 1):
                    stroke(cv, [(cxk, cyk), (cxk + sgn * ux * s, cyk + sgn * uy * s)], width=4, color=PAL["ink"], seed=293 + k + sgn, arrow=True, wobble=0.2, alpha=0.85)
    if t >= T_CURVE:
        a = pin(t, T_CURVE, 0.3)
        st_img = headline_strip("= THE TENDRIL CURVES", 66, PAL["cream"], PAL["green_deep"], seed=295)
        place(cv, st_img, lerp(1700, 540, a), 1315, rot=-1.5, depth=1.4, jit=("dcv", st))
    return cv

def band_cells(li, lo, n=10, gap=0.07):
    """Cell polygons for a two-row band bent around the stake (row 0 = contact side, row 1 = outer)."""
    Li, Lo = li * n, lo * n
    theta = (Lo - Li) / ROW            # centre-lines are one row-width apart
    out = []
    ytop = CY - R_STK                   # contact point at the top of the stake
    if theta < 1e-3:
        for row in (0, 1):
            y1 = ytop - row * ROW; y0 = y1 - ROW; L = Li if row == 0 else Lo; l = L / n
            for k in range(n):
                x0 = CX - L / 2 + k * l
                out.append((row, k, round_rect_poly(x0 + l * gap / 2, y0 + 2, x0 + l * (1 - gap / 2), y1 - 2, 10)))
        return out
    Ric = Li / theta                    # contact-row centre-line radius
    Rie = Ric - ROW / 2                 # inner edge radius
    ccy = ytop + Rie                    # centre of curvature
    for row in (0, 1):
        r0, r1 = Rie + row * ROW + 2, Rie + (row + 1) * ROW - 2
        for k in range(n):
            a0 = -math.pi / 2 - theta / 2 + theta * (k + gap / 2) / n
            a1 = -math.pi / 2 - theta / 2 + theta * (k + 1 - gap / 2) / n
            arc_o = [(CX + r1 * math.cos(a0 + (a1 - a0) * j / 6), ccy + r1 * math.sin(a0 + (a1 - a0) * j / 6)) for j in range(7)]
            arc_i = [(CX + r0 * math.cos(a1 - (a1 - a0) * j / 6), ccy + r0 * math.sin(a1 - (a1 - a0) * j / 6)) for j in range(7)]
            out.append((row, k, arc_o + arc_i))
    return out

@functools.lru_cache(maxsize=1)
def _stake_xsec():
    ring, (ox, oy) = piece([ellipse_poly(0, 0, R_STK, R_STK, 48)], PAL["bamboo"], 296, rough_amp=0.7)
    inner, (ix, iy) = piece([ellipse_poly(0, 0, R_STK - 18, R_STK - 18, 40)], (120, 92, 54), 297, rough_amp=0.6, bevel=0.4)
    safe_paste(ring, inner, ix - ox, iy - oy)
    return ring

T_P21 = o(63.58); T_TOUCH4 = o(65.40); T_DISHA = o(66.18); T_GROW = o(66.94)
def f_direction(t, st):
    """FIG 5: whichever side the touch comes from, the tendril curls that way."""
    cv = _sheet("FIG. 5 · DIRECTION", 301).copy(); lt = t - T_F5_IN
    tp = pin(lt, 0.35, 0.34)
    place(cv, headline_strip("TOUCH DECIDES THE DIRECTION", 70, PAL["cream"], PAL["green_deep"], seed=302), lerp(-800, 540, tp), 262, rot=-1, depth=1.4, jit=("dir", st))
    for k, (cx, side, t_go, t_touch) in enumerate(((285, -1, T_P21 + 0.25, T_TOUCH4), (795, 1, T_TOUCH4 + 0.45, T_GROW - 0.25))):
        pp = pin(lt, 0.2 + k * 0.15, 0.35)
        fr = _panel(k)
        place(cv, fr, cx, lerp(2200, 860, pp), depth=1.2)
        if pp < 0.9: continue
        sx = cx + side * 150
        back = Image.new("RGBA", (W, H), (0, 0, 0, 0)); front = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        g = e_io(prog(t, t_go, t_touch - t_go))
        base = (cx - side * 40, 1180)
        tipx = lerp(cx - side * 40, sx - side * 22, g); tipy = lerp(1080, 800, g)
        ctrl = (cx - side * 10, lerp(1100, 950, g))
        place(cv, soil_mound(170, 40, 303 + k), cx - side * 40, 1200, anchor=(0.5, 1), depth=0.7)
        stem(cv, [base, ctrl, (tipx, tipy)], 14, 9, seed=304 + k, depth=0.9)
        draw_leaf(cv, (base[0] + ctrl[0]) / 2, (base[1] + ctrl[1]) / 2 + 20, 90, 80, rot=-side * 50, seed=306 + k, depth=0.9)
        if t >= t_touch:
            turns = 2.0 * e_out(prog(t, t_touch + 0.1, 0.8))
            coil(back, front, sx, 800, 800 + 50 * max(turns, 0.3), 22, max(turns, 0.05), 1.0, w=8, seed=308 + k,
                 phase=(math.pi if side < 0 else 0.0))
            b = pin(t, t_touch, 0.22); fade = 1 - prog(t, t_touch + 0.35, 0.25)
            if fade > 0: place(cv, star_burst(38, 309 + k), sx - side * 20, 800, scale=max(b, .05), depth=0.6, alpha=fade)
        cv.alpha_composite(back)
        place(cv, bamboo(640, 30, 5 + k), sx, 1200, anchor=(0.5, 1), depth=1.2)
        cv.alpha_composite(front)
        if t >= t_touch + 0.2:
            lbl = "TOUCH LEFT → CURLS LEFT" if side < 0 else "TOUCH RIGHT → CURLS RIGHT"
            place(cv, tag(lbl, font("mono", 24), PAL["ink"], PAL["cream"], seed=310 + k, padx=12, pady=8), cx, 1290,
                  rot=(-2 if k == 0 else 2), depth=1.0, alpha=prog(t, t_touch + 0.2, 0.2))
    return cv

@functools.lru_cache(maxsize=2)
def _panel(k):
    fr, (ox, oy) = piece([rect_poly(0, 0, 470, 760)], PAL["kraft"], 320 + k, holes=[rect_poly(16, 16, 454, 744)], rough_amp=1.2)
    inner, (ix, iy) = piece([rect_poly(16, 16, 454, 744)], (246, 240, 224), 322 + k, rough_amp=0.8, bevel=0)
    out = Image.new("RGBA", fr.size, (0, 0, 0, 0)); safe_paste(out, inner, ix - ox, iy - oy); out.alpha_composite(fr)
    return out

# (t_in, t_out, enter_style, exit_style, render_fn)
FULL = [
    (T_F1_IN, o(11.86) - 0.02, "slide_up", "tear_open", f_circ),
    (T_F2_IN, o(22.05) - 0.08, "tear_in", "slide_down", f_calcium),
    (T_F3_IN, o(30.98) - 0.02, "slide_left", "tear_open", f_channel),
    (T_F4_IN, o(51.10) - 0.02, "slide_up", "tear_open", f_diff),
    (T_F5_IN, o(70.06) - 0.03, "slide_right", "slide_down", f_direction),
]
T_IN, T_OUT = 0.38, 0.42

# ------------------------------------------------------------------ sound design cues (output times)
def register_sfx():
    SFX.clear()
    sfx(0.0, "impact", -9); sfx(0.02, "slide", -15); sfx(0.22, "slide", -16); sfx(0.62, "unfold", -15)
    sfx(1.02, "pop2", -15); sfx(T_HOOK_END + 0.06, "swish", -17)
    sfx(T_P3_TERM - 0.05, "slide", -15); sfx(T_P3_TERM + 0.2, "pencil", -22)
    sfx(T_F1_IN, "page", -13); sfx(T_F1_IN + 0.25, "pop2", -17)
    sfx(o(11.86) - 0.02, "tear", -14)
    sfx(T_P5 + 0.03, "slide", -15); sfx(T_P5 + 0.42, "tap", -14); sfx(T_P5 + 0.6, "pencil", -24)
    sfx(o(14.68) - 0.05, "swish", -18)
    sfx(T_P6 + 0.5, "pop2", -17); sfx(T_STAKE, "pop2", -15); sfx(T_TOUCH, "click", -11)
    sfx(T_F2_IN, "tear", -14); sfx(T_F2_IN + 0.3, "swish", -16); sfx(o(21.04), "sting_lo", -20)
    sfx(o(22.05) - 0.08, "page", -15)
    sfx(T_P8 + 0.05, "slide", -16); sfx(T_MECH - 0.42, "slide", -16); sfx(T_MECH - 0.12, "unfold", -13); sfx(T_SENSE, "tap", -15)
    sfx(T_F3_IN, "page", -13)
    for k in range(4): sfx(T_F3_IN + 0.1 + k * 0.09, "click", -22)
    sfx(o(29.26) - 0.05, "slide", -16); sfx(o(29.74), "click", -10); sfx(o(29.74) + 0.1, "pop2", -15)
    for j in range(4): sfx(o(29.74) + 0.15 + j * 0.25 + 0.3, "pop2", -19)
    sfx(o(30.98) - 0.02, "tear", -14)
    sfx(T_P11 + 0.02, "pop2", -17); sfx(T_P11 + 0.15, "pop2", -18); sfx(T_TENDRIL, "slide", -16); sfx(T_TENDRIL + 0.25, "pencil", -24)
    sfx(T_TURN - 0.7, "pencil", -24); sfx(T_TOUCH2, "click", -11)
    for k in range(6): sfx(T_TOUCH2 + 0.7 + k * 0.33, "tap", -21)
    sfx(T_DIFF - 0.35, "slide", -15); sfx(T_DIFF - 0.05, "unfold", -12); sfx(T_DIFF, "impact", -16)
    sfx(T_F4_IN, "page", -13); sfx(T_F4_IN + 0.25, "pop2", -17); sfx(T_SIDE1 - 0.05, "slide", -17); sfx(T_SIDE2 - 0.05, "slide", -17)
    sfx(T_ZYADA, "pencil", -24); sfx(T_CURVE, "slide", -15)
    sfx(o(51.10) - 0.02, "tear", -14)
    sfx(T_CLING, "tap", -16); sfx(T_P18 + 0.1, "swish", -18)
    sfx(T_REVEAL_PRE, "pencil", -24); sfx(T_THIG - 0.42, "swish", -20)
    sfx(T_THIG, "impact", -8)
    for i in range(0, 13, 2): sfx(T_THIG + i / SM_FPS, "tap", -18)
    sfx(T_THIG + 1.0, "pencil", -22); sfx(T_P19, "unfold", -13); sfx(T_DIR, "pencil", -24); sfx(T_TOUCH3, "pencil", -24)
    sfx(T_F5_IN, "page", -13); sfx(T_F5_IN + 0.35, "slide", -15); sfx(T_TOUCH4, "click", -12); sfx(T_GROW - 0.25, "click", -12)
    sfx(o(70.06) - 0.03, "page", -15)
    sfx(T_P24 + 0.05, "slide", -16); sfx(T_P24 + 0.3, "slide", -17)
    for k in range(3): sfx(T_CLIMB + k * 0.32, "pop2", -15)
    sfx(T_P25, "pop2", -13); sfx(T_COMMENT - 0.1, "slide", -15)
    sfx(T_END - 0.08, "swish", -19)
    sfx(T_END + 0.15, "slide", -14); sfx(T_END + 0.45, "pop2", -16); sfx(T_END + 0.22, "sting", -15)
    for i in range(0, 14, 3): sfx(T_END + 0.6 + i / SM_FPS, "tap", -20)
    sfx(T_END + 1.35, "pencil", -22)
    return sorted(SFX)
