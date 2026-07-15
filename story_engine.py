"""
AI Storyteller Machine - Core Engine
Uses LangChain + Groq (Llama3) to generate interactive, branching stories.
"""

import os
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

load_dotenv()


class StoryEngine:
    def __init__(self, model_name: str = "llama-3.3-70b-versatile", temperature: float = 0.9):
        api_key = os.getenv("GROQ_API_KEY")

        # Fall back to Streamlit Cloud secrets if not found in environment (.env)
        if not api_key:
            try:
                import streamlit as st
                api_key = st.secrets.get("GROQ_API_KEY")
            except Exception:
                pass

        if not api_key:
            raise ValueError(
                "GROQ_API_KEY not found. Set it in a .env file locally (see .env.example), "
                "or in Streamlit Cloud's Secrets settings when deployed."
            )

        self.llm = ChatGroq(
            model=model_name,
            temperature=temperature,
            api_key=api_key,
        )
        self.parser = StrOutputParser()

        # Full story built up over the session
        self.story_so_far = ""

    # ---------- Prompt templates ----------

    def _opening_prompt(self):
        return ChatPromptTemplate.from_messages([
            ("system",
             "You are a masterful storyteller. Write vivid, immersive fiction. "
             "Keep each response to 2-3 short paragraphs. End the passage at a natural "
             "pause point, NOT a full resolution - the story must continue."),
            ("human",
             "Start a {genre} story with tone '{tone}'. "
             "Main character(s): {characters}. "
             "Setting/premise: {premise}. "
             "Write the opening scene.")
        ])

    def _continue_prompt(self):
        return ChatPromptTemplate.from_messages([
            ("system",
             "You are a masterful storyteller continuing an ongoing story. "
             "Keep tone and characters consistent with what has already happened. "
             "Write 2-3 short paragraphs. End at a natural pause point, not a resolution, "
             "unless the user explicitly asks for an ending."),
            ("human",
             "Here is the story so far:\n\n{story_so_far}\n\n"
             "The reader chose this direction: '{choice}'\n\n"
             "Continue the story based on that choice.")
        ])

    def _choices_prompt(self):
        return ChatPromptTemplate.from_messages([
            ("system",
             "You generate short branching-story choices. "
             "Return EXACTLY 3 options, one per line, no numbering, no extra text. "
             "Each option should be a short action/decision phrase (under 12 words)."),
            ("human",
             "Story so far:\n\n{story_so_far}\n\n"
             "Give 3 distinct, interesting directions the story could go next.")
        ])

    def _image_prompt_prompt(self):
        return ChatPromptTemplate.from_messages([
            ("system",
             "You convert story passages into a short, vivid image-generation prompt. "
             "Return ONLY the prompt text, under 25 words, focused on visual details "
             "(setting, character appearance, mood, lighting). No extra commentary."),
            ("human",
             "Latest story passage:\n\n{passage}\n\n"
             "Write an image-generation prompt for this scene.")
        ])

    def _ending_prompt(self):
        return ChatPromptTemplate.from_messages([
            ("system",
             "You are a masterful storyteller. Write a satisfying, conclusive ending "
             "in 2-3 paragraphs that resolves the story's central tension."),
            ("human",
             "Here is the story so far:\n\n{story_so_far}\n\n"
             "Write the final ending now.")
        ])

    # ---------- Public methods ----------

    def start_story(self, genre: str, tone: str, characters: str, premise: str) -> str:
        chain = self._opening_prompt() | self.llm | self.parser
        opening = chain.invoke({
            "genre": genre, "tone": tone,
            "characters": characters, "premise": premise
        })
        self.story_so_far = opening
        return opening

    def continue_story(self, choice: str) -> str:
        chain = self._continue_prompt() | self.llm | self.parser
        next_part = chain.invoke({
            "story_so_far": self.story_so_far,
            "choice": choice
        })
        self.story_so_far += "\n\n" + next_part
        return next_part

    def get_choices(self) -> list[str]:
        chain = self._choices_prompt() | self.llm | self.parser
        raw = chain.invoke({"story_so_far": self.story_so_far})
        options = [line.strip("-• ").strip() for line in raw.split("\n") if line.strip()]
        return options[:3]

    def end_story(self) -> str:
        chain = self._ending_prompt() | self.llm | self.parser
        ending = chain.invoke({"story_so_far": self.story_so_far})
        self.story_so_far += "\n\n" + ending
        return ending

    def full_story(self) -> str:
        return self.story_so_far

    def reset(self):
        self.story_so_far = ""

    def generate_image_prompt(self, passage: str) -> str:
        """Turn a story passage into a short visual description for image generation."""
        chain = self._image_prompt_prompt() | self.llm | self.parser
        return chain.invoke({"passage": passage}).strip()