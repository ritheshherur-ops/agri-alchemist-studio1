#!/usr/bin/env python3
"""Audio profile of a reference: voice vs bed level, transients at cuts, tempo.
Usage: audio_profile.py <video> <analysis.json>"""
import json, subprocess, sys, numpy as np, librosa
vid, aj = sys.argv[1], sys.argv[2]
A = json.load(open(aj))
pcm = subprocess.run(["ffmpeg","-v","error","-i",vid,"-ac","1","-ar","22050","-f","f32le","-"],capture_output=True).stdout
y = np.frombuffer(pcm, np.float32); sr = 22050; hop = 512
rms = librosa.feature.rms(y=y, hop_length=hop)[0]; t = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop)
db = 20*np.log10(rms+1e-9)
speech = np.zeros_like(t, bool)
for w in A["words"]: speech |= (t >= w["s"]) & (t <= w["e"])
# gaps: >=0.25 s away from any word
gap = np.ones_like(t, bool)
for w in A["words"]: gap &= ~((t >= w["s"]-0.25) & (t <= w["e"]+0.25))
voice_db = float(np.median(db[speech])) if speech.any() else None
bed_db = float(np.median(db[gap])) if gap.sum() > 10 else None
on = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
thr = np.mean(on) + 3*np.std(on)
peaks = librosa.util.peak_pick(on, pre_max=5, post_max=5, pre_avg=10, post_avg=10, delta=thr*0.5, wait=10)
pk_t = [round(float(librosa.frames_to_time(x, sr=sr, hop_length=hop)),2) for x in peaks if on[x] > thr]
cuts = A["cuts"]; near = sum(1 for c in cuts if any(abs(c-p) < 0.12 for p in pk_t))
tempo = float(np.atleast_1d(librosa.feature.tempo(onset_envelope=on, sr=sr, hop_length=hop))[0])
# spectral: music bed brightness during gaps
cent = librosa.feature.spectral_centroid(y=y, sr=sr, hop_length=hop)[0]
out = dict(voice_rms_db=round(voice_db,1) if voice_db else None, bed_rms_db=round(bed_db,1) if bed_db else None,
  voice_minus_bed_db=round(voice_db-bed_db,1) if voice_db and bed_db else None,
  transients=pk_t, n_transients=len(pk_t), cuts_with_transient=f"{near}/{len(cuts)}", tempo_bpm=round(tempo,1),
  gap_centroid_hz=int(np.median(cent[gap])) if gap.sum()>10 else None,
  silent_gap_fraction=round(float((db[gap] < -50).mean()),2) if gap.sum()>10 else None)
A["audio"] = out; json.dump(A, open(aj,"w"), indent=1)
print(A["file"], {k:v for k,v in out.items() if k!="transients"})
