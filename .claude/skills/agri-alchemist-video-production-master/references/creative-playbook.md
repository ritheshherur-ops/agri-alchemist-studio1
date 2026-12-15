# Creative playbook: Agri Alchemist

Brand: AGRI ALCHEMIST: agriculture, horticulture, terrace & kitchen gardening, plant science, soil biology,
sustainable farming, environment. Goal: viewers understand, get curious, and feel connected to nature.
Feel: authentic, intelligent, engaging, educational, beautiful. Real footage first. Story over effects.

## 1. Creative direction (decision rules)
- **Real beats designed.** Every fact that can be *shown* with real footage is shown with real footage
  (macro, hands, soil, roots, terrace, market, field). Designed cards are for what cannot be filmed:
  names, numbers, Latin binomials, chemistry, timelines, comparisons.
- **One video = one subject + one surprise.** If you cannot say the surprise in 8 words, the video has no
  spine yet. ("Harsingar drops every flower before sunrise." "Your tulsi is dying from too much love.")
- **Recognisable, not identical.** Fixed: palette, headline type, tape labels, header strip, CTA
  shape. Varies: accent colour per topic (saffron default, red for danger/myth, leaf green for "do this"),
  footage, structure archetype, length.
- **Science is never sacrificed.** Every claim on screen must be correct in its exact wording. Latin names
  in italics in labels when possible, genus capitalised, species lower case. Write "may", "commonly",
  "in most Indian conditions" when the truth is conditional. If a footage moment contradicts the
  narration (wrong plant, wrong stage), cut the footage, not the fact.

## 2. Storytelling frameworks (pick one; the reference that proves it is in brackets)
1. **Paradox → reveal ladder** [7]: impossible-sounding observation → name → Latin name & meaning → why →
   3–5 facts, each a level deeper → plot twist → question CTA. *Default for a single plant.*
2. **Mystery → investigation** [9]: sensory question ("that smell", "these white spots on leaves") → not X,
   it's Y → name → myth/belief → truth (science) → twist → "which team are you?" CTA.
3. **List tour** [6]: promise of N items → item 1…N each = name card + real footage + one line → "which
   one is yours?" CTA. Order items weakest→strongest; put the most surprising one last-but-one.
4. **Myth → proof → rule** [3, 4]: "Most people do X" → why that fails (mechanism) → what actually
   works (rule with a number) → keyword CTA ("comment SOIL for the checklist").
5. **Problem → feeling → transformation** [VID]: the dry fact vs. the lived experience (the sad balcony vs.
   the first tomato) → how → invitation.
6. **Process / time-lapse**: day 0 → day N with dated cards (seed, germination, true leaves, flowering,
   harvest). Labels give day numbers; the one thing that went wrong is the twist.

## 3. Hook generation (write 10, keep 1: [3])
Rules: spoken at 0.0 s, ≤ 4 s, ≤ 14 words, contains a concrete noun from the footage, opens a gap that the
next 5–8 s start to close. The first frame must already show the subject.
Hook patterns with Agri examples:
- **Paradox** [7]: "Every morning a white carpet. On the tree? Zero."
- **Sensory question** [9]: "That smell on winter nights. Where is it coming from?"
- **Contrarian** [3]: "Stop watering your plants every day. Seriously."
- **Belief → wrong** [3]: "You think yellow leaves mean too little water. It's usually the opposite."
- **Stakes + number** [VID, 4]: "One teaspoon of soil holds more microbes than there are people on Earth."
- **Direct accusation** [5]: "Your money plant has already told you it's dying. You just didn't look."
- **List promise** [6]: "Every state in India has its own flower. Do you know yours?"
- **Nostalgia**: "Remember picking these on the way to school?"
Score each hook 1–5 on: concrete, surprising, visual in first frame, true without footnotes. Keep the
highest; if two tie, pick the one that the footage proves fastest.

## 4. Scene selection (from raw footage)
Run `inventory.py`; then LOOK at every sheet. Choose by:
1. **Proof value**: does this shot prove the spoken fact? (the latex drop, the root nodules, the bloom at
   dusk) beats "pretty".
2. **Sharpness and exposure** (inventory score ≥ 0.4 is usually usable; < 0.25 only if irreplaceable).
3. **Motion with purpose**: a hand entering, a petal falling, a slow push; avoid aimless pans and shaky
   handheld unless it is a deliberate POV.
4. **Variety ladder**: wide (place) → medium (plant) → close (part) → macro (detail) → hands/person (scale).
   Do not cut two shots of the same size and angle back-to-back (it reads as a jump cut).
5. **Kill list**: duplicates of the same moment (keep the best take), out-of-focus macro, frames where
   the subject leaves the frame, footage contradicting the fact, unfixable wind noise in sync sound.

## 5. Shot sequencing rules
- Open on the most striking real image that matches the hook word-for-word.
- Cut on the noun: the picture changes when the narration names a new thing (6, 7, 9).
- Max 4 s on any shot without a change (text build, label, zoom, or cut). Typical 1.5–3 s.
- A designed card never runs longer than 3 s without a new element appearing.
- Pattern interrupt at ~60 % (dark card / "PLOT TWIST" / "now the interesting part").
- Return to the creator's face (if any) for the CTA: people answer people.
- End on the payoff image + CTA, and cut the outro under 3 s. No long logo stings (the Barsol 4-s end cards
  are a brand-agency choice that wastes retention).

## 6. Transitions
Default is the **hard cut** (≈90 % of all transitions in the set). Allowed, sparingly:
- Hard cut + whoosh on entering a card (the sfx sells it; no visual wipe needed).
- Push-in (`push: 0.06–0.10`) across a shot that carries an important line.
- Punch-in cut on the same talking-head shot (`zoom` 1.0 → 1.2) to hide a jump and add emphasis.
- Speed ramp (`speed` 0.5–0.8) only on real motion that deserves it (falling petals, water drop).
- Never: spins, glitches, page curls, RGB-split as a habit. One "flash" moment per video max in studio mode.

## 7. Typography & graphics standards (built into render.py)
- Headline: **Anton** (condensed caps), 2 stacked lines, top-left at 7 % margin, top at 11 % of height;
  line 1 white (on footage) or ink #1F1B16 (on paper) 118 px; line 2 accent 150 px @1080 wide; auto-shrinks
  to 86 % width. Lines rise in 0.22 s, 0.35 s apart. Max 4 words per line, 2 lines (3 only for a list).
- Accent per topic: saffron #E8601C (default, curiosity), sindoor red #C8302A (danger, myth, toxic, "why?"),
  leaf green #2F6B3A (correct practice, healthy, ✓).
- Labels: **Space Mono Bold** caps, 34 px, on cream tape (`tape`) or red tag (`tag`). Use for Latin names,
  etymologies, units, dates, "LIFESPAN: 1 NIGHT", "pH 6.0–7.0". 2–5 words.
- Header strip on cards: `@handle · TOPIC · FIG. n` in mono, 24 px: the series signature.
- Captions (talking head / real-tour): Montserrat bold 70 px (`clean`), Anton 96 px caps (`bold`),
  or Instrument Serif 80 px (`serif`, ref 6 feel). 2–4 words per line, keyword in accent. Position 66–70 %
  of height (above Instagram's bottom UI, below the face). Captions skip cards (the headline is the caption).
- Selfie / close talking heads put the face in the top 40 %: set `headline_y` 0.40 (chest height) so the
  headline never covers the face; captions one line (`size` 70, `max_words` 3) at `y` 0.70.
- Safe zone: keep text out of the bottom 22 % and right 12 % (Instagram buttons and caption overlay),
  and out of the top 6 %.
- Hinglish captions: write `captions.lines` in Roman script by hand from the Devanagari transcript; keep
  English plant names and Latin names in their correct spelling.

## 8. Audio & sound design
- Voice is king: voice-to-bed ≥ 9 dB under speech (refs 1, 2, 4, 7, VID: 9–15 dB). Never let music
  compete (ref 6 does; do not copy that).
- Music: one bed for the whole video, `gain_db` −20 to −24 with ducking on; swells between sentences are
  automatic from the sidechain release. Fade in 0.8 s, out 1.5 s. Use the creator's licensed music or add a
  trending track inside Instagram at upload (then render with `music` off or very low).
- Shipped kit (`assets/sfx`, made with earshot, royalty-free): `whoosh` (card entrance), `paper`
  (tape/label), `pop` (small element), `thump` (reveal/twist), `shutter` (photo/specimen), `bed_warm`,
  `bed_playful` (loops), `amb_garden` (birdsong bed for garden scenes). Make more with
  `earshot make "<words>" -o x.wav`.
- SFX at −12 to −16 dB, on ≤ 1 in 3 cuts (refs: 3/18 to 10/30 cuts carry a transient). Real sound first: if
  the footage has a real sound (water pouring, soil crumbling, leaves), keep it under the VO at −18 dB.
- Phone audio cleanup is on by default (high-pass 80 Hz, FFT denoise, gentle compression).
- Master: −14 LUFS integrated, −1.5 dBTP (two-pass loudnorm in render.py).

## 9. Colour grading
Natural, warm, true-to-plant. Greens must stay believable; skin natural. Presets in render.py:
`natural` (default), `garden-warm` (sunny terrace), `morning-soft` (dawn, dew), `dusk` (sunset bloom),
`night-moody` (night-blooming subjects), `macro-pop` (close-ups, +sat +sharpen), `archive-bw` (history,
old beliefs). One base grade per video; use a second only for a story reason (night/archive).
Never push saturation so leaves turn neon or flowers lose their real hue: botany depends on true colour.

## 10. Retention techniques
- 0–1 s: subject on screen + first word spoken. 1–3 s: hook complete. 3–8 s: first partial answer + a
  new question.
- Open loops: name the twist early ("and the strangest part is its smell…") and pay it off late.
- New information every 3–5 s; new visual event every 1–2 s.
- Pattern interrupt at ~60 % (dark card, PLOT TWIST, change of grade/scale).
- Make it personal: tie each fact to the viewer's life (school, kitchen, monsoon, winter smell, balcony).
- CTA stack (7, 9): **answerable question → share-with-specific-friend → follow**. ≤ 6 s in total.

## 11. Export & QC standards
- 1080×1920, 30 fps (keep 24/25 if all sources are), H.264 high, CRF 18, yuv420p, AAC 192 kbps 48 kHz,
  `+faststart`. 15–90 s; sweet spot 30–60 s for teaching reels.
- `qc.py` must pass: 9:16, h264, −14 ± 1 LUFS, TP ≤ −1, no black frames. Then look at `sheet.jpg` and
  `cuts.jpg`: text inside safe zone, no caption over an inset, no face covered by a headline, no wrong-plant
  footage, every on-screen science term spelled right.
- Watch for: captions hiding behind a card (they skip cards on purpose), audio pops (30 ms fades are
  automatic), headline overlapping a bright sky (use the scrim, default on), text over the subject.
