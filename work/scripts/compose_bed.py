#!/usr/bin/env python3
"""Compose a quiet organic documentary bed: synthesized warm pads + earshot kalimba plucks + felt bass.
Usage: compose_bed.py <notes_dir> <out.wav> [seconds]"""
import sys, os, glob, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
SR = 48000
notes_dir, out = sys.argv[1], sys.argv[2]
total = float(sys.argv[3]) if len(sys.argv) > 3 else 82.0
rng = np.random.default_rng(7)
NOTE = {'C':0,'Cs':1,'D':2,'Ds':3,'E':4,'F':5,'Fs':6,'G':7,'Gs':8,'A':9,'As':10,'B':11}
def hz(n):
    name, octv = n[:-1], int(n[-1]); m = 12 * (octv + 1) + NOTE[name]
    return 440 * 2 ** ((m - 69) / 12)
N = int(total * SR); L = np.zeros(N); R = np.zeros(N)
bpm = 76; beat = 60 / bpm; bar = 4 * beat
prog = [  # two bars each
    (['D3','A3','Cs4','E4','Fs4'], 'D2', ['D5','Fs5','A5','E5','Cs5','A4']),
    (['B2','Fs3','A3','D4','E4'], 'B1', ['B4','D5','Fs5','E5','A4','D5']),
    (['G2','D3','Fs3','B3','D4'], 'G1', ['G4','B4','D5','Fs5','D5','B4']),
    (['A2','E3','A3','D4','E4'], 'A1', ['A4','D5','E5','A5','E5','Cs5']),
]
# ---- pads
def pad(freqs, dur, att=1.4, rel=1.8):
    n = int((dur + rel) * SR); t = np.arange(n) / SR; sig = np.zeros(n)
    for f in freqs:
        for det, g in ((1.0, 1.0), (1.0017, 0.6), (0.9983, 0.6)):
            ph = rng.uniform(0, 2 * np.pi)
            sig += g * (np.sin(2*np.pi*f*det*t + ph) + 0.25*np.sin(4*np.pi*f*det*t + ph) + 0.08*np.sin(6*np.pi*f*det*t + ph))
    env = np.minimum(1, t / att) * np.where(t < dur, 1, np.maximum(0, 1 - (t - dur) / rel))
    trem = 1 + 0.06 * np.sin(2 * np.pi * 0.23 * t + rng.uniform(0, 6))
    return sig * env * trem / len(freqs)
sos = butter(2, 1600, 'low', fs=SR, output='sos')
t0 = 0.0; k = 0
while t0 < total:
    chord, bass, mel = prog[k % 4]
    p = sosfilt(sos, pad([hz(n) for n in chord], 2 * bar))
    i0 = int(t0 * SR); i1 = min(N, i0 + len(p)); seg = p[:i1 - i0] * 0.16
    L[i0:i1] += seg * 1.0; R[i0:i1] += seg * 0.92
    # felt bass on bar starts
    for b in range(2):
        tb = t0 + b * bar; ib = int(tb * SR)
        if ib >= N: break
        nb = int(2.6 * SR); tt = np.arange(nb) / SR
        bs = (np.sin(2*np.pi*hz(bass)*2*tt) + 0.3*np.sin(4*np.pi*hz(bass)*2*tt)) * np.exp(-tt * 1.6) * np.minimum(1, tt / 0.02) * 0.10
        e = min(N, ib + nb); L[ib:e] += bs[:e - ib]; R[ib:e] += bs[:e - ib]
    t0 += 2 * bar; k += 1
# ---- kalimba
cache = {}
def kal(n):
    if n not in cache:
        x, sr = sf.read(os.path.join(notes_dir, f"k_{n}.wav"), always_2d=True); x = x.mean(1)
        if sr != SR: x = resample_poly(x, SR, sr)
        cache[n] = x / (np.abs(x).max() + 1e-9)
    return cache[n]
patterns = [[0, 1.5, 2, 3], [0, 1, 2.5, 3.5], [0.5, 1.5, 2, 3], [0, 2, 3, 3.5], [0, 1, 1.5, 3]]
t0 = 0.0; k = 0; barno = 0
while t0 < total - 1:
    chord, bass, mel = prog[(barno // 2) % 4]
    intro = barno < 2; outro = t0 > total - 6
    pat = patterns[rng.integers(len(patterns))]
    if intro: pat = pat[::2]
    for j, bpos in enumerate(pat):
        tn = max(0.0, t0 + bpos * beat + rng.normal(0, 0.012))
        if tn >= total - 2: continue
        n = mel[(j + barno * 2) % len(mel)]; x = kal(n) * rng.uniform(0.45, 0.85) * (0.6 if outro else 1.0) * 0.22
        pan = rng.uniform(-0.35, 0.35); i0 = int(tn * SR); i1 = min(N, i0 + len(x))
        L[i0:i1] += x[:i1 - i0] * (1 - pan) ; R[i0:i1] += x[:i1 - i0] * (1 + pan)
    t0 += bar; barno += 1
# simple room: short feedback delay for warmth
for d, g in ((0.031, 0.25), (0.047, 0.2), (0.089, 0.12)):
    s = int(d * SR); L[s:] += g * R[:-s]; R[s:] += g * L[:-s]
st = np.stack([L, R], 1)
fade_in, fade_out = int(1.5 * SR), int(3 * SR)
st[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]; st[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]
st /= np.abs(st).max() / 0.7
sf.write(out, st.astype(np.float32), SR)
print("wrote", out, total, "s")
