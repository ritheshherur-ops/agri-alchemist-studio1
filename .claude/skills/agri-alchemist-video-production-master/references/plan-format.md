# plan.json: the edit decision list `render.py` executes

Paths are relative to the plan file. Times are seconds. Segments play in order.

```jsonc
{
  "output": "edit/final.mp4",
  "style": "field-guide",            // field-guide | real-tour | studio-kinetic | minimal-type (documentation for you)
  "size": [1080, 1920], "fps": 30,
  "grade": "natural",                // default grade for clip segments (see creative-playbook §9)
  "brand": "brand.json",             // optional; default templates/brand.json
  "voice_cleanup": true,             // high-pass + denoise + compression on the voice bus

  "voiceover": {                     // optional: a separate narration track laid from `offset`
    "src": "raw/vo.m4a", "offset": 0.0, "gain_db": 0,
    "words_json": "edit/transcripts/vo.json"   // for automatic captions in VO mode
  },
  "music":   {"src": "bed_warm.m4a", "gain_db": -22, "duck": true},   // names resolve in assets/sfx
  "sfx":     [{"src": "thump.m4a", "at": 12.4, "gain_db": -12}],     // absolute output times
  "captions": {
    "mode": "on",                    // on | off
    "style": "clean",                // clean (Montserrat) | bold (Anton caps) | serif (Instrument Serif)
    "y": 0.68, "max_words": 4,
    "keywords": ["nitrogen", "roots"],   // drawn in accent colour
    "on_cards": false,               // default: captions hide on cards (headline is the caption)
    "lines": [{"start": 0.1, "end": 2.2, "text": "Socho, subah subah..."}]   // manual, output time; overrides words
  },

  "segments": [
    { "type": "clip",                // real footage, cropped to cover 9:16
      "src": "raw/IMG_0412.MOV", "in": 3.20, "out": 6.05,
      "audio": "keep",               // keep | mute  (mute when a voiceover carries the sound)
      "words_json": "edit/transcripts/IMG_0412.json",   // for auto captions from this clip's speech
      "speed": 1.0,                  // 0.5-0.8 slow motion, 1.5-2 fast; audio is time-stretched when kept
      "zoom": 1.0, "push": 0.08,     // static zoom; extra zoom reached by the end (slow push-in)
      "focus_x": 0.5, "focus_y": 0.45,   // where the zoom/crop centres (0-1)
      "grade": "macro-pop",          // override
      "headline": ["Every morning", "A white carpet"],
      "headline_colors": ["#F7F3EA", "#C8302A"],   // optional override per line
      "headline_y": 0.11, "headline_delays": [0.0, 0.35],
      "scrim": true,                 // top gradient behind the headline (on by default for clips)
      "label": "Nyctanthes arbor-tristis", "label_style": "tape", "label_at": 0.6, "label_y": 0.74,
      "sfx": "whoosh.m4a", "sfx_at": 0.0, "sfx_gain_db": -14
    },
    { "type": "card",                // designed field-guide card
      "dur": 2.6, "bg": "paper",     // paper | dark
      "header": "SPECIMEN 01", "fig": 3,
      "media": "raw/specimen.jpg",   // optional photo or clip inset in a white frame (slow Ken Burns)
      "media_in": 1.0, "media_w": 0.74, "media_aspect": 1.25, "media_y": 0.30,
      "headline": ["Its name", "Harsingar"], "label": "Parijat · Shiuli", "sfx": "paper.m4a",
      "audio_src": "raw/IMG_0412.MOV", "audio_in": 5.62   // optional: speaker's voice continues under the card
    }
  ]
}
```

## Timing math
- Clip duration on the output = (out − in) / speed.
- Captions from transcripts: `output_t = (word_t − in) / speed + segment_start` (done for you).
- VO mode: make the sum of segment durations equal the VO length (± 0.1 s). Build the segment list by
  walking the VO transcript phrase by phrase and giving each phrase its picture: cut on the noun.
- Talking-head mode: `in` = first kept word start − 0.05 s, `out` = last kept word end + 0.08 s, never
  inside a word (video-use hard rules 6–7).

## Fast iteration
`render.py plan.json --preview` renders 720×1280 with a fast preset. Final: drop `--preview`.
`--keep` keeps the temp folder (captions.ass, every segment) for debugging.
