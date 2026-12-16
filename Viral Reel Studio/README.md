# Viral Reel Studio

An automated AI-powered video editing and reel generation engine for Google Antigravity.

## Workspace Layout

- **`Raw Footage/`**: Drop your video clips, screen recordings, B-roll, or background audio/music here.
- **`Style Reference/`**: Drop 2–3 sample reels whose typography, pacing, color palette, or animation style you want the agent to replicate.
- **`Export/`**: Finished, 9:16 vertical reels (1080x1920) rendered with word-timed animated captions, voiceover, and motion graphics.
- **`Assets/`**: Reusable sound effects, fonts, watermarks, and overlay templates.

## Pipeline Components

1. **Edge TTS (`edge-tts`)**: High quality, zero-cost neural voiceovers.
2. **Whisper (`faster-whisper`)**: Automatic speech recognition with word-level timestamps.
3. **FFmpeg (`static-ffmpeg`)**: Video cutting, 9:16 vertical framing, audio ducking, and track compositing.
4. **Reel Studio Engine (`reel_engine.py`)**: The orchestrator script called by Antigravity to build and export reels.
