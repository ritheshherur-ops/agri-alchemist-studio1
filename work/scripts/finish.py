"""Finishing pass: voice clean-up, ducked music bed with a reveal dip, paper SFX, burned captions, loudness, export.

Inputs : raw/source.mp4 (audio), edit/video_nocap.mp4 (composited picture), sfx/*.wav
Outputs: edit/audio/*.wav stems, edit/captions.ass, edit/final.mp4, edit/audio/levels.json
"""
import json, os, re, subprocess, sys
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d

sys.path.insert(0, os.path.dirname(__file__))
import timeline as TL
import scenes as S

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = lambda *p: os.path.join(ROOT, "edit", *p)
SR = 48000
N = int(round(TL.TOTAL * SR))
SKILL_SFX = os.path.join(ROOT, "..", ".claude", "skills", "agri-alchemist-video-production-master", "assets", "sfx")
os.makedirs(E("audio"), exist_ok=True)

def sh(cmd, capture=False):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-3000:]); raise SystemExit(r.returncode)
    return r.stderr if capture else None

def load(path):
    """Any audio file -> float32 stereo at SR."""
    tmp = E("audio", "_load.wav")
    sh(["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "2", "-ar", str(SR), "-c:a", "pcm_f32le", tmp])
    return wavfile.read(tmp)[1].astype(np.float32)

def save(path, a):
    wavfile.write(path, SR, np.clip(a, -1, 1).astype(np.float32))

def lufs(path):
    out = sh(["ffmpeg", "-hide_banner", "-i", path, "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture=True)
    j = json.loads(out[out.rindex("{"):out.rindex("}") + 1])
    return float(j["input_i"]), float(j["input_tp"])

def db(x): return 10 ** (x / 20)

# ------------------------------------------------------------------ 1. voice: EDL cut + clean-up chain
def build_voice():
    segs = TL.EDL; parts = []; fc = []
    for i, (a, b) in enumerate(segs):
        d = b - a; f = 0.025
        fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d={f},afade=t=out:st={d - f:.4f}:d={f}[s{i}]")
        parts.append(f"[s{i}]")
    fc.append("".join(parts) + f"concat=n={len(segs)}:v=0:a=1[cut]")
    chain = ("highpass=f=80,lowpass=f=15000,afftdn=nr=10:nf=-42:tn=1,"
             "equalizer=f=220:t=q:w=1.0:g=-2.0,equalizer=f=3200:t=q:w=1.2:g=2.2,equalizer=f=9500:t=q:w=0.8:g=1.2,"
             "deesser=i=0.35:m=0.5:f=0.5,"
             "acompressor=threshold=-21dB:ratio=3:attack=6:release=90:makeup=2:knee=4,"
             "alimiter=limit=0.89:attack=3:release=40:level=false")
    fc.append(f"[cut]{chain},aresample={SR},apad=whole_len={N}[v]")
    raw = E("audio", "voice_proc.wav")
    sh(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(ROOT, "raw", "source.mp4"), "-filter_complex", ";".join(fc),
        "-map", "[v]", "-ac", "2", "-c:a", "pcm_f32le", raw])
    v = load(raw)[:N]
    if len(v) < N: v = np.pad(v, ((0, N - len(v)), (0, 0)))
    li, _ = lufs(raw)
    v *= db(-16.0 - li)                       # voice stem sits at -16 LUFS before the final loudnorm
    save(E("audio", "voice.wav"), v)
    return v

# ------------------------------------------------------------------ 2. music bed: baseline, sidechain duck, reveal dip, end swell
def envelope_points(t):
    """Static bed automation in dB (before ducking)."""
    g = np.zeros_like(t)
    def ramp(t0, t1, g0, g1):
        m = (t >= t0) & (t < t1); g[m] += g0 + (g1 - g0) * (t[m] - t0) / (t1 - t0)
    # reveal: dip the bed into near-silence for the pause before "thigmotropism", bloom back after
    pre, hit = S.T_REVEAL_PRE, S.T_THIG
    ramp(pre - 0.5, pre, 0, -16); ramp(pre, hit + 0.15, -16, -16); ramp(hit + 0.15, hit + 1.2, -16, 1.5)
    ramp(hit + 1.2, hit + 3.0, 1.5, 0)
    # ending: bed lifts under the brand signature, then fades out
    ramp(S.T_END, S.T_END + 0.6, 0, 5); ramp(S.T_END + 0.6, TL.TOTAL - 1.0, 5, 5); ramp(TL.TOTAL - 1.0, TL.TOTAL, 5, -40)
    # gentle fade in
    ramp(0, 0.4, -12, 0)
    return g

def build_bed(v):
    bed = load(os.path.join(ROOT, "sfx", "bed_papercut.wav"))[:N]
    if len(bed) < N: bed = np.pad(bed, ((0, N - len(bed)), (0, 0)))
    bi, _ = lufs(os.path.join(ROOT, "sfx", "bed_papercut.wav"))
    base = -29.5 - bi                         # bed ~13.5 LU under the voice before ducking
    t = np.arange(N) / SR
    g_db = envelope_points(t) + base
    # sidechain: speech presence from the voice RMS (20 ms), attack 60 ms / release 450 ms, 4.5 dB duck
    mono = v.mean(axis=1); hop = SR // 100
    frames = mono[: len(mono) // hop * hop].reshape(-1, hop)
    rms = uniform_filter1d(np.sqrt((frames ** 2).mean(axis=1) + 1e-12), 2)
    gate = (20 * np.log10(rms + 1e-9) > -38).astype(np.float32)
    sm = np.zeros_like(gate); a_att = 1 - np.exp(-1 / 6.0); a_rel = 1 - np.exp(-1 / 45.0)
    for i in range(1, len(gate)):
        a = a_att if gate[i] > sm[i - 1] else a_rel
        sm[i] = sm[i - 1] + a * (gate[i] - sm[i - 1])
    duck = np.interp(t, np.arange(len(sm)) * hop / SR, sm) * -4.5
    bed *= db(g_db + duck)[:, None]
    save(E("audio", "bed.wav"), bed)
    return bed

# ------------------------------------------------------------------ 3. SFX track from the scene cue list
SFX_MASTER = -2.0
def sfx_path(name):
    p = os.path.join(ROOT, "sfx", name + ".wav")
    if os.path.exists(p): return p
    for ext in (".m4a", ".wav"):
        p = os.path.join(SKILL_SFX, name + ext)
        if os.path.exists(p): return p
    raise FileNotFoundError(name)

def build_sfx():
    cues = S.register_sfx(); cache = {}; out = np.zeros((N, 2), np.float32)
    for t0, name, gain in cues:
        if name not in cache:
            a = load(sfx_path(name)); pk = np.abs(a).max() + 1e-9; cache[name] = a / pk * db(-1.0)
        a = cache[name] * db(gain + SFX_MASTER)
        i0 = int(round(max(0.0, t0) * SR)); i1 = min(N, i0 + len(a))
        if i0 < N: out[i0:i1] += a[: i1 - i0]
    save(E("audio", "sfx.wav"), out)
    return out, len(cues)

# ------------------------------------------------------------------ 4. captions (ASS, burned last)
def ass_time(t):
    t = max(0.0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

CAP_SIZE, CAP_MAX_W = 62, 860
def split_caption(txt):
    """One line if it fits CAP_MAX_W at CAP_SIZE, else two balanced lines (break at the space nearest the middle)."""
    from PIL import ImageFont
    f = ImageFont.truetype(os.path.join(ROOT, "fonts", "Montserrat-ExtraBold.ttf"), CAP_SIZE)
    if f.getlength(txt) <= CAP_MAX_W: return [txt]
    ws = txt.split(); best = None
    for k in range(1, len(ws)):
        a, b = " ".join(ws[:k]), " ".join(ws[k:]); m = max(f.getlength(a), f.getlength(b))
        if best is None or m < best[0]: best = (m, [a, b])
    return best[1]

def build_captions(draft=False):
    hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Montserrat ExtraBold,62,&H00FFFFFF,&H00FFFFFF,&H00141B12,&H8C000000,0,0,0,0,100,100,0.5,0,1,5,3,2,80,80,410,1
Style: Ink,Montserrat ExtraBold,62,&H002C4A1E,&H002C4A1E,&H00D6ECF4,&H00000000,0,0,0,0,100,100,0.5,0,1,2,0,2,80,80,410,1
Style: Draft,Space Mono,26,&H30FFFFFF,&H30FFFFFF,&H90000000,&H90000000,1,0,0,0,100,100,2,0,3,6,0,7,24,24,24,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    caps = [(TL.o(a), TL.o(b), txt) for a, b, txt in TL.CAPS_EN]
    # while a full paper sheet is fully on screen, captions switch to dark-green ink (keywords terracotta)
    # (FIG 1 is excluded: its caption zone is the dark soil band, where white captions read better)
    wins = [(t_in + S.T_IN, t_out) for t_in, t_out, _, _, fn in S.FULL if fn.__name__ != "f_circ"]
    def pieces(a, b):
        cuts = sorted({a, b} | {x for w in wins for x in w if a < x < b})
        for p0, p1 in zip(cuts, cuts[1:]):
            ink = any(w0 <= p0 and p1 <= w1 for w0, w1 in wins)
            yield p0, p1, ink
    lines = []
    for i, (a, b, txt) in enumerate(caps):
        if i + 1 < len(caps): b = min(b, caps[i + 1][0] - 0.02)
        b = max(b, a + 0.30)
        for p0, p1, ink in pieces(a, b):
            if p1 - p0 < 0.04: continue
            hi, base = ("&H4265C1&", "&H2C4A1E&") if ink else ("&H26A8DE&", "&HFFFFFF&")
            out_lines = []
            for line in split_caption(txt):
                words = []
                for w in line.split():
                    key = re.sub(r"[^a-z]", "", w.lower())
                    words.append(f"{{\\c{hi}}}{w}{{\\c{base}}}" if key in TL.KEYWORDS_EN else w)
                out_lines.append(" ".join(words))
            pop = "{\\fscx92\\fscy92\\t(0,90,\\fscx100\\fscy100)}" if p0 == a else ""
            lines.append(f"Dialogue: 0,{ass_time(p0)},{ass_time(p1)},{'Ink' if ink else 'Cap'},,0,0,{375 if len(out_lines) > 1 else 0},,{pop}{(chr(92) + 'N').join(out_lines)}")
    if draft:
        lines.append(f"Dialogue: 1,{ass_time(0)},{ass_time(TL.TOTAL)},Draft,,0,0,0,,DRAFT · for review")
    path = E("captions_draft.ass" if draft else "captions.ass")
    open(path, "w").write(hdr + "\n".join(lines) + "\n")
    return path, len(lines)

# ------------------------------------------------------------------ 5. mix, loudness, export
def main(draft=False):
    v = build_voice(); bed = build_bed(v); fx, n_cues = build_sfx()
    mix = v + bed + fx
    save(E("audio", "mix_pre.wav"), mix * 0.5)
    # loudness: gain to -14 LUFS, then a 4x-oversampled limiter so true peak stays <= -1.5 dBTP; one correction pass
    target = -14.0; i_pre, _ = lufs(E("audio", "mix_pre.wav")); g = target - i_pre
    for _ in range(3):
        sh(["ffmpeg", "-v", "error", "-y", "-i", E("audio", "mix_pre.wav"), "-af",
            f"volume={g:.3f}dB,aresample=192000,alimiter=limit=0.80:attack=1:release=60:level=false,aresample={SR}",
            "-c:a", "pcm_s24le", E("audio", "mix.wav")])
        i_out, tp_out = lufs(E("audio", "mix.wav"))
        if abs(i_out - target) < 0.2: break
        g += target - i_out
    cap, n_caps = build_captions(draft)
    fonts = os.path.join(ROOT, "fonts")
    final = E("draft.mp4" if draft else "final.mp4")
    venc = (["-preset", "veryfast", "-crf", "23"] if draft else
            ["-preset", "slow", "-crf", "16", "-maxrate", "24M", "-bufsize", "48M"])
    sh(["ffmpeg", "-v", "error", "-y", "-i", E("video_nocap.mp4"), "-i", E("audio", "mix.wav"),
        "-vf", f"ass={cap}:fontsdir={fonts}", "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", *venc, "-profile:v", "high", "-level", "4.2", "-pix_fmt", "yuv420p", "-r", "30", "-g", "60",
        "-c:a", "aac", "-b:a", "256k", "-ar", str(SR), "-movflags", "+faststart", final])
    # report measured levels per stem (what the mix is made of, before the final gain)
    rep = {"voice_stem": lufs(E("audio", "voice.wav")), "bed_stem": lufs(E("audio", "bed.wav")),
           "sfx_stem": lufs(E("audio", "sfx.wav")), "final": lufs(final), "sfx_cues": n_cues, "captions": n_caps}
    json.dump(rep, open(E("audio", "levels.json"), "w"), indent=1)
    print(json.dumps(rep, indent=1)); print("wrote", final)

if __name__ == "__main__":
    if "--captions" in sys.argv: print(build_captions("--draft" in sys.argv))
    else: main(draft="--draft" in sys.argv)
