#!/usr/bin/env python3
"""
Full-Fledged Cinematic Motion Reel Generator for Utkarsh Seth
- 100% Local (₹0, zero cloud/API costs, zero Google Flow credits)
- Dynamic Ken-Burns camera movement (3D zooms, tilts, pans) on all scenes
- Studio-grade vocal noise reduction and mastered voice track (with clean Neeraj Chopra fix)
- Cinematic ambient synth soundtrack ducked under speech
- Synchronized glowing yellow karaoke subtitles
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FFMPEG = "/Users/shona/Library/Python/3.9/bin/ffmpeg"
FFPROBE = "/Users/shona/Library/Python/3.9/bin/ffprobe"
FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_BLACK = "/System/Library/Fonts/Supplemental/Arial Black.ttf"

ROOT_DIR = Path("/Users/shona/Documents/antigravity/lucid-oppenheimer/Viral Reel Studio")
RAW_AUDIO = ROOT_DIR / ".cache" / "utkarsh_voice_perfect.wav"
BGM_AUDIO = ROOT_DIR / "Assets" / "cinematic_ambient_music.wav"
CACHE_DIR = ROOT_DIR / ".cache"
EXPORT_DIR = ROOT_DIR / "Export"

CACHE_DIR.mkdir(parents=True, exist_ok=True)
EXPORT_DIR.mkdir(parents=True, exist_ok=True)


def get_audio_duration(audio_path: Path) -> float:
    cmd = [
        FFPROBE, "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path)
    ]
    return float(subprocess.check_output(cmd).decode().strip())


def render_card_image(title: str, subtitle: str, highlight: str, tag: str, badge: str, out_path: Path, accent_rgb=(56, 189, 248)):
    """Render high-res 1080x1920 graphic card with custom lighting accents."""
    W, H = 1080, 1920
    im = Image.new("RGBA", (W, H), (8, 12, 20, 255))
    draw = ImageDraw.Draw(im)

    # Ambient radial glow matching the accent color
    ar, ag, ab = accent_rgb
    for r in range(540, 0, -20):
        alpha = int(32 * (1.0 - r / 540))
        draw.ellipse([W//2 - r, 740 - r, W//2 + r, 740 + r], fill=(ar//3, ag//3, ab//3, alpha))

    # Top Tag Pill
    pill_font = ImageFont.truetype(FONT_BOLD, 26)
    tag_text = tag.upper()
    tb = draw.textbbox((0, 0), tag_text, font=pill_font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    px, py = W//2, 310
    draw.rounded_rectangle([px - tw//2 - 24, py - 12, px + tw//2 + 24, py + th + 12], radius=18, fill=(20, 30, 48, 240), outline=(ar, ag, ab, 200), width=2)
    draw.text((px - tw//2, py), tag_text, font=pill_font, fill=(ar, ag, ab, 255))

    # Big Headline Metric
    hero_font = ImageFont.truetype(FONT_BLACK, 84)
    hb = draw.textbbox((0, 0), highlight, font=hero_font)
    hw, hh = hb[2] - hb[0], hb[3] - hb[1]
    draw.text((W//2 - hw//2, 420), highlight, font=hero_font, fill=(255, 255, 255, 255))

    # Title
    title_font = ImageFont.truetype(FONT_BOLD, 46)
    tb2 = draw.textbbox((0, 0), title, font=title_font)
    tw2, th2 = tb2[2] - tb2[0], tb2[3] - tb2[1]
    draw.text((W//2 - tw2//2, 550), title, font=title_font, fill=(250, 204, 21, 255))

    # Badge Pill
    if badge:
        badge_font = ImageFont.truetype(FONT_BOLD, 28)
        bb = draw.textbbox((0, 0), badge, font=badge_font)
        bw, bh = bb[2] - bb[0], bb[3] - bb[1]
        draw.rounded_rectangle([W//2 - bw//2 - 26, 650, W//2 + bw//2 + 26, 650 + bh + 22], radius=14, fill=(15, 23, 42, 230), outline=(148, 163, 184, 120), width=2)
        draw.text((W//2 - bw//2, 661), badge, font=badge_font, fill=(241, 245, 249, 255))

    # Subtitle context
    sub_font = ImageFont.truetype(FONT_BOLD, 32)
    sb = draw.textbbox((0, 0), subtitle, font=sub_font)
    sw, sh = sb[2] - sb[0], sb[3] - sb[1]
    draw.text((W//2 - sw//2, 760), subtitle, font=sub_font, fill=(148, 163, 184, 255))

    # Bottom Branding
    bottom_font = ImageFont.truetype(FONT_BOLD, 24)
    foot_text = "UTKARSH SETH  •  EXECUTIVE GROWTH & MARKETING LEADERSHIP"
    fb = draw.textbbox((0, 0), foot_text, font=bottom_font)
    fw, fh = fb[2] - fb[0], fb[3] - fb[1]
    draw.text((W//2 - fw//2, 1780), foot_text, font=bottom_font, fill=(100, 116, 139, 200))

    im.convert("RGB").save(out_path)


def format_ass_time(seconds: float) -> str:
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    centis = int(round((seconds - int(seconds)) * 100))
    if centis >= 100:
        secs += 1
        centis = 0
    return f"{hrs}:{mins:02d}:{secs:02d}.{centis:02d}"


def generate_subtitles(words, output_ass: Path):
    ass_header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial Black,40,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,1,0,1,4,2,2,40,40,420,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    chunk_size = 3
    for i in range(0, len(words), chunk_size):
        chunk = words[i:i + chunk_size]
        if not chunk:
            continue
        for active_idx, target_word in enumerate(chunk):
            w_start = target_word["start"]
            w_end = target_word["end"]
            if w_end <= w_start:
                w_end = w_start + 0.35

            line_parts = []
            for j, w in enumerate(chunk):
                raw = w["word"].upper()
                if j == active_idx:
                    line_parts.append(f"{{\\c&H0015F4FF&\\fscx112\\fscy112}}{raw}{{\\r}}")
                else:
                    line_parts.append(f"{{\\c&H00FFFFFF&}}{raw}")

            line_text = " ".join(line_parts)
            events.append(
                f"Dialogue: 0,{format_ass_time(w_start)},{format_ass_time(w_end)},Default,,0,0,0,,{line_text}"
            )

    output_ass.write_text(ass_header + "\n".join(events), encoding="utf-8")


def render_scene_video(img_path: Path, out_video: Path, duration: float, motion_type: str = "push_in"):
    """Render a dynamic 1080x1920 Ken-Burns video clip from an image."""
    frames = int(duration * 30)
    if motion_type == "push_in":
        vf = f"zoompan=z='min(zoom+0.0006,1.08)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30"
    elif motion_type == "tilt_up":
        vf = f"zoompan=z='1.05':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)-((on/{frames})*60)':s=1080x1920:fps=30"
    elif motion_type == "push_out":
        vf = f"zoompan=z='max(1.08-(on*0.0006),1.0)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30"
    else:
        vf = f"zoompan=z='min(zoom+0.0005,1.06)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30"

    cmd = [
        FFMPEG, "-y",
        "-loop", "1", "-i", str(img_path),
        "-vf", vf,
        "-c:v", "libx264", "-preset", "ultrafast",
        "-t", str(duration),
        "-pix_fmt", "yuv420p",
        str(out_video)
    ]
    subprocess.run(cmd, check=True)


def main():
    print("🚀 Building Full-Fledged Cinematic Motion Reel...")
    duration = get_audio_duration(RAW_AUDIO)
    print(f"⏱️ Audio duration: {duration:.2f} seconds")

    # 1. Transcribe Clean Voice for Subtitle Alignment
    from faster_whisper import WhisperModel
    model = WhisperModel("base", device="cpu", compute_type="int8")
    prompt = "Utkarsh Seth, Cheil, Neeraj Chopra, Effie Awards, Vivo IPL, Paris 2024 Olympics, AEO, Answer Engine Optimization."
    segments, info = model.transcribe(
        str(RAW_AUDIO),
        initial_prompt=prompt,
        word_timestamps=True,
        condition_on_previous_text=False
    )

    words = []
    for segment in segments:
        if segment.words:
            for w in segment.words:
                raw_w = w.word.strip()
                words.append({
                    "word": raw_w,
                    "start": w.start,
                    "end": w.end
                })

    # Subtitles ASS
    ass_file = CACHE_DIR / "motion_subtitles.ass"
    generate_subtitles(words, ass_file)

    # 2. Render 5 Distinct High-Res Scene Visual Cards
    c1 = CACHE_DIR / "card_motion_1.png"
    c2 = CACHE_DIR / "card_motion_2.png"
    c3 = CACHE_DIR / "card_motion_3.png"
    c4 = CACHE_DIR / "card_motion_4.png"
    c5 = CACHE_DIR / "card_motion_5.png"

    render_card_image("TURNING CULTURE INTO GROWTH", "13+ Years of Marketing Engineering", "₹100 CR+ BUDGETS", "Executive Spotlight", "HIGH SCALE P&L IMPACT", c1, accent_rgb=(56, 189, 248))
    render_card_image("NATIONAL MARQUEE CAMPAIGNS", "Brand Custodian & Agency Social Lead", "CHEIL & VIVO", "Marquee Leadership", "VIVO IPL  •  FIFA WORLD CUP  •  SAMSUNG", c2, accent_rgb=(244, 63, 94))
    render_card_image("CULTURE-DEFINING MOMENTS", "Work That Captured The Nation", "EFFIE & GUINNESS", "Flagship Honours", "2x GUINNESS RECORDS  •  PARIS 2024 OLYMPICS", c3, accent_rgb=(250, 204, 21))
    render_card_image("ANSWER ENGINE OPTIMIZATION", "Algorithmic Discovery & AI Search", "AI-FIRST MARKETING", "Next-Gen IP", "AEO  •  REDDIT SEEDING  •  LLM DISCOVERY", c4, accent_rgb=(168, 85, 247))
    render_card_image("GROWTH LEADER & BUILDER", "Executive Marketing • Brand Strategy • Scaled Growth", "UTKARSH SETH", "Let's Create What's Next", "CONNECT AT LINKEDIN / IN / UTKARSHSETH1", c5, accent_rgb=(34, 197, 94))

    # 3. Generate Ken-Burns Motion Video Clips for Each Scene
    v1 = CACHE_DIR / "scene_motion_1.mp4"
    v2 = CACHE_DIR / "scene_motion_2.mp4"
    v3 = CACHE_DIR / "scene_motion_3.mp4"
    v4 = CACHE_DIR / "scene_motion_4.mp4"
    v5 = CACHE_DIR / "scene_motion_5.mp4"

    print("🎬 Rendering Scene 1 (Camera Push-in)...")
    render_scene_video(c1, v1, 13.0, motion_type="push_in")
    print("🎬 Rendering Scene 2 (Camera Tilt-up)...")
    render_scene_video(c2, v2, 12.0, motion_type="tilt_up")
    print("🎬 Rendering Scene 3 (Camera Push-out)...")
    render_scene_video(c3, v3, 11.0, motion_type="push_out")
    print("🎬 Rendering Scene 4 (Camera Tech-drift)...")
    render_scene_video(c4, v4, 12.0, motion_type="push_in")
    print("🎬 Rendering Scene 5 (Camera Focus Push-in)...")
    render_scene_video(c5, v5, 13.0, motion_type="push_in")

    # 4. Concatenate Motion Clips into Background Video
    concat_txt = CACHE_DIR / "motion_concat.txt"
    concat_txt.write_text(f"""file '{v1}'
file '{v2}'
file '{v3}'
file '{v4}'
file '{v5}'
""", encoding="utf-8")

    bg_motion_video = CACHE_DIR / "full_motion_bg.mp4"
    cmd_cat = [
        FFMPEG, "-y",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy",
        str(bg_motion_video)
    ]
    subprocess.run(cmd_cat, check=True)

    # 5. Final Composite (Motion Video + Voice Track + Ambient Soundtrack + Subtitles)
    final_reel = EXPORT_DIR / "utkarsh_seth_career_reel_cinematic_motion.mp4"
    print("🌟 Final compositing: Burning karaoke subtitles and mixing soundtrack...")

    cmd_final = [
        FFMPEG, "-y",
        "-i", str(bg_motion_video),
        "-i", str(RAW_AUDIO),
        "-i", str(BGM_AUDIO),
        "-filter_complex",
        f"[0:v]subtitles='{ass_file}'[v];"
        f"[2:a]volume=0.18,afade=t=in:ss=0:d=2,afade=t=out:st={duration-3}:d=3[bgm];"
        f"[1:a][bgm]amix=inputs=2:duration=first:dropout_transition=2[a]",
        "-map", "[v]",
        "-map", "[a]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-c:a", "aac", "-b:a", "256k",
        "-t", str(duration),
        "-pix_fmt", "yuv420p",
        str(final_reel)
    ]
    subprocess.run(cmd_final, check=True)
    print(f"\n🎉 FULL-FLEDGED CINEMATIC MOTION REEL READY!\n👉 {final_reel}")


if __name__ == "__main__":
    main()
