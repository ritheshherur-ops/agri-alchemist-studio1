#!/usr/bin/env python3
"""Inventory raw footage: metadata, scene cuts, per-second sharpness/exposure/motion, best moments, contact sheet.
Usage: inventory.py <footage_dir_or_files...> [--out edit/inventory]
Writes inventory.md (the reading view) + <clip>.json + <clip>_sheet.jpg. Scores are hints: always look at the sheet."""
import argparse, glob, json, os, re, subprocess
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("paths", nargs="+"); ap.add_argument("--out", default="edit/inventory"); a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
EXT = (".mp4", ".mov", ".m4v", ".mkv", ".avi", ".3gp", ".webm", ".jpg", ".jpeg", ".png", ".heic")
files = []
for p in a.paths:
    files += sorted(f for f in glob.glob(os.path.join(p, "*")) if f.lower().endswith(EXT)) if os.path.isdir(p) else [p]
def run(c): return subprocess.run(c, capture_output=True, text=True)
rows = []
for f in files:
    n = os.path.splitext(os.path.basename(f))[0]
    j = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate:stream_tags=rotate",
                        "-of", "json", f]).stdout or "{}")
    v = next((s for s in j.get("streams", []) if s["codec_type"] == "video"), {}); has_a = any(s["codec_type"] == "audio" for s in j.get("streams", []))
    dur = float(j.get("format", {}).get("duration", 0) or 0); w, h = v.get("width", 0), v.get("height", 0)
    if f.lower().endswith((".jpg", ".jpeg", ".png", ".heic")) or dur < 0.2:
        rows.append(dict(file=f, kind="photo", w=w, h=h)); continue
    # per-0.5 s grey frames 96x(?) for metrics
    gw, gh = 96, 170
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", f"fps=2,scale={gw}:{gh},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, gh, gw).astype(np.float32) if raw else np.zeros((0, gh, gw))
    sharp = [float(np.var(np.diff(x, axis=0)[:, :-1] + np.diff(x, axis=1)[:-1, :])) for x in fr]
    bright = [float(x.mean()) for x in fr]; motion = [0.0] + [float(np.abs(fr[k] - fr[k - 1]).mean()) for k in range(1, len(fr))]
    r = run(["ffmpeg", "-hide_banner", "-i", f, "-vf", "scdet=threshold=12", "-an", "-f", "null", "-"]).stderr
    cuts = [round(float(x), 2) for x in re.findall(r"lavfi\.scd\.time: ([\d.]+)", r)]
    lufs = None
    if has_a:
        r = run(["ffmpeg", "-hide_banner", "-i", f, "-af", "ebur128", "-f", "null", "-"]).stderr
        m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); lufs = float(m[-1]) if m else None
    s = np.array(sharp) if sharp else np.zeros(1); b = np.array(bright) if bright else np.zeros(1); mo = np.array(motion) if motion else np.zeros(1)
    sn = s / (np.percentile(s, 90) + 1e-6)
    score = np.clip(sn, 0, 1.2) * (1 - np.clip(np.abs(b - 120) / 120, 0, 1)) * (1 - np.clip((mo - 12) / 30, 0, 0.8))
    # best windows of 2 s (4 samples)
    best = []
    if len(score) >= 4:
        win = np.convolve(score, np.ones(4) / 4, mode="valid"); order = np.argsort(-win)
        for k in order:
            t = k / 2
            if all(abs(t - x) > 2.5 for x, _ in best): best.append((float(t), round(float(win[k]), 2)))
            if len(best) == 4: break
    flags = []
    if b.mean() < 55: flags.append("dark")
    if b.mean() > 200: flags.append("overexposed")
    if np.median(mo) > 18: flags.append("shaky/fast")
    if np.median(sn) < 0.35: flags.append("soft focus")
    d = dict(file=f, kind="video", dur=round(dur, 2), w=w, h=h, fps=v.get("r_frame_rate"), audio=has_a, lufs=lufs, cuts=cuts,
             best_2s_windows=best, flags=flags, sharp_per_0p5s=[round(x, 1) for x in sharp],
             bright_per_0p5s=[round(x) for x in bright], motion_per_0p5s=[round(x, 1) for x in motion])
    json.dump(d, open(os.path.join(a.out, n + ".json"), "w"), indent=1)
    cols = 8; nfr = max(1, int(dur)); rows_n = (nfr + cols - 1) // cols
    run(["ffmpeg", "-v", "error", "-y", "-i", f, "-vf",
         f"fps=1,scale=180:-2,drawtext=text='%{{pts\\:hms}}':x=3:y=3:fontsize=12:fontcolor=yellow:box=1:boxcolor=black,tile={cols}x{rows_n}:padding=3",
         "-frames:v", "1", os.path.join(a.out, n + "_sheet.jpg")])
    rows.append(d); print(f"{n}: {dur:.1f}s {w}x{h} best={best} flags={flags}")
md = ["# Footage inventory", "", "| clip | dur | size | audio LUFS | best 2 s windows (start, score) | flags |", "|---|---|---|---|---|---|"]
for d in rows:
    if d["kind"] == "photo": md.append(f"| {os.path.basename(d['file'])} | photo | {d['w']}x{d['h']} | | | |"); continue
    md.append(f"| {os.path.basename(d['file'])} | {d['dur']} | {d['w']}x{d['h']} | {d['lufs']} | {d['best_2s_windows']} | {', '.join(d['flags'])} |")
open(os.path.join(a.out, "inventory.md"), "w").write("\n".join(md) + "\n"); print("wrote", os.path.join(a.out, "inventory.md"))
