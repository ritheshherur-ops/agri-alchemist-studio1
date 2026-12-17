"""Cut, grade and upscale the talking head in ONE ffmpeg pass so audio and video can never drift.
Cut points are snapped to 1/30 s frame boundaries; video and audio are trimmed with identical times
from the same source and joined with the concat filter (v=1:a=1)."""
import json, subprocess

FPS = 30
SEG = [(0.00, 6.90, 1.0, .45), (7.30, 14.55, 1.12, .42), (14.55, 20.42, 1.0, .45), (20.42, 26.95, 1.12, .42),
       (26.95, 29.96, 1.0, .45), (29.96, 36.20, 1.12, .42), (36.20, 46.44, 1.0, .45), (46.80, 53.68, 1.12, .42),
       (53.68, 61.05, 1.0, .45), (61.05, 66.30, 1.14, .40)]


# emphasis punch-ins on key lines (source seconds, extra zoom)
PUNCH = [(3.30, 4.48, 0.10), (10.68, 12.55, 0.07), (28.55, 29.92, 0.07), (36.10, 37.45, 0.10),
         (50.62, 51.46, 0.07), (63.85, 65.40, 0.09)]


def snap(t):
    return round(round(t * FPS) / FPS, 6)


SEG = [(snap(a), snap(b), z, fy) for a, b, z, fy in SEG]
def punch(a, b):
    out = ""
    for pa, pb, k in PUNCH:
        s0, s1 = max(a, snap(pa)) - a, min(b, snap(pb)) - a
        if s1 - s0 >= 0.4:
            out += f"+{k}*between(t,{s0:.4f},{s1:.4f})"
    return out


parts, labels, edl, t = [], [], [], 0.0
parts.append(f"[0:v]fps={FPS},split={len(SEG)}" + "".join(f"[v{i}]" for i in range(len(SEG))))
parts.append(f"[0:a]aresample=48000,asplit={len(SEG)}" + "".join(f"[a{i}]" for i in range(len(SEG))))
for i, (a, b, z, fy) in enumerate(SEG):
    d = round(b - a, 6)
    W = int(720 / z) // 2 * 2; H = int(1280 / z) // 2 * 2; x = (720 - W) // 2; y = int((1280 - H) * fy)
    parts.append(
        f"[v{i}]trim=start={a}:end={b},setpts=PTS-STARTPTS,crop={W}:{H}:{x}:{y},scale=1080:1920:flags=lanczos,"
        f"scale=w='trunc(1080*(1+0.045*t/{d})*(1{punch(a, b)})/2)*2':h=-2:eval=frame:flags=bicubic,crop=1080:1920:(iw-1080)/2:(ih-1920)*{fy},"
        "unsharp=5:5:0.5,eq=contrast=1.05:saturation=1.07:gamma=0.98,"
        "colorbalance=rs=0.02:gs=0.0:bs=-0.03:rm=0.02:bm=-0.02,vignette=angle=0.42,noise=c0s=5:c0f=t,setsar=1,format=yuv420p"
        f"[vv{i}]")
    parts.append(f"[a{i}]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={d-0.03:.4f}:d=0.03[aa{i}]")
    labels.append(f"[vv{i}][aa{i}]")
    edl.append({"src_in": a, "src_out": b, "out_start": round(t, 6), "dur": d, "zoom": z})
    t += d
parts.append("".join(labels) + f"concat=n={len(SEG)}:v=1:a=1[vc][ac]")
parts.append("[ac]highpass=f=80,afftdn=nf=-25,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,"
             "loudnorm=I=-16:TP=-1.5:LRA=9,aresample=48000,atrim=start=0.024,asetpts=PTS-STARTPTS,apad=pad_dur=0.024[ao]")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "raw/talk.mp4", "-filter_complex", ";".join(parts),
                "-map", "[vc]", "-map", "[ao]", "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "16",
                "-g", str(FPS), "-c:a", "aac", "-b:a", "192k", "edit/base/base.mp4"], check=True)
json.dump(edl, open("edit/base/edl.json", "w"), indent=1)
print(round(t, 4))
print(json.dumps(edl))
