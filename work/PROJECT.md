# Project memory: "How do climbers know where to grab?" (thigmotropism, paper-cut edition)

Review cut: `work/edit/final.mp4` (not in git; rebuild with the steps below).
Phase 1 analysis, transcript, science check and cut list: `EDITING_MAP.md`.

## What was made
- **Mode:** studio-kinetic talking head + field-guide paper cutaways (the "scientific paper-cut" brief).
- **Spine:** touch tells a tendril where to grow → thigmotropism.
- **Hook:** the speaker's own first line (P1), with paper strips: HOW DO CLIMBERS / KNOW WHERE TO GRAB? and a tendril
  unfurling toward a "?" tag.
- **Cut:** 75.7 s → 69.7 s of speech + 1.7 s brand hold = 71.4 s. Removed: P2 filler ("let me explain…"), P23
  (word-for-word repeat of the reveal line) and three short pauses. Every cut sits in measured silence, 25 ms fades.
- **Reveal:** the speaker's natural 0.4 s pause before "thigmotropism" is kept. The music dips to near silence
  (−53 dB vs −36 dB elsewhere), a magnifier glides in, cut-out letters assemble on the word, and there's a soft impact.
- **Full-screen paper figures (voice continues):** FIG 1 circumnutation (time-lapse tip circling), FIG 2 calcium signal
  (textbook callout: contact point → magnified cells, Ca²⁺ wave from the contact surface), FIG 3 calcium channel
  (stretch → channel opens → Ca²⁺ in), FIG 4 differential growth (contact side elongates less, outer side more, band
  bends round the support; the geometry follows the real constraint), FIG 5 direction (side-by-side: stake left → curls
  left, stake right → curls right).
- **Sky-zone dioramas** sit on a vellum (tracing-paper) panel so the thin tendrils read against the white building.
  They always enter and exit through the top, never over the face.
- **Definition cards:** circumnutation, mechanosensing, thigmotropism (Greek roots thigma = touch, tropos = turning;
  the highlighter lands on "direction" and "touch" as he says them).
- **Ending:** GOT IT? bubble + TELL ME IN THE COMMENTS, then a kraft brand card: AGRI ALCHEMIST cut-out letters, sprout
  emblem, "Rithesh Herur" handwritten, @agri_alchemist.
- **Added annotations (not spoken):** contact side vs outer side labels; "MOST CLIMBERS" (softens "normally saare
  climbers") with pea, cucumber and bitter gourd (all tendril climbers); the channel diagram shows the correct causal
  order even though the speech says "mechanosensing → channels" loosely.

## Look and sound
- Palette: deep botanical green, leaf, cream, kraft, soil, with mustard, terracotta and red accents. No neon.
- Fonts (OFL, in `fonts/`): Anton (headlines), Space Mono (labels), Kalam (handwriting), DM Serif Display + Libre
  Baskerville (definitions), Montserrat ExtraBold (captions; static instance made from the variable font).
- Stop-motion at 12 fps over 30 fps video; textures, scissor rims, torn edges and shadows are all procedural.
- Grade: natural, slight midtone warmth, saturation +5 % (`compose.py` GRADE).
- Captions: **English** (translated from the Hinglish speech, see `CAPTIONS_EN.md`), 2–5 words, two lines when
  long, white with a dark outline over footage. On paper figures they switch to dark-green
  ink with terracotta keywords (FIG 1 keeps white because its caption zone is soil). Science words are mustard over
  footage. None on "thigmotropism" at the reveal.
- Audio (measured): voice stem −16.0 LUFS after HPF, denoise, EQ, de-ess, compression. The music bed (`compose_bed.py`:
  warm pads, kalimba, felt bass, 76 BPM, D major) sits 16.3 dB under the voice during speech, with a 4.5 dB sidechain
  duck. 99 paper SFX cues synced to the animation. Final: **−14.0 LUFS integrated, −1.9 dBTP**.
- Export: 1080×1920, 30 fps, H.264 High (crf 16, ~8.4 Mb/s), AAC 256 kb/s 48 kHz, +faststart. The source is 720×1280,
  so the speaker footage is upscaled (Lanczos + light sharpening). It is not restored detail; the paper graphics are
  native 1080p.

## Rebuild
```
cd work
ln -s <source.mp4> raw/source.mp4           # the uploaded take
python3 scripts/compose_bed.py sfx/notes sfx/bed_papercut.wav 82   # music bed (git-ignored)
./scripts/render_par.sh                     # picture: edit/video_nocap.mp4 (4 parallel chunks)
python3 scripts/finish.py                   # audio mix, captions, loudness, edit/final.mp4
python3 ../.claude/skills/agri-alchemist-video-production-master/scripts/qc.py edit/final.mp4
python3 scripts/compose.py --stills 12.0,30.5 --tag x   # spot-check frames into edit/stills/
```
Scenes and timings live in `scripts/scenes.py` (cue times are source timestamps mapped through `timeline.o()`);
the cut list, punch-ins and captions are in `scripts/timeline.py`.

## Learned for next time
- The creator wants a **draft + labelled frames first** and approves before any final export
  (`finish.py --draft` adds a DRAFT tag). Captions in **English**, even when the speech is Hinglish.
- faster-whisper's VAD drops long stretches of Hinglish speech. Run without VAD.
- Thin light-green paper pieces vanish on white buildings: use a vellum panel and darker, thicker strokes.
- Overlays in the sky zone must leave upward; anything moving down crosses the face.
- Full-screen sheets: keep content above y ≈ 1380 so captions stay clear.
