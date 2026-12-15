# Installed tools: what each one was actually tested to do

Status as tested in a cloud session on 2026-12-15. The environment setup script installs them into
`/opt/video-skills` and registers their skills in `~/.claude/skills`.

| Tool | Tested and working | Not working / caveats | Use it for |
|---|---|---|---|
| **FFmpeg 6.1** (system) | drawtext, ass/subtitles (libass), xfade, zoompan, eq, curves, colorbalance, loudnorm, sidechaincompress, afftdn, scdet, blackdetect, freezedetect, libx264/libx265 | No GPU | Everything in render.py and qc.py |
| **faster-whisper** (small, int8, CPU) | English and Hindi word timestamps; 9 refs (~6 min audio) in ~4 min on 4 cores | PyAV decode crashes here → scripts decode with ffmpeg and pass a numpy array. Needs huggingface.co + its CDN hosts allowed. Hindi comes out in phonetic Devanagari with errors; VAD can drop a soft first sentence | `transcribe.py` |
| **video-use** (browser-use) | Read: workflow, hard rules (subtitles last, per-segment extract + concat, 30 ms fades, word-boundary cuts, padding) are implemented in render.py | Its transcriber needs an ElevenLabs key: replaced by faster-whisper | Method; its helpers if an ElevenLabs key is ever added |
| **herk-edit-kit** | Skills registered: edit-video, cut-silences, cut-mistakes, short-form-edit, video-storytelling, style-library … | Built around HyperFrames + ElevenLabs; its brand assets belong to its author: do not ship them | Long-form talking-head edits; silence/mistake removal review flow |
| **HyperFrames** (heygen) | Skills registered (hyperframes, cli, registry, media-use); Node 22 present | Not exercised end-to-end in this build; renders need Chromium (present) | Complex motion graphics: animated charts, maps, 3-D, when PIL cards are not enough |
| **claude-video-effects** | `setup.sh` → READY (mediapipe, opencv in its .venv); 56 face-tracked effects | Talking-head specific; heavy effects clash with the brand: use ≤ 1 per video | spotlight, slow-push, backdrop-word, checklist, tape-label for studio-kinetic mode |
| **earshot** | `make`: whoosh, paper, pop, thump, shutter, music loops, garden birdsong all generated cleanly in seconds | Listening commands (`describe`, `timeline`, `critique`) need torch + transformers (several GB): not installed; replaced by `audio_profile.py` (librosa) | Making SFX/ambience/beds; shipped kit in assets/sfx |
| **librosa** | onset/transient detection, tempo (feature.tempo) | `beat.beat_track` segfaults (numba) here: do not use | audio_profile.py |

## The skill's own scripts
| Script | Does | Verified |
|---|---|---|
| `inventory.py` | per-clip metadata, cuts, sharpness/exposure/motion per 0.5 s, best 2-s windows, flags, contact sheets, inventory.md | run on 2 clips |
| `transcribe.py` | cached word-level transcript (json + txt) | English run + cache hit |
| `render.py` | plan.json → 1080×1920 reel: clips, cards, headlines, labels, captions last, ducked music, sfx, −14 LUFS | 2 test renders, QC pass |
| `qc.py` | format, loudness, true peak, black/frozen frames, frame sheet + cut sheet | both renders |
| `analyze_ref.py`, `audio_profile.py` | study a new reference video the same way the 9 were studied | all 9 refs |
