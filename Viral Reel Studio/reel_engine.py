#!/usr/bin/env python3
"""
Viral Reel Studio - Automated Reel Engine for Google Antigravity
Orchestrates Edge-TTS, Faster-Whisper, and FFmpeg for automated 9:16 video production.
"""

import os
import sys
import json
import argparse
import asyncio
import subprocess
from pathlib import Path

# Add user Python bin to PATH for ffmpeg and edge-tts
os.environ["PATH"] = f"/Users/shona/Library/Python/3.9/bin:{os.environ.get('PATH', '')}"

STUDIO_ROOT = Path(__file__).resolve().parent
STYLE_CONFIG_FILE = STUDIO_ROOT / "style_config.json"
EXPORT_DIR = STUDIO_ROOT / "Export"
RAW_DIR = STUDIO_ROOT / "Raw Footage"
ASSETS_DIR = STUDIO_ROOT / "Assets"


def load_style():
    if STYLE_CONFIG_FILE.exists():
        with open(STYLE_CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "typography": {
            "font_name": "Arial",
            "font_size": 22,
            "primary_color": "&H00FFFFFF",
            "highlight_color": "&H0000FFFF",
            "outline_color": "&H00000000",
            "outline_width": 3,
            "margin_vertical": 380,
            "max_words_per_line": 3
        },
        "audio": {
            "default_voice": "en-US-ChristopherNeural",
            "ducking_db": -20
        }
    }


def find_ffmpeg():
    # Check PATH or static_ffmpeg location
    custom_path = Path("/Users/shona/Library/Python/3.9/bin/ffmpeg")
    if custom_path.exists():
        return str(custom_path)
    try:
        from static_ffmpeg import run
        paths = run.get_or_fetch_platform_executables_else_raise()
        return paths[0]
    except Exception:
        return "ffmpeg"


def generate_tts_sync(text: str, output_audio: Path, voice: str = "en-US-ChristopherNeural"):
    """Generate voiceover audio using edge-tts CLI."""
    print(f"🎙️  Synthesizing voiceover with {voice}...")
    cmd = [
        sys.executable, "-m", "edge_tts",
        "--voice", voice,
        "--text", text,
        "--write-media", str(output_audio)
    ]
    subprocess.run(cmd, check=True)
    print(f"✅ Voiceover saved: {output_audio}")


def transcribe_with_whisper(audio_path: Path):
    """Transcribe audio into word-level timestamps using faster-whisper."""
    print("📝 Transcribing audio with word-level timestamps...")
    try:
        from faster_whisper import WhisperModel
        # Use base model for fast, accurate alignment
        model = WhisperModel("base", device="cpu", compute_type="int8")
        segments, info = model.transcribe(str(audio_path), word_timestamps=True)
        
        words = []
        for segment in segments:
            if segment.words:
                for w in segment.words:
                    words.append({
                        "word": w.word.strip(),
                        "start": w.start,
                        "end": w.end
                    })
        print(f"✅ Transcribed {len(words)} words.")
        return words
    except Exception as e:
        print(f"⚠️ Faster-Whisper error: {e}. Falling back to basic timing...")
        return []


def format_ass_time(seconds: float) -> str:
    """Format float seconds to ASS timestamp (H:MM:SS.cs)."""
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    centis = int(round((seconds - int(seconds)) * 100))
    if centis == 100:
        secs += 1
        centis = 0
    return f"{hrs}:{mins:02d}:{secs:02d}.{centis:02d}"


def generate_ass_subtitles(words, output_ass: Path, style_cfg: dict):
    """Create stylized ASS karaoke subtitles (Hormozi / Viral Reel style)."""
    typo = style_cfg.get("typography", {})
    font_name = typo.get("font_name", "Arial")
    font_size = typo.get("font_size", 22)
    prim_col = typo.get("primary_color", "&H00FFFFFF")
    high_col = typo.get("highlight_color", "&H0000FFFF")
    outl_col = typo.get("outline_color", "&H00000000")
    outl_w = typo.get("outline_width", 3)
    margin_v = typo.get("margin_vertical", 380)
    max_words = typo.get("max_words_per_line", 3)

    ass_header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{font_name},{font_size},{prim_col},&H000000FF,{outl_col},&H80000000,-1,0,0,0,100,100,1,0,1,{outl_w},1,2,50,50,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    
    # Chunk words into small bursts (e.g., 2 to 3 words per frame)
    for i in range(0, len(words), max_words):
        chunk = words[i:i + max_words]
        if not chunk:
            continue
        chunk_start = chunk[0]["start"]
        chunk_end = chunk[-1]["end"]
        
        # Word highlight inside chunk
        for active_idx, target_word in enumerate(chunk):
            w_start = target_word["start"]
            w_end = target_word["end"]
            
            # Build line text with target highlighted in yellow
            line_parts = []
            for j, w in enumerate(chunk):
                raw = w["word"].upper()
                if j == active_idx:
                    # Highlight active word
                    line_parts.append(f"{{\\c{high_col}\\fscx110\\fscy110}}{raw}{{\\r}}")
                else:
                    line_parts.append(f"{{\\c{prim_col}}}{raw}")
            
            line_text = " ".join(line_parts)
            events.append(
                f"Dialogue: 0,{format_ass_time(w_start)},{format_ass_time(w_end)},Default,,0,0,0,,{line_text}"
            )

    output_ass.write_text(ass_header + "\n".join(events), encoding="utf-8")
    print(f"✅ Animated subtitles written: {output_ass}")


def render_reel(video_source: Path, audio_source: Path, ass_file: Path, output_file: Path, music_source: Path = None):
    """Compose video, voiceover, animated subtitles, and music using FFmpeg."""
    ffmpeg = find_ffmpeg()
    print("🎬 Rendering 9:16 vertical reel via FFmpeg...")

    # Determine audio duration
    ffprobe = str(Path(ffmpeg).parent / "ffprobe")
    probe_cmd = [
        ffprobe, "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(audio_source)
    ]
    try:
        dur_str = subprocess.check_output(probe_cmd).decode().strip()
        duration = float(dur_str)
    except Exception:
        duration = 30.0

    # Build filter complex
    # 1. Scale & Crop video to 1080x1920
    # 2. Burn in ASS subtitles
    # 3. Handle background audio if present
    vf_chain = f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,subtitles='{ass_file}'"

    cmd = [
        ffmpeg, "-y",
        "-stream_loop", "-1", "-i", str(video_source),
        "-i", str(audio_source),
    ]

    if music_source and music_source.exists():
        cmd.extend(["-stream_loop", "-1", "-i", str(music_source)])
        cmd.extend([
            "-filter_complex",
            f"[0:v]{vf_chain}[v];[2:a]volume=0.15[bgm];[1:a][bgm]amix=inputs=2:duration=first[a]",
            "-map", "[v]",
            "-map", "[a]"
        ])
    else:
        cmd.extend([
            "-vf", vf_chain,
            "-map", "0:v",
            "-map", "1:a"
        ])

    cmd.extend([
        "-t", str(duration),
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "22",
        "-c:a", "aac",
        "-b:a", "192k",
        "-pix_fmt", "yuv420p",
        str(output_file)
    ])

    print("🚀 Running render pipeline...")
    subprocess.run(cmd, check=True)
    print(f"🎉 Reel successfully exported to:\n👉 {output_file}")


def create_solid_or_gradient_video(duration: float, output_path: Path):
    """Create a sleek dark aesthetic vertical background video if none provided."""
    ffmpeg = find_ffmpeg()
    print("🎨 Generating sleek aesthetic 9:16 vertical background...")
    cmd = [
        ffmpeg, "-y",
        "-f", "lavfi",
        "-i", f"color=c=0x111625:s=1080x1920:d={duration}:r=30",
        "-vf", "drawbox=x=0:y=0:w=1080:h=1920:color=0x1c2438@0.3:t=fill",
        "-c:v", "libx264",
        "-t", str(duration),
        "-pix_fmt", "yuv420p",
        str(output_path)
    ]
    subprocess.run(cmd, check=True)
    return output_path


def main():
    parser = argparse.ArgumentParser(description="Viral Reel Studio Orchestrator")
    parser.add_argument("--text", type=str, help="Script text for voiceover generation")
    parser.add_argument("--audio", type=str, help="Path to pre-recorded speech audio")
    parser.add_argument("--video", type=str, help="Path to background video footage")
    parser.add_argument("--music", type=str, help="Path to background music")
    parser.add_argument("--name", type=str, default="viral_reel", help="Output file base name")
    parser.add_argument("--voice", type=str, default="en-US-ChristopherNeural", help="Edge TTS voice")

    args = parser.parse_args()
    style = load_style()

    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    temp_dir = STUDIO_ROOT / ".cache"
    temp_dir.mkdir(parents=True, exist_ok=True)

    # 1. Prepare Audio
    if args.audio:
        audio_path = Path(args.audio)
    elif args.text:
        audio_path = temp_dir / f"{args.name}_voice.mp3"
        generate_tts_sync(args.text, audio_path, voice=args.voice)
    else:
        print("❌ Error: Must provide either --text or --audio.")
        sys.exit(1)

    # 2. Transcribe for Word Timestamps
    words = transcribe_with_whisper(audio_path)
    if not words:
        # Fallback if whisper isn't available: estimate timing from word count
        words = []
        text_words = (args.text or "Viral Reel Production").split()
        dur = 3.0 / max(len(text_words), 1)
        for idx, w in enumerate(text_words):
            words.append({"word": w, "start": idx * dur, "end": (idx + 1) * dur})

    # 3. Create Subtitle ASS
    ass_path = temp_dir / f"{args.name}_captions.ass"
    generate_ass_subtitles(words, ass_path, style)

    # 4. Prepare Background Video
    if args.video and Path(args.video).exists():
        video_path = Path(args.video)
    else:
        # Generate backdrop matching audio length
        bg_path = temp_dir / f"{args.name}_bg.mp4"
        duration = words[-1]["end"] + 1.0 if words else 10.0
        video_path = create_solid_or_gradient_video(duration, bg_path)

    # 5. Composite Final Reel
    output_mp4 = EXPORT_DIR / f"{args.name}.mp4"
    music_path = Path(args.music) if args.music else None
    render_reel(video_path, audio_path, ass_path, output_mp4, music_path)


if __name__ == "__main__":
    main()
