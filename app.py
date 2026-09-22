"""
AI Storyteller & Video Machine - Streamlit App
Two creation modes:
1. 🎬 YouTube AI Video Generator: Automated scene-by-scene script, natural Hindi Edge-TTS narration,
   3D Pixar cartoon scenes, Ken Burns pan/zoom animation, subtitles, and final .MP4 export.
2. 📖 Interactive Story Adventure: Choose-your-own-adventure interactive branching stories.

Supports 100% FREE KEYLESS execution via Pollinations AI (Zero setup, no credit cards, no keys)!
"""

import os
import shutil
import tempfile
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from story_engine import StoryEngine
from tts import narrate, narrate_to_file, VOICES
from image_gen import generate_scene_image, generate_scene_image_file, STYLE_PRESETS
from video_engine import render_video_from_scenes

st.set_page_config(
    page_title="AI Storyteller & YouTube Video Studio",
    page_icon="🎬",
    layout="wide"
)

# ---------- Custom Styles ----------
st.markdown("""
<style>
    .main-title {
        font-size: 2.3rem;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }
    .sub-text {
        font-size: 1.05rem;
        color: #666;
        margin-bottom: 1.5rem;
    }
    .scene-card {
        border: 1px solid rgba(128, 128, 128, 0.2);
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 16px;
        background: rgba(255, 255, 255, 0.03);
    }
    .stDownloadButton button {
        background-color: #ff4b4b !important;
        color: white !important;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# ---------- Sidebar Configuration ----------
with st.sidebar:
    st.image("https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=400&q=80", use_container_width=True)
    st.title("⚙️ Engine Settings")

    llm_provider = st.selectbox(
        "🤖 AI Script Engine",
        options=[
            ("🌟 Free Keyless AI (No API Key Required)", "pollinations"),
            ("⚡ Groq Cloud (Ultra-Fast - Needs Free Key)", "groq"),
            ("💻 Ollama (100% Offline Local PC)", "ollama")
        ],
        format_func=lambda x: x[0]
    )[1]

    groq_api_key = ""
    if llm_provider == "groq":
        groq_api_key = st.text_input(
            "Groq API Key",
            value=os.getenv("GROQ_API_KEY", ""),
            type="password",
            help="Get your free API key at https://console.groq.com"
        )
        if groq_api_key:
            os.environ["GROQ_API_KEY"] = groq_api_key
    elif llm_provider == "pollinations":
        st.success("✅ **100% Free & Keyless Mode Active!**\nNo sign-up, card, or API key needed.")
    elif llm_provider == "ollama":
        st.info("💻 Uses local Ollama at `http://localhost:11434` (100% offline).")

    st.markdown("---")
    st.markdown("### 🎙️ Voice & Style Defaults")
    voice_choice = st.selectbox(
        "Narrator Voice (Edge-TTS)",
        options=[
            ("hi-IN-SwaraNeural (Lively Hindi Female - Best for Kids Rhymes)", "hi-IN-SwaraNeural"),
            ("hi-IN-MadhurNeural (Warm Hindi Male - Best for Stories)", "hi-IN-MadhurNeural"),
            ("en-US-AvaNeural (English Female)", "en-US-AvaNeural"),
            ("en-US-GuyNeural (English Male)", "en-US-GuyNeural")
        ],
        format_func=lambda x: x[0]
    )[1]

    visual_style = st.selectbox(
        "Visual Art Style",
        options=[
            ("3D Disney/Pixar Animation (Kids Viral Style)", "pixar_3d"),
            ("Studio Ghibli Anime Style", "anime_story"),
            ("Classic Children's Storybook", "storybook"),
            ("Cinematic 3D Render", "cinematic")
        ],
        format_func=lambda x: x[0]
    )[1]

    st.markdown("---")
    st.markdown(
        "💡 **Senior Dev Tip:** Entire pipeline (Text, Image, Voice, MP4) runs **100% Free** without any paid subscriptions!"
    )

# ---------- Main App Header ----------
st.markdown('<div class="main-title">🎬 AI Storyteller & Video Machine</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-text">Create viral YouTube Kids stories, nursery rhymes, and animated videos with zero paid subscriptions.</div>', unsafe_allow_html=True)

tab_video, tab_interactive = st.tabs(["🎬 YouTube Video Studio (Auto MP4)", "📖 Interactive Storyteller"])

# ==============================================================================
# TAB 1: YOUTUBE VIDEO STUDIO
# ==============================================================================
with tab_video:
    st.subheader("Automate Kids Stories & Rhymes for YouTube")
    st.caption("Enter an idea or rhyme topic. The AI will generate scene scripts, natural voices, Pixar illustrations, and assemble an animated MP4 video with subtitles.")

    col1, col2 = st.columns([2, 1])

    with col1:
        video_topic = st.text_input(
            "Video Topic / Story Idea",
            value="गुब्बारे वाला और गाँव के खुशमिजाज़ बच्चे (Gubbare Wala Nursery Rhyme & Story)",
            placeholder="e.g. A kind lion helping small animals, Chintu's magical balloons, etc."
        )
        video_format = st.radio(
            "Target Format",
            options=["YouTube Landscape 16:9 (1280x720)", "YouTube Shorts / Reels 9:16 (720x1280)"],
            horizontal=True
        )

    with col2:
        num_scenes = st.slider("Number of Scenes", min_value=2, max_value=6, value=3)
        story_genre = st.selectbox(
            "Content Type",
            ["Kids Nursery Rhyme & Moral Story", "Panchatantra Animal Tale", "Bedtime Magical Tale", "Funny Cartoon Adventure"]
        )

    generate_btn = st.button("🚀 Generate YouTube Video (.mp4)", type="primary", use_container_width=True)

    if generate_btn:
        if llm_provider == "groq" and not (groq_api_key or os.getenv("GROQ_API_KEY")):
            st.error("⚠️ Please enter your Groq API Key in the sidebar, or select 'Free Keyless AI' (No Key needed).")
        else:
            is_shorts = "9:16" in video_format
            width = 720 if is_shorts else 1280
            height = 1280 if is_shorts else 720

            progress_bar = st.progress(0)
            status_text = st.empty()

            try:
                temp_dir = tempfile.mkdtemp(prefix="ai_video_")
                engine = StoryEngine(provider=llm_provider, groq_api_key=groq_api_key)

                # Step 1: Script Generation
                status_text.markdown(f"✍️ **Step 1/4:** Writing scene-by-scene script with {llm_provider.title()} AI...")
                progress_bar.progress(15)

                script_data = engine.generate_video_script(
                    topic=video_topic,
                    style=story_genre,
                    num_scenes=num_scenes,
                    language="Hindi"
                )

                st.success(f"🎬 Generated Script: **{script_data.get('title', 'Kids Story')}**")

                scenes = script_data.get("scenes", [])
                if not scenes:
                    raise ValueError("No scenes returned by script engine.")

                scenes_payload = []
                total_scenes = len(scenes)

                # Step 2 & 3: Audio & Image Generation per Scene
                for idx, scene in enumerate(scenes):
                    scene_num = idx + 1
                    status_text.markdown(f"🎨 **Step 2 & 3:** Generating Voice & Pixar Art for Scene {scene_num}/{total_scenes}...")
                    progress_bar.progress(int(15 + (idx / total_scenes) * 55))

                    narration = scene.get("narration", "")
                    visual_prompt = scene.get("visual_prompt", "")
                    caption = scene.get("caption", narration[:30])

                    # Audio
                    audio_path = os.path.join(temp_dir, f"audio_{scene_num}.mp3")
                    narrate_to_file(narration, audio_path, voice=voice_choice, rate="+4%")

                    # Image
                    img_path = os.path.join(temp_dir, f"scene_{scene_num}.png")
                    generate_scene_image_file(
                        prompt=visual_prompt,
                        output_path=img_path,
                        width=width,
                        height=height,
                        style=visual_style
                    )

                    scenes_payload.append({
                        "image_path": img_path,
                        "audio_path": audio_path,
                        "caption": caption,
                        "narration": narration,
                        "visual_prompt": visual_prompt
                    })

                # Step 4: Video Assembly (Ken Burns + Audio Sync + Subtitles)
                status_text.markdown("🎞️ **Step 4/4:** Assembling Ken Burns motion, subtitles, and rendering MP4...")
                progress_bar.progress(80)

                output_video_path = os.path.join(temp_dir, "final_youtube_video.mp4")
                render_video_from_scenes(
                    scenes_data=scenes_payload,
                    output_path=output_video_path,
                    width=width,
                    height=height,
                    fps=24,
                    progress_callback=lambda msg: status_text.markdown(f"🎞️ {msg}")
                )

                progress_bar.progress(100)
                status_text.markdown("✅ **Video Generation Complete! Ready to publish on YouTube!**")

                # Display Final Video
                st.markdown("---")
                st.subheader(f"🎉 Final Video: {script_data.get('title', 'My Story')}")

                col_vid, col_dl = st.columns([3, 1])
                with col_vid:
                    with open(output_video_path, "rb") as vf:
                        video_bytes = vf.read()
                    st.video(video_bytes)

                with col_dl:
                    st.markdown("#### Export Video")
                    st.download_button(
                        label="⬇️ Download MP4 for YouTube",
                        data=video_bytes,
                        file_name=f"{script_data.get('title', 'kids_story').replace(' ', '_')}.mp4",
                        mime="video/mp4",
                        use_container_width=True
                    )
                    st.info("💡 **Tip:** You can upload this directly to YouTube or bring it into CapCut to add background music and sound effects.")

                # Scene Details Breakdown
                st.markdown("---")
                st.subheader("📋 Scene Breakdown")
                for idx, sc in enumerate(scenes_payload):
                    with st.expander(f"Scene {idx+1}: {sc['caption']}", expanded=True):
                        c1, c2 = st.columns([1, 2])
                        with c1:
                            st.image(sc["image_path"], use_container_width=True)
                        with c2:
                            st.markdown(f"**Hindi Narration:** {sc['narration']}")
                            st.markdown(f"**Visual Prompt:** `{sc['visual_prompt']}`")
                            with open(sc["audio_path"], "rb") as af:
                                st.audio(af.read(), format="audio/mp3")

            except Exception as e:
                st.error(f"❌ Error during generation: {e}")
                progress_bar.empty()
                status_text.empty()


# ==============================================================================
# TAB 2: INTERACTIVE STORYTELLER (CLASSIC BRANCHING GAME)
# ==============================================================================
with tab_interactive:
    st.subheader("Choose-Your-Own-Adventure Interactive Story")

    if "interactive_engine" not in st.session_state:
        st.session_state.interactive_engine = None
    if "interactive_started" not in st.session_state:
        st.session_state.interactive_started = False
    if "interactive_choices" not in st.session_state:
        st.session_state.interactive_choices = []
    if "interactive_ended" not in st.session_state:
        st.session_state.interactive_ended = False
    if "interactive_segments" not in st.session_state:
        st.session_state.interactive_segments = []

    with st.expander("📝 Story Setup", expanded=not st.session_state.interactive_started):
        i_col1, i_col2 = st.columns(2)
        with i_col1:
            i_genre = st.selectbox(
                "Genre",
                ["Fantasy", "Sci-Fi", "Mystery/Thriller", "Horror", "Romance", "Adventure", "Comedy"],
                key="i_genre"
            )
            i_characters = st.text_input("Main character(s)", placeholder="e.g. Aryan, a young adventurer", key="i_char")
        with i_col2:
            i_tone = st.selectbox(
                "Tone",
                ["Lighthearted & Fun", "Epic & Dramatic", "Dark & Suspenseful", "Whimsical", "Emotional"],
                key="i_tone"
            )
            i_premise = st.text_area("Premise / setting", placeholder="e.g. A hidden portal inside an old library", key="i_premise")

        i_enable_images = st.checkbox("🎨 Generate scene images", value=True, key="i_img")
        i_enable_audio = st.checkbox("🔊 Narrate with voice (Edge-TTS)", value=True, key="i_aud")

        if st.button("🚀 Start Adventure", type="primary", key="start_adv_btn"):
            try:
                st.session_state.interactive_engine = StoryEngine(provider=llm_provider, groq_api_key=groq_api_key)
                st.session_state.interactive_started = True
                st.session_state.interactive_ended = False
                st.session_state.interactive_segments = []

                with st.spinner("Writing the opening scene..."):
                    opening = st.session_state.interactive_engine.start_story(
                        i_genre, i_tone, i_characters or "an unnamed hero", i_premise or "a mysterious world"
                    )

                segment = {"text": opening, "image": None, "audio": None}

                if i_enable_images:
                    with st.spinner("Painting the opening scene..."):
                        try:
                            img_prompt = st.session_state.interactive_engine.generate_image_prompt(opening)
                            segment["image"] = generate_scene_image(img_prompt, style=visual_style)
                        except Exception:
                            segment["image"] = None

                if i_enable_audio:
                    with st.spinner("Recording narration..."):
                        try:
                            segment["audio"] = narrate(opening, voice=voice_choice)
                        except Exception:
                            segment["audio"] = None

                st.session_state.interactive_segments.append(segment)

                with st.spinner("Thinking of options..."):
                    st.session_state.interactive_choices = st.session_state.interactive_engine.get_choices()
                st.rerun()
            except Exception as e:
                st.error(str(e))

    # Render Interactive Segments
    if st.session_state.interactive_started:
        for seg in st.session_state.interactive_segments:
            st.markdown(seg["text"])
            if seg.get("image"):
                st.image(seg["image"], use_container_width=True)
            if seg.get("audio"):
                st.audio(seg["audio"], format="audio/mp3")
            st.divider()

        if not st.session_state.interactive_ended:
            st.subheader("What happens next?")
            cols = st.columns(len(st.session_state.interactive_choices)) if st.session_state.interactive_choices else []
            for i, choice in enumerate(st.session_state.interactive_choices):
                if cols[i].button(choice, key=f"btn_choice_{i}_{len(st.session_state.interactive_segments)}"):
                    with st.spinner("Continuing adventure..."):
                        nxt = st.session_state.interactive_engine.continue_story(choice)
                        seg = {"text": nxt, "image": None, "audio": None}
                        if i_enable_images:
                            try:
                                p = st.session_state.interactive_engine.generate_image_prompt(nxt)
                                seg["image"] = generate_scene_image(p, style=visual_style)
                            except Exception:
                                pass
                        if i_enable_audio:
                            try:
                                seg["audio"] = narrate(nxt, voice=voice_choice)
                            except Exception:
                                pass
                        st.session_state.interactive_segments.append(seg)
                        st.session_state.interactive_choices = st.session_state.interactive_engine.get_choices()
                    st.rerun()

            col_a, col_b = st.columns(2)
            with col_a:
                custom_input = st.text_input("Or write your own choice:", key="custom_c")
                if st.button("➡️ Continue with custom choice") and custom_input:
                    with st.spinner("Continuing adventure..."):
                        nxt = st.session_state.interactive_engine.continue_story(custom_input)
                        seg = {"text": nxt, "image": None, "audio": None}
                        if i_enable_images:
                            try:
                                p = st.session_state.interactive_engine.generate_image_prompt(nxt)
                                seg["image"] = generate_scene_image(p, style=visual_style)
                            except Exception:
                                pass
                        if i_enable_audio:
                            try:
                                seg["audio"] = narrate(nxt, voice=voice_choice)
                            except Exception:
                                pass
                        st.session_state.interactive_segments.append(seg)
                        st.session_state.interactive_choices = st.session_state.interactive_engine.get_choices()
                    st.rerun()

            with col_b:
                st.write("")
                st.write("")
                if st.button("🏁 End Story Now", use_container_width=True):
                    with st.spinner("Wrapping up ending..."):
                        ending = st.session_state.interactive_engine.end_story()
                        seg = {"text": ending, "image": None, "audio": None}
                        st.session_state.interactive_segments.append(seg)
                        st.session_state.interactive_ended = True
                    st.rerun()
        else:
            st.success("🎉 The End.")
            if st.button("🔄 Start A New Story"):
                st.session_state.interactive_started = False
                st.session_state.interactive_segments = []
                st.session_state.interactive_choices = []
                st.session_state.interactive_ended = False
                st.rerun()
