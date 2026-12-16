# Viral Reel Studio - Quickstart & Usage Guide

## 1. Fast Generation via Antigravity
You can ask Antigravity at any time:
- *"Create a reel about [topic] with an energetic tech voice"*
- *"Take the video in Raw Footage/my_clip.mp4, add this voiceover and animated subtitles"*
- *"Analyze the sample in Style Reference and update the style sheet"*

---

## 2. Command Line Usage

From your terminal or inside Antigravity:

### A. Generate from text / script (Zero footage required):
```bash
./generate_reel.sh \
  --text "Your script goes here. Short, punchy, engaging lines work best for reels." \
  --name "my_first_reel"
```

### B. Generate using custom background footage:
```bash
./generate_reel.sh \
  --text "Watch how this works in real-time." \
  --video "Raw Footage/broll.mp4" \
  --name "tech_reel"
```

### C. Generate from your own pre-recorded voice audio:
```bash
./generate_reel.sh \
  --audio "Raw Footage/my_voiceover.mp3" \
  --video "Raw Footage/background.mp4" \
  --name "talking_head_reel"
```

### D. Include background music:
```bash
./generate_reel.sh \
  --text "Here is a secret tip for building AI workflows." \
  --music "Assets/chill_beat.mp3" \
  --name "music_reel"
```

---

## 3. Customizing Voices & Styles

### Change Voices:
Use `--voice` with any Microsoft Edge neural voice:
- `en-US-ChristopherNeural` (Authoritative, energetic male)
- `en-US-GuyNeural` (Casual, tech explainer)
- `en-US-AriaNeural` (Clear, professional female)
- `en-IN-PrabhatNeural` / `en-IN-NeerjaNeural` (Indian English)

### Change Style (Fonts, Colors & Positioning):
Edit [`style_config.json`](style_config.json):
- `highlight_color`: Subtitle word highlight color (hex in BGR format: `&H0000FFFF` = Bright Yellow, `&H0000FF00` = Neon Green, `&H000080FF` = Orange).
- `margin_vertical`: Height of subtitles from bottom (`380` is standard safe zone above Reel UI buttons).
- `max_words_per_line`: 2 to 4 words per display chunk for fast retention.
