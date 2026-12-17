# Project memory: why nursery plants die after transplanting

- Mode: Vox-style documentary explainer, paper-cut motion graphics (HyperFrames), 1080x1920, 67.7 s.
- Source: one 66 s Hindi talking-head take on a rooftop garden. Cuts: two dead pauses only (6.90-7.30, 46.44-46.80).
  A suspected stutter at 26.4 s was actually "hote hain usmein": do not cut it.
- Captions: English translation (not Hinglish), Inter 800 on a dark strip, keywords in #F2B33D, placed below the chin (y ~1386).
- Paper world: cream/kraft/dark paper sheets slide in with torn edges; cutouts animated at 12 fps plus boil jitter.
- Talking head: alternating 1.0/1.12 zoom per cut plus a 4.5% slow push-in; graphics live in the sky band (y 300-600).
- Audio: voice cleanup + SFX (paper slide, flap, stamp, tear, pop). USER CHANGE: background music removed in the final.
- Master: -14 LUFS, -1.5 dBTP. Final: review/transplant_shock_final.mp4.
- Regenerate: `python3 edit/base/cut.py` (base), `python3 edit/gen.py` (scenes), render from hf/, then `edit/master.sh`.
