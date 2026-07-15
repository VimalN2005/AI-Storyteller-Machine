"""
AI Storyteller Machine - Streamlit App
An interactive, choose-your-own-adventure style story generator
powered by LangChain + Groq (Llama3), with scene image generation
and text-to-speech narration.
"""

import streamlit as st
from story_engine import StoryEngine
from tts import narrate
from image_gen import generate_scene_image

st.set_page_config(page_title="AI Storyteller Machine", page_icon="📖", layout="centered")

st.title("📖 AI Storyteller Machine")
st.caption("An interactive story generator powered by LangChain + Groq (Llama 3) — with scene art and narration")

# ---------- Session state setup ----------
if "engine" not in st.session_state:
    st.session_state.engine = None
if "started" not in st.session_state:
    st.session_state.started = False
if "choices" not in st.session_state:
    st.session_state.choices = []
if "ended" not in st.session_state:
    st.session_state.ended = False
# Each segment: {"text": str, "image": bytes|None, "audio": bytes|None}
if "segments" not in st.session_state:
    st.session_state.segments = []

# ---------- Sidebar: story setup ----------
with st.sidebar:
    st.header("Story Setup")
    genre = st.selectbox(
        "Genre",
        ["Fantasy", "Sci-Fi", "Mystery/Thriller", "Horror", "Romance", "Adventure", "Comedy"]
    )
    tone = st.selectbox(
        "Tone",
        ["Epic & Dramatic", "Dark & Suspenseful", "Lighthearted & Fun", "Emotional", "Whimsical"]
    )
    characters = st.text_input("Main character(s)", placeholder="e.g. Aryan, a young mercenary with a hidden past")
    premise = st.text_area("Premise / setting", placeholder="e.g. A cursed kingdom where magic is fading")

    st.divider()
    st.subheader("Extras")
    enable_images = st.checkbox("🎨 Generate scene images", value=True)
    enable_audio = st.checkbox("🔊 Narrate with voice (TTS)", value=True)

    if st.button("🚀 Start New Story", use_container_width=True):
        try:
            st.session_state.engine = StoryEngine()
            st.session_state.started = True
            st.session_state.ended = False
            st.session_state.segments = []

            with st.spinner("Writing the opening scene..."):
                opening = st.session_state.engine.start_story(
                    genre, tone, characters or "an unnamed hero", premise or "a mysterious world"
                )

            segment = {"text": opening, "image": None, "audio": None}

            if enable_images:
                with st.spinner("Painting the opening scene..."):
                    try:
                        img_prompt = st.session_state.engine.generate_image_prompt(opening)
                        segment["image"] = generate_scene_image(img_prompt)
                    except Exception:
                        segment["image"] = None

            if enable_audio:
                with st.spinner("Recording narration..."):
                    try:
                        segment["audio"] = narrate(opening)
                    except Exception:
                        segment["audio"] = None

            st.session_state.segments.append(segment)

            with st.spinner("Thinking of what happens next..."):
                st.session_state.choices = st.session_state.engine.get_choices()
        except ValueError as e:
            st.error(str(e))

    st.divider()
    if st.session_state.started:
        if st.button("🔄 Reset Story", use_container_width=True):
            st.session_state.engine.reset()
            st.session_state.started = False
            st.session_state.choices = []
            st.session_state.ended = False
            st.session_state.segments = []
            st.rerun()


def render_segment(segment):
    st.markdown(segment["text"])
    if segment.get("image"):
        try:
            st.image(segment["image"], use_container_width=True)
        except Exception:
            st.caption("⚠️ Scene image couldn't be displayed.")
    if segment.get("audio"):
        try:
            st.audio(segment["audio"], format="audio/mp3")
        except Exception:
            st.caption("⚠️ Narration audio couldn't be played.")

def advance_story(new_text_fn):
    """Runs a story-advancing action (continue or end), generating image/audio for the new segment."""
    engine = st.session_state.engine
    with st.spinner("Writing next part..."):
        new_text = new_text_fn()

    segment = {"text": new_text, "image": None, "audio": None}

    if enable_images:
        with st.spinner("Painting the scene..."):
            try:
                img_prompt = engine.generate_image_prompt(new_text)
                segment["image"] = generate_scene_image(img_prompt)
            except Exception:
                segment["image"] = None

    if enable_audio:
        with st.spinner("Recording narration..."):
            try:
                segment["audio"] = narrate(new_text)
            except Exception:
                segment["audio"] = None

    st.session_state.segments.append(segment)


# ---------- Main story display ----------
if not st.session_state.started:
    st.info("👈 Set up your story in the sidebar and click **Start New Story** to begin.")
else:
    engine = st.session_state.engine

    for segment in st.session_state.segments:
        render_segment(segment)
        st.divider()

    if not st.session_state.ended:
        st.subheader("What happens next?")

        cols = st.columns(len(st.session_state.choices)) if st.session_state.choices else []
        for i, choice in enumerate(st.session_state.choices):
            if cols[i].button(choice, key=f"choice_{i}_{len(st.session_state.segments)}"):
                advance_story(lambda c=choice: engine.continue_story(c))
                with st.spinner("Thinking of what happens next..."):
                    st.session_state.choices = engine.get_choices()
                st.rerun()

        custom_choice = st.text_input("Or write your own direction:")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("➡️ Continue with my idea", use_container_width=True) and custom_choice:
                advance_story(lambda: engine.continue_story(custom_choice))
                with st.spinner("Thinking of what happens next..."):
                    st.session_state.choices = engine.get_choices()
                st.rerun()
        with col2:
            if st.button("🏁 End the Story Now", use_container_width=True):
                advance_story(lambda: engine.end_story())
                st.session_state.ended = True
                st.rerun()
    else:
        st.success("The End. 🎉")

    st.divider()
    st.download_button(
        "⬇️ Download Story as .txt",
        data=engine.full_story(),
        file_name="my_ai_story.txt",
        mime="text/plain",
        use_container_width=True
    )

