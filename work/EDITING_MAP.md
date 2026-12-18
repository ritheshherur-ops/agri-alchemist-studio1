# Agri Alchemist: "How do climbers know where to grab?"
## Phase 1 analysis and editing map (paper-cut edition)

**Source:** one vertical talking-head take, 75.7 s, 720×1280, 30 fps, AAC stereo, outdoors in daylight (terrace garden,
red gate, white building, blue sky). Locked-off camera, speaker framed centre: face sits at 45–72 % of frame height, so
the sky and building (top 6–42 %) are the clean negative space for paper overlays. Hand gestures: small, bottom of frame
at ~3 s, ~66 s and ~71 s. Source loudness −20.5 LUFS, speech is continuous (no long dead air), language Hinglish.

**Transcript method:** faster-whisper, two passes with no voice-activity filter (the default filter dropped 60 s of
speech): `small` with English decoding (Roman Hinglish) and `medium` with Hindi decoding (Devanagari). They agree; the
Roman text below is my clean-up of both. Word times are ±0.1 s; every cut point was snapped to a measured silence
(10 ms RMS scan).

### Full transcript (source time)
| # | src time | Spoken (Hinglish) | Meaning | Science concept |
|---|---|---|---|---|
| P1 | 0.00–3.36 | Kabhi socha hai, climbers ko kaise maloom padta hai ki kahaan par grab karna hai? | Ever wondered how climbers know where to grab? | **HOOK**: support-finding in climbing plants |
| P2 | 3.56–5.72 | Bahut interesting process hai, let me explain you in simple terms. | Very interesting process, let me explain simply. | none (filler) |
| P3 | 5.86–9.14 | Dekhiye, climbers of course follow karte hain circumnutation process. | Climbers follow the circumnutation process. | **circumnutation** (term) |
| P4 | 9.28–11.72 | Yaani, plant ek circular motion mein grow hote hain, | i.e. the plant grows in a circular motion, | circumnutation (mechanism) |
| P5 | 12.02–13.72 | toh isse hum kehte hain circumnutation. | this is called circumnutation. | **definition** |
| P6 | 14.12–19.40 | Toh plant jab circular motion mein grow hote hain, toh plant ka koi na koi part ek object se touch hota hai. | While circling, some part of the plant touches an object. | contact with a support |
| P7 | 19.78–21.94 | Toh isse activate hote hain calcium signals. | This activates calcium signals. | **Ca²⁺ signalling** |
| P8 | 22.10–25.28 | Toh plant next phase mein enter hota hai, usse hum kehte hain mechanosensing. | The plant enters the next phase, called mechanosensing. | **mechanosensing** (term) |
| P9 | 25.58–27.94 | Yaani, plant ek object ko sense karta hai, | i.e. the plant senses the object, | definition |
| P10 | 27.94–30.98 | toh uske baad uske calcium channels on ho jaate hain. | then its calcium channels switch on. | **Ca²⁺ channels** open |
| P11 | 30.98–35.02 | Toh plant kya karta hai, uske tendrils ko wo object ki taraf turn kar deta hai. | The plant turns its tendrils toward the object. | **tendril** response |
| P12 | 35.18–39.64 | Jab tendrils object ko touch karte hain, wo tendrils ko object ki taraf spiral hona padta hai. | When tendrils touch it, they must spiral toward the object. | tendril coiling |
| P13 | 39.82–41.70 | Toh yahaan par aata hai differential growth. | Here comes differential growth. | **differential growth** (term) |
| P14 | 41.86–45.26 | Yaani, tendril ki ek taraf ke cells bahut kam elongate hote hain, | Cells on one side of the tendril elongate very little, | cell **elongation** (contact side) |
| P15 | 45.30–48.40 | aur tendril ki doosri taraf ki growth bahut zyada elongate hoti hai. | and the other side elongates a lot. | elongation (outer side) |
| P16 | 48.46–51.04 | Toh isse kya hota hai, tendril ek curve le leti hai, | So the tendril takes a curve, | curvature from unequal growth |
| P17 | 51.16–54.20 | yaani, wo circular motion mein wo object par cling karti hai. | i.e. it clings to the object in a circular motion. | coiling / clinging |
| P18 | 54.20–58.04 | Aur ye saara process ko hum bolte hain… thigmotropism. | This whole process we call… thigmotropism. | **THE REVEAL** (0.4 s natural pause before the word) |
| P19 | 58.18–61.92 | Yaani, plant ki movement aur direction ek object ki taraf se hoti hai, | i.e. the plant's movement and direction come from an object, | tropism = directional |
| P20 | 62.02–63.46 | yaani, touch reception ki taraf se. | i.e. from touch reception. | stimulus = touch |
| P21 | 63.58–66.06 | Yaani, plant jo bhi object ko touch karta hai, | Whatever object the plant touches, | |
| P22 | 66.18–67.70 | wahi disha mein plant grow hota hai. | it grows in that direction. | direction set by touch |
| P23 | 67.74–69.84 | Ye saare process ko hum bolte hain thigmotropism. | This process we call thigmotropism. | (exact repeat of P18) |
| P24 | 70.14–73.44 | Normally saare climbers ye thigmotropism ki process ko follow karte hain. | Normally all climbers follow thigmotropism. | **strongest closing statement** |
| P25 | 73.56–75.32 | Samajh aaya toh neeche comment mein bata dena. | If you understood, tell me in the comments. | CTA |

**Hook:** P1 (spoken at 0.0 s, a question with a concrete noun). **Most interesting science:** P14–P16, unequal cell
elongation bends the tendril. **Revelation:** P18, with the speaker's own pause before "thigmotropism".
**Ending:** P24 + P25.

### Science check (what the speaker says vs. what the animation adds)
| Claim as spoken | Verdict | Animation / annotation |
|---|---|---|
| Climbers circle while growing = circumnutation | Correct. Circumnutation is the slow circling (helical) movement of a growing shoot or tendril tip (Darwin, *The Movements and Habits of Climbing Plants*). It is how many climbers sweep space and find a support. | Etymology tape: *circum* = around, *nutare* = to nod. |
| Touch activates calcium signals | Correct. Touch causes a fast rise of Ca²⁺ in plant cells (Knight et al., 1991, *Nature*). | Ca²⁺ shown as a wave spreading from the contact point. |
| Next phase: mechanosensing, the plant senses the object, then calcium channels switch on | Correct, but the order is loose. In the cell, sensing the force *is* the opening of touch-sensitive (mechanosensitive) channels, which let Ca²⁺ in. The speaker's words are kept as spoken. | Diagram shows the correct causal order: stretch on the membrane → channel opens → Ca²⁺ flows in from outside the cell. |
| Tendril turns toward the object and spirals around it | Correct (tendril coiling). | Paper tendril bends and wraps a bamboo stake. |
| Differential growth: one side elongates little, the other a lot → curve | Correct (the textbook explanation). The speaker does not say which side is which, so the label adds it: the **contact side** grows less, the **outer side** grows more. | Two rows of paper cells; outer cells stretch, the band bends round the stake. Geometry is the real constraint: the outer row has to be longer by (band width × angle). |
| All of this = thigmotropism; direction comes from touch | Correct. Thigmotropism = growth or turning in response to touch; *thigma* (Greek) = touch, *tropos* = turning. | Definition card in textbook serif. |
| "Normally saare climbers" follow thigmotropism | "Normally" softens it. Strictly, it is true of tendril climbers and twiners; hook and root climbers rely on other means. | On screen: "MOST CLIMBERS", with three tendril climbers from an Indian kitchen garden: pea, cucumber, bitter gourd (all three climb with tendrils). |

No species is named in the voice, so no species is named in the mechanism diagrams. The generic vine has
cucurbit-like leaves and coiling tendrils.

### Cut list (source → output)
Every cut sits in a measured silence. 25 ms audio fades at every join.

| Keep (src) | Output | Why |
|---|---|---|
| 0.00–3.44 | 0.00–3.44 | Hook, starts on frame 1 |
| *3.44–5.76 cut* | | P2 is filler ("let me explain"); the hook goes straight into "Dekhiye…" |
| 5.76–9.53 | 3.44–7.21 | P3 + "Yaani" |
| *9.53–9.73 cut* | | 0.3 s pause after "Yaani", hidden under the paper cutaway |
| 9.73–11.86 | 7.21–9.34 | P4 |
| 11.98–13.86 | 9.34–11.22 | P5 (gap trimmed at a transition) |
| 14.04–16.36 | 11.22–13.54 | P6a |
| 16.46–19.52 | 13.54–16.60 | P6b (pause trimmed under the cutaway) |
| 19.72–25.84 | 16.60–22.72 | P7, P8 |
| *25.84–26.20 cut* | | 0.45 s pause after "Yaani", hidden by a punch-out |
| 26.20–67.56 | 22.72–64.08 | P9–P22 continuous |
| *67.56–70.06 cut* | | P23 repeats P18 word for word |
| 70.06–75.70 | 64.08–69.72 | P24, P25 |
| End card | 69.72–71.3 | Paper brand signature over the last frame |

Runtime: ~71 s (source 75.7 s). Every scientific statement is kept.

### Scene map (output time)
S = speaker on screen with paper overlays in the sky zone; F = full-screen paper cutaway, voice continues (J/L cuts).

| Out | Line | Frame | Visual | Technique | SFX |
|---|---|---|---|---|---|
| 0.0–3.4 | P1 hook | S 108→113 % push | A rolled paper tendril slides in from the right and unfurls toward a "?" tag; headline on paper strips: HOW DO CLIMBERS / KNOW WHERE TO GRAB? | slide, unfold, stop-motion | low impact at 0.0, slide, unfold |
| 3.4–7.2 | P3 | S 100 % | Headline strips slide out; a CIRCUMNUTATION label slides in on the word, with a handwritten note: "circum = around" | paper slide, pencil | slide, pencil |
| 7.2–9.3 | P4 | F | Paper sheet tears in: a vine tip pops up and sweeps a circle; a pencil traces the dotted path; top-view inset | tear, pop-up, stop-motion, parallax | tear, pop |
| 9.3–11.2 | P5 | S 110 % | Definition card: CIRCUMNUTATION, the slow circling movement of a growing shoot or tendril tip | card slide + tape | slide, tap |
| 11.2–16.6 | P6 | F | The circling tip meets a bamboo stake; a contact burst | layered parallax, pop-up stake | pop, click |
| 16.6–18.8 | P7 | F | Paper magnifier over the contact point opens a cell view: Ca²⁺ wave | magnifier, cutout assembly | whoosh, soft clicks |
| 18.8–22.7 | P8 | S 112 % | Definition card: MECHANOSENSING, sensing a mechanical force such as touch | unfold card | unfold |
| 22.7–24.5 | P9 | S 100 % | The card adds a tendril touching the stake with "sense" ripples | stop-motion | tap |
| 24.5–27.5 | P10 | F | Cell membrane: stretch opens a Ca²⁺ channel, ions flow in | peel, sliding pieces | click, pops |
| 27.5–31.6 | P11 | S 100 % | Sky-zone vine: tendril bends toward the stake; TENDRIL label | stop-motion, pencil arrow | pencil |
| 31.6–36.2 | P12 | S 110 % | Tendril touches and wraps (spiral built piece by piece) | cutout assembly | paper ticks |
| 36.2–38.3 | P13 | S 118 % | DIFFERENTIAL GROWTH label unfolds | unfold | impact |
| 38.3–47.6 | P14–16 | F | Two rows of cells: contact side short, outer side stretches, band bends around the stake | sliding, stretching, stop-motion | slides, unfold |
| 47.6–50.7 | P17 | S 100 % | Coiled tendril clings; spring coil | stop-motion | |
| 50.7–54.6 | P18 reveal | S 100→110 % push, cut to 120 % on the word | Music dips in the pause; cut-out letters assemble THIGMOTROPISM; magnifier sweep | cutout letter assembly | silence, then thump + paper pops |
| 54.6–59.9 | P19–20 | S 105 % | Textbook card: THIGMOTROPISM, thigma = touch · tropos = turning | card + highlighter | slide, pencil |
| 59.9–64.1 | P21–22 | F | Side by side: stake on the left → curls left; stake on the right → curls right | side-by-side comparison | slide ×2 |
| 64.1–67.5 | P24 | S 110 % | Pop-up trellis: pea · cucumber · bitter gourd tags; MOST CLIMBERS | pop-up, parallax | pop ×3 |
| 67.5–69.7 | P25 | S 100 % | "SAMAJH AAYA?" paper bubble + arrow down to comments | slide, pencil | tap |
| 69.7–71.3 | end | F | Paper brand signature: AGRI ALCHEMIST cut-out letters, Rithesh Herur in handwriting | cutout assembly | soft sting |

Captions: Hinglish (Roman script), 2–4 words, Montserrat bold, science words in mustard, sitting just under the chin
(y ≈ 76 %), above Instagram's bottom UI. On paper cutaways they switch to dark-green ink with no outline.
