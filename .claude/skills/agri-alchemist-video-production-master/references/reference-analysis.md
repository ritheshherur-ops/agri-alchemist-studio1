# Reference analysis: the 9 supplied videos

Method (reproducible with `scripts/analyze_ref.py` + `scripts/audio_profile.py`):
ffprobe metadata; ffmpeg `scdet` scene cuts; one frame per second read as contact sheets; word-level
faster-whisper transcript; EBU R128 loudness; voice level vs. level in the gaps between words; transients.
All numbers below are measured. Limits: `scdet` misses changes that happen *inside* a designed card
(text appearing on the same background), so design-led reels have more visual beats than their cut count;
Whisper (small) Hindi output is phonetic Devanagari and missed the first 3.7 s of speech in Instagram6;
"bed level" is measured between words, so a swelling music bed reads louder than it sits under speech.

## Two families in the set

| Group | Videos | Creator / owner | Language | What it teaches |
|---|---|---|---|---|
| A. Plant-science explainers | Instagram6, 7, 9 | 6: unnamed creator (state flowers); 7 & 9: @aadil.chauhan__ | Hindi (Hinglish words on screen) | **The content model for Agri Alchemist**: one plant, one surprise, facts revealed in order, a question CTA |
| B. Agency talking-head reels | Instagram1, 3, 4, 5, VID_…767 | Barsol Media | English | Hooks, kinetic typography, studio look, B-roll metaphors, beat cuts |
| C. Minimal kinetic type | Instagram2 | divyansh.fx | English | Pure typography + cut-out icons on white; no footage |

Every one of the 9 is 9:16 (720×1280 or 1080×1920), 24–30 fps, and delivered at **−14 LUFS integrated**
(−13.8 to −14.8): the Instagram normalisation target. Speech runs **3.2–4.2 words/s** and covers **67–86 %**
of the runtime: there is almost no dead air in any of them.

---

## Instagram7: "Harsingar / Parijat: the sad tree" (74.1 s, @aadil.chauhan__)
**Story**: paradox hook → name → scientific name → *why sad?* → night bloom, 1-night lifespan, moth
pollinator → myth-buster (not a real jasmine) → "now the fun part": crocetin in the orange tube = the
colour chemical of saffron → used to dye silk → "What do you call it?" → "send to the friend who picked
these before school" → follow.
- **Hook (0–7 s)**: "Every morning a white carpet… but on the tree? ZERO!" A visual paradox stated in 2
  lines over a real-looking wide of fallen flowers, then the tree. Curiosity gap opens at 5 s, explained at 8 s.
- **Visual system**: field-guide paper (beige, faint fold grid, header strip `@handle · SPECIMEN 01 · FIG. 3`
  in monospace), cut-out botanical subjects centred, occasional full-bleed photographic scenes (night
  garden, sunset bloom, moth, misty dawn, saffron, silk dye vat). Dark charcoal variant for "WHY SO SAD?".
- **Typography**: condensed heavy caps (Anton/Bebas class), always two stacked lines top-left,
  **line 1 white or ink, line 2 orange (#E8601C-ish)**, ~11 % from the top; small monospace tags
  ("THOUSANDS OF FLOWERS", "LIFESPAN: 1 NIGHT", "CROCETIN (SAFFRON'S COLOUR)") as labels/stamps. No
  word-by-word subtitles: the headline *is* the caption.
- **Editing**: 16 hard scene changes, median shot 3.4 s, but the headline text changes every 1–2 s, so
  the *perceived* pace is ~1 beat/s. Builds inside a card (sprig appears → labels added → stamp) instead of cutting.
- **Science devices**: name → Latin binomial (*Nyctanthes arbor-tristis*) → literal meaning ("SAD TREE");
  timeline diagram (moon 6 PM → sun, "1 NIGHT ONLY"); A-vs-B comparison (night jasmine vs real jasmine ✓);
  equation layout (flower tube = crocus = saffron, chemical tag).
- **Audio**: Hindi VO, voice 8.8 dB above the between-word bed; soft music bed; 50 transients (pops/clicks
  on element entrances); tempo reading ≈123 BPM.
- **Retention**: paradox in 5 s; a new named fact every ~4 s; explicit "ab mazedaar baat" (now the fun
  part) pattern-interrupt at 45 s; an emotional, nostalgic share prompt (school-days memory).
- **Ending**: 3-part CTA: comment your local name → send to a friend (with a specific memory) → follow.
- **Caution**: much of the imagery is AI-generated illustration. For Agri Alchemist keep the *structure and
  typography*, replace the imagery with real footage and real specimen photos.

## Instagram9: "Saptaparni: the devil's tree" (71.4 s, @aadil.chauhan__)
Same design system as 7 (proves it is a repeatable series format), red accent (#C8302A-ish) instead of
orange because the topic is "devil / poison".
- **Hook**: sensory, seasonal, universal: "That winter night smell… where is it coming from?" Framed
  night-street photo taped on paper, a data-tag ("TIME: 8:00 PM · WINTER / SMELL: STRONG · HEAVY").
- **Structure**: question → not a perfume, ✓ a tree → "DEVIL'S TREE" (dark card) → name *Saptaparni*,
  etymology tape "SAPTA = 7 · PARNI = LEAVES" with the 7 leaves numbered → bloom calendar (Oct–Dec chips
  highlighted) → why "devil"? (old belief, village stories) → milky latex, TOXIC stamp, even cows won't
  eat it → **PLOT TWIST**: *Alstonia scholaris* = "of scholars": its wood made school slates and
  blackboards → the smell is **linalool** (C10H18O, same as lavender) → but for some people: headache,
  sneeze, allergy → "WHICH TEAM ARE YOU?" fragrance vs headache → send to that friend (mock chat) → follow.
- **Editing**: 12 hard cuts, median shot 4.8 s, but builds every ~1 s inside cards. The voice is
  continuous; visuals illustrate the exact noun being spoken.
- **Audio**: voice ≈ bed in the gaps (−0.3 dB): the music is brought up between sentences and tucked
  under speech.
- **Lesson**: one plant can carry 6 "wow" facts if each is *paid off visually* (diagram, chip, stamp,
  formula) and tied to the viewer's life (school slates, winter smell, headache).

## Instagram6: "State flowers of India" (43.1 s, Hindi creator)
- **Hook**: "India ka national flower to sabko pata hai, but do you know about the state flowers of
  INDIA?" Lotus glowing on a dark grey relief map of India → presenter in a warm home setting, rounded
  dark pill title card ("Do you know about / State flowers of INDIA") in front of her hands.
- **Structure**: list format: state highlighted on the map with a glowing cut-out of its flower + name in
  gradient glow type → cut to **real footage** of that flower (golden shower, Tanner's cassia,
  rhododendron, Brahma kamal held in hand, parijat at night, Dendrobium, Shirui lily on a hill) → next state.
  Ends back on the presenter: "Comment your state flower".
- **Typography**: yellow **serif** phrase subtitles (Hinglish, Roman script) centred mid-frame on the
  footage; flower names in large soft-glow sans on the map.
- **Editing**: fastest of group A: 30 cuts, median shot 2.0 s, colour-flash/blur transitions between map and
  footage, 10/30 cuts land on a transient (whoosh/hit).
- **Audio**: the music is *loud*: the bed is 6 dB above the voice level between words. Upbeat (~123–144 BPM).
- **Lesson**: real flower footage + a map gives geography and authenticity; list format with a "your state?"
  CTA invites comments. Weakness: loud bed competes with speech.

## Instagram1: "Nobody cares about your logo" (29.0 s, Barsol Media)
- Hook in 1.6 s with an intimate line ("I'ma hold your hand while I say this"), lean-in to camera.
- Kinetic words orbit/arc around the speaker (white + deep red serif/sans mix), RGB/colour-flash
  transition at 4 s, cash-rip graphic on "ten grand", face fragments collage, laptop insert, museum + Mona
  Lisa metaphor for "proof". 11 cuts, median 2.1 s. Voice 15 dB over bed: speech is king.
- Ends with a 4-s logo/contact end card on black.

## Instagram2: "The hype leads the hike" (26.7 s, divyansh.fx)
- No footage. White background, mustard (#C9A227) + black type, mixed weights (heavy sans + italic serif),
  cut-out people/icons with soft shadows, UI cards ("Build curiosity"), bullet list highlighting, circle
  ripple transitions. Median shot 4.1 s but text animates continuously. Voice 14.8 dB over bed.
- Lesson: for pure concepts (e.g. "why soil carbon matters") a clean typographic explainer can work, but it
  is the least "real" style: use only for short abstract segments.

## Instagram3: "Steal our edits" (34.3 s, Barsol Media)
- Contrarian hook in 0.9 s ("Steal our edits. Go ahead, it won't work."). Huge condensed red word
  ("WON'T") full-frame on black, photocopier metaphor ("copies"), silhouette cards ("EVERY HOOK", "ONE"),
  dark red studio, word arcs. 26 cuts, median 1.8 s: the fastest Barsol edit.
- Bed is loud between words (−2.4 dB vs voice): music drives energy, ducks under speech.
- Content lesson used in this skill: **"First it tells you what you believe, then why that's wrong. Write 10
  hooks before you film; use the one that makes you think twice."**

## Instagram4: "Quit two weeks too early" (30.6 s, Barsol Media)
- Story-anecdote structure: claim → "a client called me in month two" → numbers → month 1/2/3 ladder → rule
  (90 days) → analogy → CTA "Comment PLAN and I'll send you our 90-day plan" (keyword CTA).
- Visuals: calendar with crossed days, phone call graphic, white seamless "MONTH TWO / THREE" cards with
  the presenter cut out large + small, street walk with "90" in 3-D. Median shot 2.0 s. Voice 9 dB over bed.

## Instagram5: "Your next client has already judged you" (31.4 s, Barsol Media)
- Hook 0–3.4 s; B&W cinema audience in 3-D glasses for "judged"; presenter cut-outs on white sets (phone,
  desk, chair); circular timer "00:07" for "eight seconds"; cost-breakdown cards; red "for you / or
  against you" split. 19 cuts, median 2.0 s. CTA: "Click that link and message…".

## VID_20261214_230007_767: "$2 M listing, 40 photos" (46.3 s, Barsol Media, HEVC 1080×1920 original)
- The densest edit: 38 cuts, median 1.5 s, 9/38 cuts on a transient. Pattern: claim with a number
  ("$2,000,000", "40", "30 seconds") as giant type, then the *feeling* list ("the light in the morning, the
  walk from the kitchen to the terrace…") illustrated with real interiors in torn-paper frames, Polaroids,
  TV-wall, flags for cities. 34 % of between-word time is near-silent: pauses are left to breathe.
- Lesson for Agri Alchemist: **"photos show the space, film sells the feeling"**: show the *experience* of
  a garden (morning light on leaves, soil in hand, first sprout) not just the plant.
