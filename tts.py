"""
Text-to-Speech module for AI Storyteller Machine.
Uses gTTS (Google Text-to-Speech) - free, no API key required.
"""

import io
from gtts import gTTS


def narrate(text: str, lang: str = "en") -> bytes:
    """
    Convert text to speech and return audio as MP3 bytes,
    ready to hand to st.audio() or write to a file.
    """
    # gTTS has practical limits on very long text, so keep passages short
    # (the app already sends one passage at a time, ~100-200 words).
    tts = gTTS(text=text, lang=lang, slow=False)
    buffer = io.BytesIO()
    tts.write_to_fp(buffer)
    buffer.seek(0)
    return buffer.read()
