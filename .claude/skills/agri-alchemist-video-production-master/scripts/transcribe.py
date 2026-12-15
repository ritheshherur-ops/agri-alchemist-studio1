#!/usr/bin/env python3
"""Word-level transcript with faster-whisper (local, free). Cached: never re-transcribes an unchanged file.
Usage: transcribe.py <media> [--out edit/transcripts] [--lang hi|en|auto] [--model small|medium] [--translate]
Writes <name>.json  {"language", "words":[{"w","s","e"}], "segments":[{"s","e","text"}]}  and <name>.txt
Hindi comes out in Devanagari; write Hinglish captions yourself from it (captions.lines in the plan).
Model download needs huggingface.co (allowed in this environment). Set HF_HUB_DISABLE_XET=1 if Xet hosts fail."""
import argparse, hashlib, json, os, subprocess, sys
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("media"); ap.add_argument("--out", default="edit/transcripts")
ap.add_argument("--lang", default="auto"); ap.add_argument("--model", default=os.environ.get("WHISPER_MODEL", "small"))
ap.add_argument("--translate", action="store_true"); a = ap.parse_args()
os.makedirs(a.out, exist_ok=True); name = os.path.splitext(os.path.basename(a.media))[0]
st = os.stat(a.media); key = hashlib.md5(f"{a.media}{st.st_size}{st.st_mtime}{a.model}{a.lang}{a.translate}".encode()).hexdigest()
jp = os.path.join(a.out, name + ".json")
if os.path.exists(jp) and json.load(open(jp)).get("cache_key") == key:
    print("cached", jp); sys.exit(0)
from faster_whisper import WhisperModel
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", a.media, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
audio = np.frombuffer(pcm, np.float32)  # decode with ffmpeg: faster-whisper's PyAV path is broken here
m = WhisperModel(a.model, device="cpu", compute_type="int8")
segs, info = m.transcribe(audio, word_timestamps=True, vad_filter=True, language=None if a.lang == "auto" else a.lang,
                          task="translate" if a.translate else "transcribe")
words, out_s = [], []
for s in segs:
    out_s.append(dict(s=round(s.start, 2), e=round(s.end, 2), text=s.text.strip()))
    words += [dict(w=w.word.strip(), s=round(w.start, 2), e=round(w.end, 2), p=round(w.probability, 2)) for w in (s.words or [])]
json.dump(dict(file=a.media, cache_key=key, language=info.language, words=words, segments=out_s), open(jp, "w"), ensure_ascii=False, indent=1)
open(os.path.join(a.out, name + ".txt"), "w").write("\n".join(f"[{s['s']:7.2f}-{s['e']:7.2f}] {s['text']}" for s in out_s))
print(f"{jp}: {info.language} {len(words)} words, {len(out_s)} phrases")
