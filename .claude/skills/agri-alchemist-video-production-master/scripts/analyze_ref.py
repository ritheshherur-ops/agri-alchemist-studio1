#!/usr/bin/env python3
"""Measure one reference video: cuts, loudness curve, transcript, frames.
Usage: analyze_ref.py <video> <outdir>"""
import json, os, re, subprocess, sys
vid, out = sys.argv[1], sys.argv[2]
os.makedirs(out + "/frames", exist_ok=True)
def run(c): return subprocess.run(c, capture_output=True, text=True)
dur = float(run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",vid]).stdout)
# 1. scene cuts (scdet)
r = run(["ffmpeg","-hide_banner","-i",vid,"-vf","scdet=threshold=10","-an","-f","null","-"])
cuts = [round(float(m),2) for m in re.findall(r"lavfi\.scd\.time: ([\d.]+)", r.stderr)]
# 2. loudness per 0.5 s (ebur128 momentary) + integrated
r = run(["ffmpeg","-hide_banner","-i",vid,"-af","ebur128=peak=true","-f","null","-"])
mom = []
for m in re.finditer(r"t:\s*([\d.]+)\s+TARGET.*?M:\s*(-?[\d.]+)", r.stderr):
    t = float(m.group(1))
    if not mom or t - mom[-1][0] >= 0.5: mom.append((round(t,1), float(m.group(2))))
I = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr); LRA = re.findall(r"LRA:\s+([\d.]+) LU", r.stderr)
TP = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
# 3. transcript (word level)
from faster_whisper import WhisperModel
model = WhisperModel(os.environ.get("WHISPER_MODEL","small"), device="cpu", compute_type="int8")
import numpy as np
pcm = subprocess.run(["ffmpeg","-v","error","-i",vid,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout
audio = np.frombuffer(pcm, dtype=np.float32)
segs, info = model.transcribe(audio, word_timestamps=True, vad_filter=True)
words, lines = [], []
for s in segs:
    lines.append(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text.strip()}")
    for w in (s.words or []): words.append({"w": w.word.strip(), "s": round(w.start,2), "e": round(w.end,2)})
# 4. frames: every 1 s + at each cut (+0.1)
run(["ffmpeg","-v","error","-y","-i",vid,"-vf","fps=1,scale=240:-2,drawtext=text='%{pts\\:hms}':x=4:y=4:fontsize=14:fontcolor=yellow:box=1:boxcolor=black","-q:v","4",f"{out}/frames/s_%03d.jpg"])
# contact sheet of 1-s frames
run(["ffmpeg","-v","error","-y","-pattern_type","glob","-i",f"{out}/frames/s_*.jpg","-vf",f"tile=8x{-(-int(dur)//8)+1}:padding=4","-frames:v","1",f"{out}/sheet.jpg"]) 
res = dict(file=os.path.basename(vid), duration=round(dur,2), cuts=cuts, n_cuts=len(cuts),
  avg_shot=round(dur/(len(cuts)+1),2), lufs_integrated=I[-1] if I else None, lra=LRA[-1] if LRA else None,
  true_peak=TP[-1] if TP else None, language=info.language, lang_prob=round(info.language_probability,2),
  speech_seconds=round(sum(w["e"]-w["s"] for w in words),1), words=words, loudness_0p5s=mom)
json.dump(res, open(f"{out}/analysis.json","w"), indent=1)
open(f"{out}/transcript.txt","w").write("\n".join(lines))
print(res["file"], res["duration"], "cuts", res["n_cuts"], "avgshot", res["avg_shot"], "LUFS", res["lufs_integrated"], "lang", res["language"], res["lang_prob"])
