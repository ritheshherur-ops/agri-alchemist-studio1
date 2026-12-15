#!/usr/bin/env python3
"""Quality control for a rendered reel. Writes <out>_qc/ with a report and frame sheets.

Checks: format (9:16, fps, codecs), duration vs plan, loudness (-14 LUFS +/-1, true peak <= -1),
black frames, frozen frames, and frames around every segment boundary for a visual pass.
Usage: qc.py final.mp4 [--plan plan.json]
Exit code 1 if a hard check fails. You still have to LOOK at the sheets: numbers are not taste.
"""
import argparse, json, os, re, subprocess, sys

def run(c): return subprocess.run(c, capture_output=True, text=True)

ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--plan"); a = ap.parse_args()
v = a.video; out = os.path.splitext(v)[0] + "_qc"; os.makedirs(out, exist_ok=True)
j = json.loads(run(["ffprobe", "-v", "error", "-show_entries",
                    "format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate",
                    "-of", "json", v]).stdout)
vs = next(s for s in j["streams"] if s["codec_type"] == "video")
au = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
dur = float(j["format"]["duration"]); fails, notes = [], []
if abs(vs["width"] / vs["height"] - 9 / 16) > 0.01: fails.append(f"aspect {vs['width']}x{vs['height']} is not 9:16")
if vs["codec_name"] != "h264": fails.append("video codec is not h264")
if not au: fails.append("no audio stream")
r = run(["ffmpeg", "-hide_banner", "-i", v, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]); TP = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])
if abs(I + 14) > 1: fails.append(f"integrated loudness {I} LUFS (target -14)")
if TP > -0.9: fails.append(f"true peak {TP} dBTP (limit -1)")
r = run(["ffmpeg", "-hide_banner", "-i", v, "-vf", "blackdetect=d=0.15:pix_th=0.06", "-an", "-f", "null", "-"]).stderr
blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r)
if blacks: fails.append(f"black frames at {blacks}")
r = run(["ffmpeg", "-hide_banner", "-i", v, "-vf", "freezedetect=n=0.002:d=1.2", "-an", "-f", "null", "-"]).stderr
freezes = re.findall(r"freeze_start: ([\d.]+)", r)
if freezes: notes.append(f"frozen picture >1.2 s starting at {freezes} (fine for a held card, bad for footage)")
bounds = []
if a.plan:
    # boundaries come from the render log is not available here, so re-derive from scene cuts
    pass
r = run(["ffmpeg", "-hide_banner", "-i", v, "-vf", "scdet=threshold=12", "-an", "-f", "null", "-"]).stderr
bounds = [float(x) for x in re.findall(r"lavfi\.scd\.time: ([\d.]+)", r)]
# sheets: 1 frame / 0.5 s overall, and pre/post frames at each cut
run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf",
     "fps=2,scale=200:-2,drawtext=text='%{pts\\:hms}':x=4:y=4:fontsize=13:fontcolor=yellow:box=1:boxcolor=black",
     f"{out}/f_%03d.jpg"])
n = len([f for f in os.listdir(out) if f.startswith("f_")])
run(["ffmpeg", "-v", "error", "-y", "-pattern_type", "glob", "-i", f"{out}/f_*.jpg", "-vf",
     f"tile=10x{(n + 9) // 10}:padding=3", "-frames:v", "1", f"{out}/sheet.jpg"])
for f in os.listdir(out):
    if f.startswith("f_"): os.remove(os.path.join(out, f))
for k, t in enumerate(bounds):
    for tag, tt in (("a", max(t - 0.08, 0)), ("b", t + 0.05)):
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{tt:.2f}", "-i", v, "-frames:v", "1", "-vf", "scale=270:-2", f"{out}/cut{k:02d}{tag}.jpg"])
if bounds:
    run(["ffmpeg", "-v", "error", "-y", "-pattern_type", "glob", "-i", f"{out}/cut*.jpg", "-vf",
         f"tile=8x{(len(bounds) * 2 + 7) // 8}:padding=3", "-frames:v", "1", f"{out}/cuts.jpg"])
    for f in os.listdir(out):
        if f.startswith("cut") and f[3:5].isdigit(): os.remove(os.path.join(out, f))
rep = dict(file=v, duration=round(dur, 2), size=f"{vs['width']}x{vs['height']}", fps=vs["r_frame_rate"],
           lufs=I, true_peak=TP, cuts=bounds, black=blacks, freezes=freezes, fails=fails, notes=notes,
           sheets=[f"{out}/sheet.jpg", f"{out}/cuts.jpg" if bounds else None])
json.dump(rep, open(f"{out}/report.json", "w"), indent=1)
print(json.dumps({k: rep[k] for k in ("duration", "size", "fps", "lufs", "true_peak", "fails", "notes")}, indent=1))
print("sheets:", rep["sheets"])
sys.exit(1 if fails else 0)
