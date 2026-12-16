#!/usr/bin/env python3
"""
Visual-First Executive Career Reel for Utkarsh Seth (Polished Edition)
- Uses real campaign imagery from assets/campaigns/ and utkarsh_portrait.jpg
- Eliminates zoom/text wobble via 2x supersampled motion + static UI pill overlays
- Smooth xfade cross-dissolve transitions between scenes
- Modern 'Avenir Next' typography with zero-jitter color-only word highlighting
- Clean lower-third caption positioning (MarginV=480) below the framed visuals
"""

import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FFMPEG = "/Users/shona/Library/Python/3.9/bin/ffmpeg"
FFPROBE = "/Users/shona/Library/Python/3.9/bin/ffprobe"
AVENIR_FONT = "/System/Library/Fonts/Avenir Next.ttc"

WORKSPACE = Path("/Users/shona/Documents/antigravity/lucid-oppenheimer")
ASSETS_DIR = WORKSPACE / "assets"
CAMPAIGNS_DIR = ASSETS_DIR / "campaigns"
STUDIO_DIR = WORKSPACE / "Viral Reel Studio"
CACHE_DIR = STUDIO_DIR / ".cache"
EXPORT_DIR = STUDIO_DIR / "Export"

VOICE_AUDIO = CACHE_DIR / "utkarsh_voice_perfect.wav"
BGM_AUDIO = STUDIO_DIR / "Assets" / "cinematic_ambient_music.wav"

CACHE_DIR.mkdir(parents=True, exist_ok=True)
EXPORT_DIR.mkdir(parents=True, exist_ok=True)


def get_audio_duration(audio_path: Path) -> float:
    cmd = [
        FFPROBE, "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path)
    ]
    return float(subprocess.check_output(cmd).decode().strip())


def build_base_visual(img_path: Path, out_path: Path, full_bleed: bool = False):
    """
    Build crisp 1080x1920 base visual WITHOUT text pills
    so motion never jitters the typography.
    """
    W, H = 1080, 1920
    src = Image.open(img_path).convert("RGB")

    if full_bleed:
        scale = max(W / src.width, H / src.height)
        nw, nh = int(src.width * scale), int(src.height * scale)
        resized = src.resize((nw, nh), Image.Resampling.LANCZOS)
        left = (nw - W) // 2
        top = (nh - H) // 2
        canvas = resized.crop((left, top, left + W, top + H)).convert("RGBA")
    else:
        # Smooth blurred ambient backdrop
        scale_bg = max(W / src.width, H / src.height)
        bg_w, bg_h = int(src.width * scale_bg), int(src.height * scale_bg)
        bg = src.resize((bg_w, bg_h), Image.Resampling.BILINEAR)
        bg = bg.crop(((bg_w - W) // 2, (bg_h - H) // 2, (bg_w + W) // 2, (bg_h + H) // 2))
        bg = bg.filter(ImageFilter.GaussianBlur(radius=36))
        dark_overlay = Image.new("RGBA", (W, H), (6, 10, 18, 175))
        canvas = Image.alpha_composite(bg.convert("RGBA"), dark_overlay)

        # Crisp centered widescreen campaign shot (980px wide)
        target_w = 980
        target_h = int(src.height * (target_w / src.width))
        fg = src.resize((target_w, target_h), Image.Resampling.LANCZOS).convert("RGBA")

        mask = Image.new("L", (target_w, target_h), 0)
        mask_draw = ImageDraw.Draw(mask)
        mask_draw.rounded_rectangle([0, 0, target_w, target_h], radius=28, fill=255)

        # Positioned cleanly in upper-middle (y=420)
        y_pos = 420
        x_pos = (W - target_w) // 2
        border_draw = ImageDraw.Draw(canvas)
        border_draw.rounded_rectangle(
            [x_pos - 2, y_pos - 2, x_pos + target_w + 2, y_pos + target_h + 2],
            radius=30,
            outline=(255, 255, 255, 70),
            width=2,
        )
        canvas.paste(fg, (x_pos, y_pos), mask)

    # Smooth dark vignette at top & bottom for legibility
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(grad)
    for y in range(1150, H):
        alpha = int(215 * ((y - 1150) / (H - 1150)) ** 1.25)
        gdraw.line([(0, y), (W, y)], fill=(6, 9, 15, alpha))
    for y in range(0, 350):
        alpha = int(140 * (1.0 - y / 350) ** 1.5)
        gdraw.line([(0, y), (W, y)], fill=(6, 9, 15, alpha))
    canvas = Image.alpha_composite(canvas, grad)

    canvas.convert("RGB").save(out_path, quality=95)


def build_pill_overlay(tag: str, out_path: Path):
    """Create a razor-sharp static 1080x1920 transparent PNG overlay for the top pill."""
    W, H = 1080, 1920
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if tag:
        draw = ImageDraw.Draw(overlay)
        pill_font = ImageFont.truetype(AVENIR_FONT, 26, index=2)  # Avenir Next Demi Bold
        tag_text = "  ".join(tag.upper().split("  "))
        tb = draw.textbbox((0, 0), tag_text, font=pill_font)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        px, py = W // 2, 260
        draw.rounded_rectangle(
            [px - tw // 2 - 30, py - 14, px + tw // 2 + 30, py + th + 18],
            radius=26,
            fill=(12, 18, 30, 220),
            outline=(255, 255, 255, 95),
            width=2,
        )
        draw.text((px - tw // 2, py), tag_text, font=pill_font, fill=(248, 250, 252, 250))
    overlay.save(out_path)


def format_ass_time(seconds: float) -> str:
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    centis = int(round((seconds - int(seconds)) * 100))
    if centis >= 100:
        secs += 1
        centis = 0
    return f"{hrs}:{mins:02d}:{secs:02d}.{centis:02d}"


def transcribe_and_clean(audio_path: Path):
    from faster_whisper import WhisperModel
    model = WhisperModel("base", device="cpu", compute_type="int8")
    prompt = (
        "13 years, 100 Crore budgets, and one obsession: turning culture into measurable growth. "
        "Vivo IPL, FIFA World Cup, Samsung at Cheil, Guinness World Records, Effie Awards, "
        "Neeraj Chopra at the Paris 2024 Olympics, Answer Engine Optimization, Utkarsh Seth."
    )
    segments, _ = model.transcribe(
        str(audio_path),
        initial_prompt=prompt,
        word_timestamps=True,
        condition_on_previous_text=False
    )

    corrections = {
        "optician": "obsession",
        "optician,": "obsession,",
        "budget": "budgets",
        "spudges": "budgets",
        "chale": "Cheil",
        "chale,": "Cheil,",
        "chele": "Cheil",
        "fe": "Effie",
        "needed": "Neeraj",
        "2020": "2024",
        "uttkarsh": "Utkarsh",
        "uttkars": "Utkarsh",
        "sait": "Seth",
        "sait,": "Seth,",
    }

    words = []
    for segment in segments:
        if segment.words:
            for w in segment.words:
                raw_w = w.word.strip()
                clean_w = corrections.get(raw_w.lower(), raw_w)
                words.append({"word": clean_w, "start": w.start, "end": w.end})
    return words


def generate_subtitles(words, output_ass: Path):
    """
    Zero-wobble subtitles:
    - Uses Avenir Next Bold
    - Constant 100% scale (no fscx/fscy scaling so words never jump horizontally)
    - Positioned at MarginV=480 (cleanly below framed visuals & above IG/LinkedIn UI)
    """
    ass_header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Avenir Next,44,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0.5,0,1,3.5,1.5,2,60,60,480,1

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
            w_end = max(target_word["end"], w_start + 0.25)

            line_parts = []
            for j, w in enumerate(chunk):
                raw = w["word"].upper()
                if j == active_idx:
                    # Pure color highlight (warm gold) with NO scale jump
                    line_parts.append(f"{{\\c&H0015CCFA&}}{raw}")
                else:
                    line_parts.append(f"{{\\c&H00FFFFFF&}}{raw}")

            events.append(
                f"Dialogue: 0,{format_ass_time(w_start)},{format_ass_time(w_end)},Default,,0,0,0,,{' '.join(line_parts)}"
            )

    output_ass.write_text(ass_header + "\n".join(events), encoding="utf-8")


def render_smooth_motion_clip(
    base_img: Path, pill_png: Path, out_video: Path, duration: float, motion: str = "push_in"
):
    """
    Fast sub-pixel scale+crop motion at 1080x1920 -> overlay static razor-sharp pill.
    Eliminates integer-pixel zoompan wobble and renders in ~2 seconds per clip!
    """
    if motion == "push_in":
        scale_expr = f"scale=w='1080*(1+0.06*(t/{duration:.3f}))':h=-1:eval=frame:flags=bicubic"
    else:
        scale_expr = f"scale=w='1080*(1.06-0.06*(t/{duration:.3f}))':h=-1:eval=frame:flags=bicubic"

    cmd = [
        FFMPEG, "-y",
        "-loop", "1", "-framerate", "30", "-t", f"{duration:.3f}", "-i", str(base_img),
        "-loop", "1", "-framerate", "30", "-t", f"{duration:.3f}", "-i", str(pill_png),
        "-filter_complex",
        f"[0:v]{scale_expr},crop=1080:1920:(iw-1080)/2:(ih-1920)/2[bg];[bg][1:v]overlay=0:0:shortest=1[v]",
        "-map", "[v]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-t", f"{duration:.3f}",
        "-pix_fmt", "yuv420p",
        str(out_video)
    ]
    subprocess.run(cmd, check=True)


def main():
    duration = get_audio_duration(VOICE_AUDIO)
    print(f"⏱️ Mastered audio duration: {duration:.2f}s")

    words = transcribe_and_clean(VOICE_AUDIO)
    ass_file = CACHE_DIR / "polished_reel_subs.ass"
    generate_subtitles(words, ass_file)

    fade_dur = 0.45
    # Durations include overlap for smooth xfade transitions
    scenes = [
        (ASSETS_DIR / "utkarsh_portrait.jpg", "13+ YEARS  •  ₹100 CR+ BUDGETS", True, 13.0 + fade_dur, "push_in"),
        (CAMPAIGNS_DIR / "vivo_viewtube.jpg", "VIVO IPL  •  FIFA WORLD CUP", False, 6.5 + fade_dur, "push_out"),
        (CAMPAIGNS_DIR / "with_galaxy_mosaic.jpg", "SAMSUNG AT CHEIL", False, 6.0 + fade_dur, "push_in"),
        (CAMPAIGNS_DIR / "tvf_panchayat.jpg", "2x GUINNESS  •  EFFIE AWARDS", False, 4.5 + fade_dur, "push_out"),
        (CAMPAIGNS_DIR / "neeraj_olympics.jpg", "PARIS 2024  •  #INDIACHEERSNEERAJ", False, 6.0 + fade_dur, "push_in"),
        (CAMPAIGNS_DIR / "play_galaxy_esports.jpg", "AI SEARCH  •  AEO  •  STORYTELLING", False, 13.0 + fade_dur, "push_out"),
        (ASSETS_DIR / "utkarsh_portrait.jpg", "UTKARSH SETH", True, max(duration - 49.0, 5.0), "push_out"),
    ]

    clip_paths = []
    clip_durations = []
    for idx, (img_src, tag, bleed, dur, motion) in enumerate(scenes, start=1):
        base_img = CACHE_DIR / f"pol_base_{idx}.png"
        pill_png = CACHE_DIR / f"pol_pill_{idx}.png"
        clip_mp4 = CACHE_DIR / f"pol_clip_{idx}.mp4"
        print(f"🖼️  Building Scene {idx}: {tag} ({dur:.2f}s)...")
        build_base_visual(img_src, base_img, full_bleed=bleed)
        build_pill_overlay(tag, pill_png)
        render_smooth_motion_clip(base_img, pill_png, clip_mp4, dur, motion=motion)
        clip_paths.append(clip_mp4)
        clip_durations.append(dur)

    # Chain smooth xfade cross-dissolves across all 7 clips
    bg_xfade = CACHE_DIR / "polished_bg_xfade.mp4"
    inputs = []
    for p in clip_paths:
        inputs.extend(["-i", str(p)])

    filter_parts = []
    prev_label = "[0:v]"
    offset = 0.0
    for i in range(1, len(clip_paths)):
        offset += clip_durations[i - 1] - fade_dur
        out_label = f"[v{i}]" if i < len(clip_paths) - 1 else "[vout]"
        filter_parts.append(
            f"{prev_label}[{i}:v]xfade=transition=fade:duration={fade_dur}:offset={offset:.3f}{out_label}"
        )
        prev_label = out_label

    print("✨ Applying smooth cross-dissolve transitions...")
    subprocess.run([
        FFMPEG, "-y",
        *inputs,
        "-filter_complex", ";".join(filter_parts),
        "-map", "[vout]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p",
        str(bg_xfade)
    ], check=True)

    final_output = EXPORT_DIR / "utkarsh_seth_career_reel_visual.mp4"
    print("🎬 Compositing final polished reel with Avenir Next captions & audio...")
    subprocess.run([
        FFMPEG, "-y",
        "-i", str(bg_xfade),
        "-i", str(VOICE_AUDIO),
        "-i", str(BGM_AUDIO),
        "-filter_complex",
        f"[0:v]subtitles='{ass_file}'[v];"
        f"[2:a]volume=0.18,afade=t=in:ss=0:d=2,afade=t=out:st={duration-3}:d=3[bgm];"
        f"[1:a][bgm]amix=inputs=2:duration=first:dropout_transition=2[a]",
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-c:a", "aac", "-b:a", "256k",
        "-t", f"{duration:.3f}",
        "-pix_fmt", "yuv420p",
        str(final_output)
    ], check=True)

    print(f"🎉 Polished Visual Campaign Reel ready: {final_output}")


if __name__ == "__main__":
    main()
