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

## v2 (lip-sync fix + real SFX)
- BUG: v1 cut each segment separately (-ss/-to); video came out up to 63 ms longer than audio per segment, so the voice
  drifted ~0.33 s ahead of the lips by the end. FIX: edit/base/cut.py now trims video+audio together in one
  filter graph on frame-snapped cut points (concat v=1:a=1), plus a 24 ms compensation for the cleanup filters' lookahead.
- Verify every time: `python3 edit/synccheck.py edit/base/base.mp4` (vs source) and `python3 edit/finalcheck.py <final>` (vs base).
  v2 result: 0 frames / 0 ms in all segments.
- SFX: synthetic earshot sounds replaced by real CC0 Freesound recordings found via the Openverse API (review/SFX_CREDITS.md).
  SFX peaks sit ~7.5 dB under voice peaks. No music.
- Final: review/transplant_shock_final_v2.mp4 (-14 LUFS, -1.4 dBTP).
