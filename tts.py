"""
Text-to-Speech module for AI Storyteller Machine.
Powered by Edge-TTS (Microsoft Neural Voices) - Free, high-fidelity, and natural sounding.
Ideal for Hindi nursery rhymes, kids stories, and YouTube video narration.
"""

import asyncio
import io
import os
import tempfile
import edge_tts

# Default natural voices
VOICES = {
    "hi_female": "hi-IN-SwaraNeural",    # Lively Hindi Female (Great for rhymes & kids stories)
    "hi_male": "hi-IN-MadhurNeural",      # Warm Hindi Male narrator
    "en_female": "en-US-AvaNeural",       # Expressive English Female
    "en_male": "en-US-GuyNeural",         # Friendly English Male
}

DEFAULT_VOICE = VOICES["hi_female"]


async def _generate_audio_bytes(text: str, voice: str = DEFAULT_VOICE, rate: str = "+0%", pitch: str = "+0Hz") -> bytes:
    """Internal helper to stream TTS audio to in-memory bytes."""
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
    buffer = bytearray()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            buffer.extend(chunk["data"])
    return bytes(buffer)


async def _save_audio_to_file(text: str, output_path: str, voice: str = DEFAULT_VOICE, rate: str = "+0%", pitch: str = "+0Hz") -> str:
    """Internal helper to save TTS audio directly to file."""
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
    await communicate.save(output_path)
    return output_path


def narrate(text: str, lang: str = "hi", voice: str = None, rate: str = "+0%") -> bytes:
    """
    Convert text to natural speech and return MP3 bytes.
    Compatible with Streamlit's st.audio() or writing to disk.
    
    Args:
        text: Text to narrate (Hindi or English).
        lang: Language hint ('hi' or 'en').
        voice: Specific Edge-TTS voice name (e.g. 'hi-IN-SwaraNeural').
        rate: Speed modifier (e.g. '+5%', '+10%').
    """
    if not voice:
        voice = VOICES["hi_female"] if lang.startswith("hi") else VOICES["en_female"]

    try:
        # Run asynchronous coroutine in synchronous context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            return loop.run_until_complete(_generate_audio_bytes(text, voice=voice, rate=rate))
        finally:
            loop.close()
    except Exception as e:
        # Fallback if any event loop conflict occurs
        return asyncio.run(_generate_audio_bytes(text, voice=voice, rate=rate))


def narrate_to_file(text: str, output_path: str, voice: str = DEFAULT_VOICE, rate: str = "+0%", pitch: str = "+0Hz") -> str:
    """
    Synthesize speech directly to an MP3 file on disk.
    Returns the absolute path to the generated audio file.
    """
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            return loop.run_until_complete(_save_audio_to_file(text, output_path, voice=voice, rate=rate, pitch=pitch))
        finally:
            loop.close()
    except Exception:
        return asyncio.run(_save_audio_to_file(text, output_path, voice=voice, rate=rate, pitch=pitch))
