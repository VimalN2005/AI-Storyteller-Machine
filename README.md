# 📖 AI Storyteller Machine

An interactive, choose-your-own-adventure style story generator powered by **LangChain + Groq (Llama 3)** — with AI-generated scene illustrations and voice narration.

## Features

- **Custom story setup** — genre, tone, characters, and premise, all user-defined
- **Branching narrative** — AI generates 3 dynamic choices after every passage, or you can type your own direction
- **Scene image generation** — each passage gets an auto-generated illustration (via Pollinations.ai, free & keyless)
- **Voice narration (TTS)** — each passage is narrated aloud using Google Text-to-Speech (gTTS)
- **Consistent continuity** — the engine tracks full story history so the LLM stays consistent with characters/plot
- **User-controlled ending** — end the story anytime for a proper conclusion
- **Download as .txt** — export the finished story text

## Tech Stack

- Python
- LangChain (prompt orchestration)
- Groq API (Llama 3.3 70B — fast + free-tier friendly)
- Pollinations.ai (free text-to-image API, no key required)
- gTTS (free text-to-speech, no key required)
- Streamlit (UI)

## Setup

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Get a free Groq API key**: https://console.groq.com/keys

3. **Set up your `.env` file**:
   ```bash
   cp .env.example .env
   # then edit .env and paste your GROQ_API_KEY
   ```

4. **Run the app**:
   ```bash
   streamlit run app.py
   ```

5. Open the local URL Streamlit gives you (usually `http://localhost:8501`), set up your story in the sidebar (image/audio toggles are on by default), and click **Start New Story**.

## Project Structure

```
ai_storyteller/
├── app.py             # Streamlit UI
├── story_engine.py    # LangChain + Groq story generation logic
├── image_gen.py       # Scene illustration generation (Pollinations.ai)
├── tts.py             # Voice narration (gTTS)
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Pushing to GitHub (VS Code)

1. Download and unzip this project, open the folder in VS Code.
2. Open a terminal in VS Code (`` Ctrl+` ``) and run:
   ```bash
   git init
   git add .
   git commit -m "Initial commit: AI Storyteller Machine"
   ```
3. Create a new empty repo on GitHub (no README/gitignore), then:
   ```bash
   git remote add origin https://github.com/VimalN2005/YOUR-REPO-NAME.git
   git branch -M main
   git push -u origin main
   ```
4. **Important**: never commit your real `.env` file (it's already excluded via `.gitignore`) — only `.env.example` should go up.

## Possible Extensions (future ideas)

- **Multi-agent version**: separate LangChain agents for plot, dialogue, and world-building
- **Save/load stories** to a database (SQLite) so users can resume later
- **Deploy** on Streamlit Community Cloud (free) or Render for a live demo link on your resume
- Swap Pollinations.ai for Stable Diffusion/DALL·E for higher-quality art (needs API key)

## Resume Blurb (example)

> Built an AI Storyteller Machine — an interactive fiction generator using LangChain + Groq (Llama 3) that dynamically branches narrative based on user choices, with auto-generated scene illustrations, voice narration, full session continuity, and story export.
