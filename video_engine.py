"""
Video Assembly Engine for AI Storyteller Machine
Uses MoviePy to combine images, natural voiceover, Ken Burns animation (pan/zoom),
subtitles, and audio into an upload-ready MP4 video for YouTube / Shorts.
"""

import os
import shutil
import tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy import (
    ImageClip,
    AudioFileClip,
    CompositeVideoClip,
    concatenate_videoclips,
    CompositeAudioClip
)
from moviepy.video.fx import Resize


def get_hindi_font(font_size: int = 36):
    """Find and return an available font that supports Hindi Devanagari script."""
    font_candidates = [
        "C:/Windows/Fonts/NirmalaB.ttf",
        "C:/Windows/Fonts/Nirmala.ttf",
        "C:/Windows/Fonts/mangal.ttf",
        "C:/Windows/Fonts/mangalb.ttf",
        "C:/Windows/Fonts/arial.ttf"
    ]
    for path in font_candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, font_size)
            except Exception:
                continue
    return ImageFont.load_default()


def create_subtitle_overlay(text: str, width: int = 1280, height: int = 720, font_size: int = 36) -> np.ndarray:
    """
    Render clean, readable Hindi subtitle banner with rounded pill background.
    Returns RGBA numpy array suitable for MoviePy ImageClip.
    """
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    if not text:
        return np.array(img)

    draw = ImageDraw.Draw(img)
    font = get_hindi_font(font_size)

    # Word wrap if subtitle is long
    max_text_width = int(width * 0.85)
    words = text.split(" ")
    lines = []
    current_line = []

    for word in words:
        test_line = " ".join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        if bbox[2] - bbox[0] > max_text_width and current_line:
            lines.append(" ".join(current_line))
            current_line = [word]
        else:
            current_line.append(word)
    if current_line:
        lines.append(" ".join(current_line))

    rendered_text = "\n".join(lines)
    bbox = draw.textbbox((0, 0), rendered_text, font=font, spacing=8)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    # Pill coordinates (near the bottom)
    pad_x = 24
    pad_y = 12
    margin_bottom = int(height * 0.10)

    rect_x0 = (width - text_w) // 2 - pad_x
    rect_y0 = height - margin_bottom - text_h - pad_y
    rect_x1 = rect_x0 + text_w + 2 * pad_x
    rect_y1 = rect_y0 + text_h + 2 * pad_y

    # Draw dark translucent pill
    draw.rounded_rectangle(
        [rect_x0, rect_y0, rect_x1, rect_y1],
        radius=18,
        fill=(0, 0, 0, 190)
    )

    # Draw vibrant yellow/gold text with subtle drop shadow
    text_x = (width - text_w) // 2
    text_y = rect_y0 + pad_y

    # Black outline/shadow for readability
    for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1), (0, 2)]:
        draw.text((text_x + dx, text_y + dy), rendered_text, font=font, fill=(0, 0, 0, 240), spacing=8, align="center")

    draw.text((text_x, text_y), rendered_text, font=font, fill=(255, 235, 59, 255), spacing=8, align="center")

    return np.array(img)


def build_scene_clip(
    image_path: str,
    audio_path: str,
    caption: str = "",
    width: int = 1280,
    height: int = 720,
    zoom_in: bool = True,
    fps: int = 24
):
    """
    Build a single animated scene clip with Ken Burns motion, audio, and subtitle overlay.
    """
    # 1. Load Audio and determine scene duration
    audio = AudioFileClip(audio_path)
    # Add a small padding (0.25s) so speech doesn't cut off abruptly
    duration = max(1.5, audio.duration + 0.25)

    # 2. Resize and prepare source image
    with Image.open(image_path) as pil_img:
        # Scale to cover the frame
        pil_resized = pil_img.convert("RGB").resize((width, height), Image.Resampling.LANCZOS)
        img_np = np.array(pil_resized)

    base_clip = ImageClip(img_np).with_duration(duration).with_fps(fps)

    # 3. Ken Burns Effect (Gentle dynamic zoom)
    zoom_speed = 0.03  # 3% zoom per second
    if zoom_in:
        zoom_fn = lambda t: 1.0 + (zoom_speed * t)
    else:
        zoom_fn = lambda t: max(1.0, 1.0 + (zoom_speed * (duration - t)))

    zoomed_clip = base_clip.with_effects([Resize(zoom_fn)]).with_position(("center", "center"))

    # 4. Create subtitle overlay if provided
    layers = [zoomed_clip]
    if caption:
        sub_np = create_subtitle_overlay(caption, width=width, height=height)
        sub_clip = ImageClip(sub_np).with_duration(duration).with_fps(fps)
        layers.append(sub_clip)

    scene_composite = CompositeVideoClip(layers, size=(width, height)).with_duration(duration).with_fps(fps)
    scene_with_audio = scene_composite.with_audio(audio)

    return scene_with_audio, audio


def render_video_from_scenes(
    scenes_data: list,
    output_path: str,
    width: int = 1280,
    height: int = 720,
    fps: int = 24,
    bgm_path: str = None,
    progress_callback = None
) -> str:
    """
    Assembles multiple scenes into a unified MP4 video.

    Args:
        scenes_data: List of dicts, each with:
            - 'image_path': Path to the scene image
            - 'audio_path': Path to the scene speech audio
            - 'caption': Optional text caption / subtitle
        output_path: Target .mp4 file path
        width, height: Resolution (1280x720 for 16:9, 720x1280 for 9:16)
        fps: Frames per second (default 24)
        bgm_path: Optional path to background music
        progress_callback: Optional callable for logging progress
    
    Returns:
        Absolute path to the final rendered video.
    """
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    clips = []
    audio_clips = []
    try:
        total_scenes = len(scenes_data)
        for i, scene in enumerate(scenes_data):
            if progress_callback:
                progress_callback(f"Animating scene {i+1} of {total_scenes}...")

            # Alternate zoom in and zoom out between scenes
            zoom_in = (i % 2 == 0)
            clip, audio = build_scene_clip(
                image_path=scene["image_path"],
                audio_path=scene["audio_path"],
                caption=scene.get("caption", ""),
                width=width,
                height=height,
                zoom_in=zoom_in,
                fps=fps
            )
            clips.append(clip)
            audio_clips.append(audio)

        if progress_callback:
            progress_callback("Concatenating scenes and encoding video...")

        final_video = concatenate_videoclips(clips, method="compose")

        # Mix background music if provided
        if bgm_path and os.path.exists(bgm_path):
            try:
                bgm = AudioFileClip(bgm_path)
                # Loop or trim BGM to match final duration
                bgm = bgm.subclipped(0, min(bgm.duration, final_video.duration))
                bgm = bgm.with_volume_scaled(0.10)  # Low background volume
                mixed_audio = CompositeAudioClip([final_video.audio, bgm])
                final_video = final_video.with_audio(mixed_audio)
            except Exception:
                pass  # Fall back to voiceover only

        # Render final MP4
        final_video.write_videofile(
            output_path,
            fps=fps,
            codec="libx264",
            audio_codec="aac",
            preset="medium",
            threads=4,
            logger=None
        )

        return os.path.abspath(output_path)

    finally:
        # Clean up moviepy clips to release file handles
        for c in clips:
            try:
                c.close()
            except Exception:
                pass
        for a in audio_clips:
            try:
                a.close()
            except Exception:
                pass
