"""
Image generation module for AI Storyteller Machine.
Uses Pollinations.ai's free image generation endpoint - no API key required.
Docs: https://pollinations.ai/
"""

import random
import urllib.parse
import requests

BASE_URL = "https://image.pollinations.ai/prompt/"


def generate_scene_image(prompt: str, width: int = 768, height: int = 512, timeout: int = 30) -> bytes:
    """
    Generate an image from a text prompt and return the raw image bytes
    (ready for st.image()).

    Raises an exception if the service is unreachable, errors out, or
    doesn't return a real image.
    """
    styled_prompt = f"{prompt}, digital painting, cinematic lighting, highly detailed"
    encoded_prompt = urllib.parse.quote(styled_prompt)

    # Random seed so repeated prompts don't return a cached identical image
    seed = random.randint(0, 999999)
    url = f"{BASE_URL}{encoded_prompt}?width={width}&height={height}&seed={seed}&nologo=true"

    response = requests.get(url, timeout=timeout)
    response.raise_for_status()

    content_type = response.headers.get("Content-Type", "")
    if not content_type.startswith("image/"):
        raise ValueError(f"Expected an image response, got Content-Type: {content_type}")

    return response.content 