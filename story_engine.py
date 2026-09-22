"""
AI Storyteller & Video Script Engine
Supports 3 Modes:
1. 🌟 Pollinations AI (DEFAULT): 100% Free, NO API KEY, NO Sign-up required!
2. 💻 Ollama: 100% Local and Offline on your PC (No API Key).
3. ⚡ Groq Cloud: Ultra-fast Llama 3.3 (Optional, requires free Groq key).
"""

import json
import os
import re
import urllib.parse
import requests
from dotenv import load_dotenv

load_dotenv()


class StoryEngine:
    def __init__(self, provider: str = "pollinations", groq_api_key: str = None, ollama_model: str = "llama3.2"):
        """
        Initialize the StoryEngine.
        
        Args:
            provider: 'pollinations' (Keyless, 100% Free), 'ollama' (Local offline), or 'groq'.
            groq_api_key: Optional key if using Groq.
            ollama_model: Local Ollama model name (e.g. 'llama3.2', 'mistral').
        """
        self.provider = provider.lower()
        self.groq_api_key = groq_api_key or os.getenv("GROQ_API_KEY", "")
        self.ollama_model = ollama_model
        self.story_so_far = ""

        # Setup LangChain Groq if selected and key available
        self.groq_llm = None
        if self.provider == "groq" and self.groq_api_key:
            try:
                from langchain_groq import ChatGroq
                self.groq_llm = ChatGroq(
                    model="llama-3.3-70b-versatile",
                    temperature=0.8,
                    api_key=self.groq_api_key
                )
            except Exception:
                self.groq_llm = None

    # ---------- Low-level Prompt Execution ----------

    def _call_llm(self, prompt: str, json_mode: bool = False) -> str:
        """Dispatches prompt to the selected LLM provider without requiring API keys."""
        # 1. Groq (if explicitly chosen and configured)
        if self.provider == "groq" and self.groq_llm:
            try:
                response = self.groq_llm.invoke(prompt)
                return response.content.strip()
            except Exception as e:
                # Fallback to Pollinations keyless if Groq fails
                pass

        # 2. Ollama (if chosen for local offline generation)
        if self.provider == "ollama":
            try:
                resp = requests.post(
                    "http://localhost:11434/api/generate",
                    json={"model": self.ollama_model, "prompt": prompt, "stream": False},
                    timeout=60
                )
                if resp.status_code == 200:
                    return resp.json().get("response", "").strip()
            except Exception:
                pass  # Fall back to Pollinations

        # 3. Pollinations.ai (100% Free, Keyless Cloud Endpoint)
        endpoint = "https://text.pollinations.ai/"
        encoded = urllib.parse.quote(prompt)
        url = f"{endpoint}{encoded}"
        if json_mode:
            url += "?json=true"

        response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=35)
        response.raise_for_status()
        return response.text.strip()

    # ---------- Video Script Generation (Zero Key) ----------

    def generate_video_script(
        self,
        topic: str,
        style: str = "Kids Rhyme & Moral Story",
        num_scenes: int = 4,
        language: str = "Hindi"
    ) -> dict:
        """
        Generate a complete scene-by-scene script ready for image and voice generation.
        Returns a Python dictionary with 'title', 'character_description', and 'scenes'.
        Works 100% WITHOUT an API key using keyless Pollinations AI.
        """
        prompt = f"""
You are an expert YouTube Kids animation director and storyteller.
Write a fun, vivid children's video script with EXACTLY {num_scenes} scenes in strict JSON format.

Topic: {topic}
Style: {style}
Narration Language: {language}

You MUST return ONLY valid JSON matching this exact structure, with NO markdown code fences and NO extra text:
{{
  "title": "Short catchy title in Hindi",
  "scenes": [
    {{
      "scene_number": 1,
      "narration": "Affectionate Hindi narration or rhyme lines (1-2 sentences for kids)",
      "visual_prompt": "English prompt for 3D Pixar/Disney style animation, describing cute characters, actions, bright vibrant colors, lighting",
      "caption": "Short Hindi on-screen subtitle (3-6 words)"
    }}
  ]
}}
"""
        raw_response = self._call_llm(prompt, json_mode=True)

        # Clean any accidental markdown code fences
        clean_json = raw_response.strip()
        if clean_json.startswith("```"):
            clean_json = re.sub(r"^```(?:json)?\s*", "", clean_json)
            clean_json = re.sub(r"\s*```$", "", clean_json)
        clean_json = clean_json.strip()

        try:
            return json.loads(clean_json)
        except json.JSONDecodeError:
            # Extract JSON object with regex if trailing text was returned
            match = re.search(r"\{.*\}", clean_json, re.DOTALL)
            if match:
                return json.loads(match.group(0))
            raise ValueError(f"Could not parse script JSON. Raw text: {raw_response[:200]}")

    # ---------- Interactive Storyteller Methods (Zero Key) ----------

    def start_story(self, genre: str, tone: str, characters: str, premise: str) -> str:
        prompt = f"""
You are a masterful storyteller. Write the opening scene for a {genre} story with tone '{tone}'.
Main character(s): {characters}.
Setting/premise: {premise}.
Write vivid, immersive fiction (2 short paragraphs). End at a natural pause point, NOT a full resolution.
"""
        opening = self._call_llm(prompt)
        self.story_so_far = opening
        return opening

    def continue_story(self, choice: str) -> str:
        prompt = f"""
You are continuing an ongoing story. Keep tone and characters consistent.
Story so far:
{self.story_so_far}

The reader chose this direction: '{choice}'

Write 2 short paragraphs continuing the story based on that choice. End at a natural pause point.
"""
        next_part = self._call_llm(prompt)
        self.story_so_far += "\n\n" + next_part
        return next_part

    def get_choices(self) -> list[str]:
        prompt = f"""
Story so far:
{self.story_so_far}

Give EXACTLY 3 distinct, interesting directions the story could go next.
Format: Return one short choice per line (under 12 words), no numbers, no bullets.
"""
        raw = self._call_llm(prompt)
        lines = [line.strip("-• 1234567890.)").strip() for line in raw.split("\n") if line.strip()]
        return lines[:3] if lines else ["Explore the surroundings", "Ask for help", "Press forward bravely"]

    def end_story(self) -> str:
        prompt = f"""
Story so far:
{self.story_so_far}

Write a satisfying, conclusive ending in 2 paragraphs resolving the central tension.
"""
        ending = self._call_llm(prompt)
        self.story_so_far += "\n\n" + ending
        return ending

    def full_story(self) -> str:
        return self.story_so_far

    def reset(self):
        self.story_so_far = ""

    def generate_image_prompt(self, passage: str) -> str:
        """Convert story passage into a short visual prompt for image generation."""
        prompt = f"""
Convert this story scene into a short visual prompt (under 25 words) for image generation.
Scene: {passage}
Focus ONLY on visual subject, setting, and mood. No commentary.
"""
        return self._call_llm(prompt).strip()