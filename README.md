# Agri Alchemist: video production skill

Claude Code skill **AGRI_ALCHEMIST_VIDEO_PRODUCTION_MASTER** (`.claude/skills/agri-alchemist-video-production-master`).
It turns raw footage into Agri Alchemist reels in the house style learned from 9 reference reels.

- `SKILL.md`: the workflow Claude follows
- `references/`: reference analysis, style comparison, creative playbook, plan format, tool notes
- `scripts/`: inventory, transcribe, render, qc, analyze_ref, audio_profile
- `templates/`: brand.json, brief.md, example plans
- `reference-data/`: measured data (cuts, loudness, transcripts) of the 9 references; no video files

Requirements (installed by the cloud environment setup script): ffmpeg, faster-whisper, Pillow, numpy, librosa,
earshot; network access to huggingface.co for the speech model.

Usage: start a session, upload footage, and say e.g. "Make an Agri Alchemist reel from these clips about curry leaf".
