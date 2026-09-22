"""
Image generation module for AI Storyteller & Video Machine.
Uses Pollinations.ai's free image generation endpoint (FLUX model under the hood) - no API key required.
Includes 3D Disney/Pixar animation styling optimized for kids rhymes and YouTube stories.
"""

import os
import random
import time
import urllib.parse
import requests

BASE_URL = "https://image.pollinations.ai/prompt/"

# Consistent styling keywords for high-engagement YouTube Kids videos
STYLE_PRESETS = {
    "pixar_3d": "3D Disney Pixar animation style, cute cartoon character, vibrant colors, expressive friendly face, cinematic volumetric lighting, raytracing, highly detailed, 8k render, masterpiece",
    "anime_story": "Makoto Shinkai studio ghibli anime style, lush scenery, warm daylight, high detail, colorful whimsical",
    "storybook": "charming children's storybook illustration, whimsical watercolor and pencil, bright cheerful palette",
    "cinematic": "cinematic movie scene, dynamic angle, rich atmosphere, unreal engine 5 render, photorealistic lighting"
}


def build_styled_prompt(prompt: str, style: str = "pixar_3d") -> str:
    """Combine user/LLM visual prompt with professional animation style tags."""
    style_suffix = STYLE_PRESETS.get(style, STYLE_PRESETS["pixar_3d"])
    return f"{prompt}, {style_suffix}"


def generate_scene_image(
    prompt: str,
    width: int = 1280,
    height: int = 720,
    style: str = "pixar_3d",
    timeout: int = 40,
    max_retries: int = 2
) -> bytes:
    """
    Generate an image from a text prompt and return the raw image bytes.
    Suitable for st.image().
    """
    styled_prompt = build_styled_prompt(prompt, style=style)
    encoded_prompt = urllib.parse.quote(styled_prompt)
    seed = random.randint(0, 999999)
    url = f"{BASE_URL}{encoded_prompt}?width={width}&height={height}&seed={seed}&nologo=true"

    last_error = None
    for attempt in range(max_retries + 1):
        try:
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()

            content_type = response.headers.get("Content-Type", "")
            if not content_type.startswith("image/"):
                raise ValueError(f"Expected an image response, got Content-Type: {content_type}")

            return response.content
        except Exception as e:
            last_error = e
            time.sleep(1)

    raise RuntimeError(f"Failed to generate image after {max_retries + 1} attempts: {last_error}")


def generate_scene_image_file(
    prompt: str,
    output_path: str,
    width: int = 1280,
    height: int = 720,
    style: str = "pixar_3d",
    timeout: int = 40
) -> str:
    """
    Generate an image and save it directly to a local file.
    Returns the absolute path to the saved image.
    """
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    img_bytes = generate_scene_image(prompt, width=width, height=height, style=style, timeout=timeout)
    with open(output_path, "wb") as f:
        f.write(img_bytes)
    return output_path