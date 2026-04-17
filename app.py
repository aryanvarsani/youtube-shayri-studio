import streamlit as st
import os
import uuid
import datetime
import logging
import config

from shayari_generator import ShayariGenerator
from voice_generator import VoiceGenerator
from image_generator import ImageGenerator
from video_creator import VideoCreator
from youtube_uploader import YouTubeUploader

# ── Logging ──
if not os.path.exists(config.LOGS_DIR):
    os.makedirs(config.LOGS_DIR)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.FileHandler(f"{config.LOGS_DIR}/pipeline.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("StudioApp")

# ── Page Config ──
st.set_page_config(
    page_title="PoeticAI Shorts Studio",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Premium CSS ──
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    .main { background-color: #0e1117; }

    /* Step indicator pill */
    .step-badge {
        display: inline-block;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: #fff;
        font-family: 'Inter', sans-serif;
        font-weight: 600;
        font-size: 0.85rem;
        padding: 6px 18px;
        border-radius: 20px;
        margin-bottom: 12px;
        letter-spacing: 0.5px;
    }

    /* Card container */
    .preview-card {
        background: linear-gradient(145deg, #1a1d2e 0%, #141722 100%);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 16px;
        padding: 28px;
        margin: 16px 0;
        box-shadow: 0 8px 32px rgba(0,0,0,0.3);
    }

    .preview-card h4 {
        color: #c4b5fd;
        font-family: 'Inter', sans-serif;
        margin-bottom: 12px;
    }

    /* Shayari text display */
    .shayari-display {
        background: rgba(99, 102, 241, 0.08);
        border-left: 4px solid #818cf8;
        padding: 20px 24px;
        border-radius: 0 12px 12px 0;
        font-size: 1.25rem;
        line-height: 2;
        color: #e0e7ff;
        font-family: 'Inter', sans-serif;
        margin: 12px 0;
        white-space: pre-wrap;
    }

    /* Buttons */
    div[data-testid="stHorizontalBlock"] .stButton>button {
        border-radius: 12px;
        height: 3em;
        font-weight: 600;
        font-family: 'Inter', sans-serif;
        letter-spacing: 0.3px;
        transition: all 0.25s ease;
    }

    /* Next button → green gradient */
    div[data-testid="stHorizontalBlock"] > div:first-child .stButton>button {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        border: none;
    }
    div[data-testid="stHorizontalBlock"] > div:first-child .stButton>button:hover {
        background: linear-gradient(135deg, #34d399 0%, #10b981 100%);
        transform: translateY(-1px);
        box-shadow: 0 4px 15px rgba(16,185,129,0.4);
    }

    /* Regenerate button → amber/orange */
    div[data-testid="stHorizontalBlock"] > div:last-child .stButton>button {
        background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
        color: white;
        border: none;
    }
    div[data-testid="stHorizontalBlock"] > div:last-child .stButton>button:hover {
        background: linear-gradient(135deg, #fbbf24 0%, #f59e0b 100%);
        transform: translateY(-1px);
        box-shadow: 0 4px 15px rgba(245,158,11,0.4);
    }

    /* Progress bar area */
    .step-progress {
        display: flex;
        gap: 8px;
        margin: 20px 0 30px 0;
        align-items: center;
    }
    .step-dot {
        width: 38px; height: 38px;
        border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        font-size: 0.8rem; font-weight: 700;
        font-family: 'Inter', sans-serif;
        transition: all 0.3s ease;
    }
    .step-dot.done {
        background: linear-gradient(135deg, #10b981, #059669);
        color: #fff;
    }
    .step-dot.active {
        background: linear-gradient(135deg, #818cf8, #6366f1);
        color: #fff;
        box-shadow: 0 0 16px rgba(99,102,241,0.5);
        transform: scale(1.15);
    }
    .step-dot.pending {
        background: #1e2130;
        color: #4b5563;
        border: 2px solid #374151;
    }
    .step-line {
        flex: 1; height: 3px;
        border-radius: 2px;
    }
    .step-line.done { background: #10b981; }
    .step-line.pending { background: #374151; }

    /* Start button */
    .start-btn .stButton>button {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        color: #fff;
        border: none;
        border-radius: 14px;
        height: 3.5em;
        font-size: 1.1rem;
        font-weight: 700;
        width: 100%;
        transition: all 0.3s ease;
    }
    .start-btn .stButton>button:hover {
        background: linear-gradient(135deg, #818cf8 0%, #a78bfa 100%);
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(99,102,241,0.4);
    }

    /* Sidebar styling */
    .stSidebar .stButton>button {
        border-radius: 8px;
        height: 2.8em;
        background-color: #4f46e5;
        color: white;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════
#  SESSION STATE DEFAULTS
# ══════════════════════════════════════════════════════════════════════════
STEP_NAMES = [
    "📂 Category",
    "📝 Shayari",
    "💡 Metadata",
    "🎨 Image",
    "🎙️ Voice",
    "🎬 Video",
    "🚀 Upload"
]

for key, default in {
    "step": 0,            # 0 = not started, 1-7 = pipeline steps
    "session_id": None,
    "sg": None,           # ShayariGenerator instance (keeps state for fallback prompts)
    "shayari": None,
    "metadata": None,
    "voice_path": None,
    "image_path": None,
    "video_path": None,
    "uploaded": False,
    "selected_category": "love",
    "running": False,      # True while a step is executing
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


# ══════════════════════════════════════════════════════════════════════════
#  HELPER: render step progress bar
# ══════════════════════════════════════════════════════════════════════════
def render_progress(current_step: int):
    """Renders a visual step progress indicator."""
    html = '<div class="step-progress">'
    for i, name in enumerate(STEP_NAMES, start=1):
        if i < current_step:
            cls = "done"
            icon = "✓"
        elif i == current_step:
            cls = "active"
            icon = str(i)
        else:
            cls = "pending"
            icon = str(i)
        html += f'<div class="step-dot {cls}" title="{name}">{icon}</div>'
        if i < len(STEP_NAMES):
            line_cls = "done" if i < current_step else "pending"
            html += f'<div class="step-line {line_cls}"></div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════
#  HELPER: step execution functions
# ══════════════════════════════════════════════════════════════════════════
def run_step_shayari():
    """Step 2: Generate shayari text."""
    if st.session_state.sg is None:
        st.session_state.sg = ShayariGenerator()
    sg = st.session_state.sg
    shayari = sg.generate(theme=st.session_state.selected_category)
    st.session_state.shayari = shayari
    # Clear downstream artifacts when regenerating
    st.session_state.metadata = None
    st.session_state.voice_path = None
    st.session_state.image_path = None
    st.session_state.video_path = None
    st.session_state.uploaded = False
    logger.info(f"Generated shayari for category '{st.session_state.selected_category}':\n{shayari}")


def run_step_metadata():
    """Step 2: Generate video metadata."""
    sg = st.session_state.sg
    metadata = sg.generate_metadata(st.session_state.shayari)
    st.session_state.metadata = metadata
    # Clear downstream
    st.session_state.image_path = None
    st.session_state.voice_path = None
    st.session_state.video_path = None
    st.session_state.uploaded = False
    logger.info(f"Generated metadata: {metadata}")


def run_step_image():
    """Step 3: Generate background image."""
    sid = st.session_state.session_id
    ig = ImageGenerator()
    path = f"tmp_image_{sid}.png"
    visual_prompt = st.session_state.metadata.get("visual_prompt") if st.session_state.metadata else None
    ig.generate(path, prompt=visual_prompt)
    st.session_state.image_path = path
    # Clear downstream
    st.session_state.voice_path = None
    st.session_state.video_path = None
    st.session_state.uploaded = False
    logger.info(f"Image generated: {path}")


def run_step_voice():
    """Step 4: Generate voiceover audio."""
    sid = st.session_state.session_id
    vg = VoiceGenerator()
    path = f"tmp_voice_{sid}.wav"
    vg.generate(st.session_state.shayari, path)
    st.session_state.voice_path = path
    # Clear downstream
    st.session_state.video_path = None
    st.session_state.uploaded = False
    logger.info(f"Voice generated: {path}")


def run_step_video():
    """Step 5: Assemble final video."""
    sid = st.session_state.session_id
    if not os.path.exists(config.OUTPUT_DIR):
        os.makedirs(config.OUTPUT_DIR)
    output = os.path.join(config.OUTPUT_DIR, f"shayari_short_{sid}.mp4")
    vc = VideoCreator()
    vc.create_video(
        st.session_state.shayari,
        st.session_state.image_path,
        st.session_state.voice_path,
        output
    )
    st.session_state.video_path = output
    st.session_state.uploaded = False
    logger.info(f"Video created: {output}")


def run_step_upload(privacy_status, publish_at):
    """Step 6: Upload to YouTube."""
    meta = st.session_state.metadata
    uploader = YouTubeUploader()
    success = uploader.upload(
        st.session_state.video_path,
        meta["title"],
        meta["description"],
        meta["tags"],
        privacy_status,
        publish_at
    )
    st.session_state.uploaded = success
    logger.info(f"Upload result: {success}")


# ══════════════════════════════════════════════════════════════════════════
#  SIDEBAR
# ══════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.header("⚙️ Configuration")
    privacy_status = st.selectbox("YouTube Privacy Status", ["private", "public", "unlisted"], index=1)
    upload_toggle = st.toggle("Auto-Upload to YouTube", value=True)

    # Scheduling
    schedule_toggle = st.toggle("📅 Schedule for Later", value=False)
    publish_at_iso = None

    if schedule_toggle:
        if 'scheduled_date' not in st.session_state:
            st.session_state.scheduled_date = datetime.date.today()
        if 'scheduled_time' not in st.session_state:
            now_plus = datetime.datetime.now() + datetime.timedelta(hours=1)
            st.session_state.scheduled_time = now_plus.time()

        col_d, col_t = st.columns(2)
        with col_d:
            d = st.date_input("Date", value=st.session_state.scheduled_date, key="date_picker")
        with col_t:
            t = st.time_input("Time", value=st.session_state.scheduled_time, key="time_picker")

        dt_scheduled = datetime.datetime.combine(d, t)
        now = datetime.datetime.now() - datetime.timedelta(minutes=1)
        if dt_scheduled <= now:
            st.warning("⚠️ Scheduled time must be in the future!")
        else:
            publish_at_iso = dt_scheduled.astimezone().isoformat()
            st.info(f"Buffered for: {d.strftime('%Y-%m-%d')} at {t.strftime('%H:%M')}")

    st.divider()
    st.subheader("🔑 YouTube Connection")
    token_exists = os.path.exists("token.json")
    if token_exists:
        st.success("Channel: Connected ✅")
    else:
        st.error("Channel: Not Connected ❌")

    if st.button("🔐 Authenticate YouTube"):
        from youtube_uploader import YouTubeUploader
        with st.status("🔑 Opening Auth in Terminal...", expanded=True) as status:
            st.info("Check your terminal for the login link!")
            uploader = YouTubeUploader()
            if uploader.authenticate():
                status.update(label="✅ YouTube Connected!", state="complete")
                st.rerun()
            else:
                status.update(label="❌ Failed to Connect.", state="error")

    st.divider()
    st.subheader("🔑 API Status")
    if config.GROQ_API_KEY: st.success("Groq API: Connected")
    else: st.error("Groq API: Missing")
    if config.SARVAM_API_KEY: st.success("Sarvam AI: Connected")
    else: st.error("Sarvam AI: Missing")
    if os.path.exists(config.CLIENT_SECRET_FILE): st.success("YouTube OAuth: Ready")
    else: st.warning("YouTube OAuth: Missing client_secret.json")

    # Reset button
    st.divider()
    if st.button("🔄 Start Over"):
        for k in ["step", "session_id", "sg", "shayari", "metadata",
                   "voice_path", "image_path", "video_path", "uploaded", "running"]:
            if k in st.session_state:
                del st.session_state[k]
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════
#  MAIN CONTENT
# ══════════════════════════════════════════════════════════════════════════
st.title("🎬 PoeticAI Shorts Studio")
st.caption("Step-by-step AI pipeline  •  Review every stage  •  Regenerate anything")

current = st.session_state.get("step", 0)

# ── NOT STARTED ──────────────────────────────────────────────────────────
if current == 0:
    st.markdown("---")
    col_l, col_c, col_r = st.columns([1, 2, 1])
    with col_c:
        st.markdown("""
        <div class="preview-card" style="text-align:center;">
            <h2 style="color:#c4b5fd; margin-bottom:8px;">✨ Create a New Short</h2>
            <p style="color:#94a3b8; font-family:'Inter',sans-serif;">
                The AI will generate <b>shayari → metadata → image → voice → video</b> one step at a time.<br/>
                After each step you can <b>approve</b> or <b>regenerate</b> before moving on.
            </p>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('<div class="start-btn">', unsafe_allow_html=True)
        if st.button("🚀 Start Pipeline", use_container_width=True):
            st.session_state.session_id = str(uuid.uuid4())[:8]
            st.session_state.step = 1
            st.session_state.running = False # No auto-run for step 1
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

# ── ACTIVE PIPELINE ─────────────────────────────────────────────────────
else:
    render_progress(current)

    # ---------- AUTO-RUN current step if flagged ----------
    if st.session_state.running:
        step = st.session_state.step
        if step > 1: # Step 1 is manual category selection
            with st.spinner(f"⏳ Running {STEP_NAMES[step - 1]}..."):
                try:
                    if step == 2:
                        run_step_shayari()
                    elif step == 3:
                        run_step_metadata()
                    elif step == 4:
                        run_step_image()
                    elif step == 5:
                        run_step_voice()
                    elif step == 6:
                        run_step_video()
                    elif step == 7:
                        if upload_toggle:
                            run_step_upload(privacy_status, publish_at_iso)
                        else:
                            st.session_state.uploaded = False
                except Exception as e:
                    st.error(f"❌ Step failed: {e}")
                    logger.error(f"Step {step} failed: {e}", exc_info=True)
        st.session_state.running = False
        st.rerun()

    # ---------- DISPLAY current step result ----------
    step = st.session_state.step

    # ── STEP 1: Category Selection ──
    if step == 1:
        st.markdown('<div class="step-badge">STEP 1 / 7 — Category Selection</div>', unsafe_allow_html=True)
        
        # Get themes from ShayariGenerator
        if st.session_state.sg is None:
            st.session_state.sg = ShayariGenerator()
        themes = st.session_state.sg.themes if hasattr(st.session_state.sg, 'themes') else ["love", "rain", "heartbreak"]
        
        st.markdown(f"""
        <div class="preview-card">
            <h4>📂 Select Shayari Theme</h4>
            <p style="color:#94a3b8; font-size:0.85rem;">Choose the mood and theme for your AI-generated shayari.</p>
        </div>
        """, unsafe_allow_html=True)
        
        selected = st.radio(
            "Available Themes:",
            options=themes,
            index=themes.index(st.session_state.selected_category) if st.session_state.selected_category in themes else 0,
            horizontal=True
        )
        st.session_state.selected_category = selected

        st.markdown("---")
        if st.button("✅ Next → Generate Shayari", use_container_width=True, key="next_0"):
            st.session_state.step = 2
            st.session_state.running = True
            st.rerun()

    # ── STEP 2: Shayari ──
    elif step == 2:
        st.markdown('<div class="step-badge">STEP 2 / 7 — Shayari Generation</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="preview-card">
            <h4>📝 Generated Shayari ({st.session_state.selected_category.capitalize()} Theme)</h4>
            <div class="shayari-display">{st.session_state.shayari}</div>
        </div>
        """, unsafe_allow_html=True)

        col_next, col_regen = st.columns(2)
        with col_next:
            if st.button("✅ Next → Generate Metadata", use_container_width=True, key="next_1"):
                st.session_state.step = 3
                st.session_state.running = True
                st.rerun()
        with col_regen:
            if st.button("🔄 Regenerate Shayari", use_container_width=True, key="regen_1"):
                st.session_state.running = True
                st.rerun()

    # ── STEP 3: Metadata ──
    elif step == 3:
        st.markdown('<div class="step-badge">STEP 3 / 7 — Metadata Generation</div>', unsafe_allow_html=True)
        meta = st.session_state.metadata
        if meta:
            st.markdown(f"""
            <div class="preview-card">
                <h4>💡 AI-Generated Metadata</h4>
                <p style="color:#94a3b8; font-size:0.85rem; margin-bottom:16px;">Title, description, tags, and visual prompt for your video.</p>
            </div>
            """, unsafe_allow_html=True)
            st.text_input("🏷️ YouTube Title", meta.get("title", ""), key="meta_title", disabled=True)
            st.text_area("📄 Description", meta.get("description", ""), height=120, key="meta_desc", disabled=True)
            st.write("**🔖 Tags:**", ", ".join(meta.get("tags", [])))
            st.write("**🎨 Visual Prompt:**", meta.get("visual_prompt", ""))

        col_next, col_regen = st.columns(2)
        with col_next:
            if st.button("✅ Next → Generate Image", use_container_width=True, key="next_2"):
                st.session_state.step = 4
                st.session_state.running = True
                st.rerun()
        with col_regen:
            if st.button("🔄 Regenerate Metadata", use_container_width=True, key="regen_2"):
                st.session_state.running = True
                st.rerun()

    # ── STEP 4: Image ──
    elif step == 4:
        st.markdown('<div class="step-badge">STEP 4 / 7 — Image Generation</div>', unsafe_allow_html=True)
        ipath = st.session_state.image_path
        if ipath and os.path.exists(ipath):
            st.markdown("""
            <div class="preview-card">
                <h4>🎨 Generated Background Image</h4>
                <p style="color:#94a3b8; font-size:0.85rem;">This image will be used as the video background with Ken Burns zoom.</p>
            </div>
            """, unsafe_allow_html=True)
            st.image(ipath, use_container_width=True)
        else:
            st.warning("Image file not found. A default image will be used.")

        col_next, col_regen = st.columns(2)
        with col_next:
            if st.button("✅ Next → Generate Voice", use_container_width=True, key="next_3"):
                st.session_state.step = 5
                st.session_state.running = True
                st.rerun()
        with col_regen:
            if st.button("🔄 Regenerate Image", use_container_width=True, key="regen_3"):
                st.session_state.running = True
                st.rerun()

    # ── STEP 5: Voice ──
    elif step == 5:
        st.markdown('<div class="step-badge">STEP 5 / 7 — Voice Generation</div>', unsafe_allow_html=True)
        vpath = st.session_state.voice_path
        if vpath and os.path.exists(vpath):
            st.markdown("""
            <div class="preview-card">
                <h4>🎙️ Generated Voiceover</h4>
                <p style="color:#94a3b8; font-size:0.85rem;">Listen to the AI-generated poetic narration below.</p>
            </div>
            """, unsafe_allow_html=True)
            st.audio(vpath, format="audio/wav")
        else:
            st.warning("Voice file not found.")

        col_next, col_regen = st.columns(2)
        with col_next:
            if st.button("✅ Next → Create Video", use_container_width=True, key="next_4"):
                st.session_state.step = 6
                st.session_state.running = True
                st.rerun()
        with col_regen:
            if st.button("🔄 Regenerate Voice", use_container_width=True, key="regen_4"):
                st.session_state.running = True
                st.rerun()

    # ── STEP 6: Video ──
    elif step == 6:
        st.markdown('<div class="step-badge">STEP 6 / 7 — Video Assembly</div>', unsafe_allow_html=True)
        vpath = st.session_state.video_path
        if vpath and os.path.exists(vpath):
            st.markdown("""
            <div class="preview-card">
                <h4>🎬 Final Video Preview</h4>
                <p style="color:#94a3b8; font-size:0.85rem;">Your assembled short with captions, voice, and background music.</p>
            </div>
            """, unsafe_allow_html=True)

            col_v, col_info = st.columns([2, 1])
            with col_v:
                st.video(vpath)
            with col_info:
                st.markdown(f"""
                <div class="preview-card">
                    <h4>📋 Summary</h4>
                    <p style="color:#e0e7ff; font-size:0.9rem; white-space:pre-wrap;">{st.session_state.shayari}</p>
                    <hr style="border-color:#374151;">
                    <p style="color:#94a3b8; font-size:0.8rem;">🏷️ {st.session_state.metadata.get('title', '') if st.session_state.metadata else ''}</p>
                </div>
                """, unsafe_allow_html=True)

                with open(vpath, "rb") as f:
                    st.download_button("💾 Download MP4", f, file_name=os.path.basename(vpath), mime="video/mp4", use_container_width=True)
        else:
            st.error("Video assembly failed — file not found.")

        if upload_toggle:
            col_next, col_regen = st.columns(2)
            with col_next:
                if st.button("✅ Next → Upload to YouTube", use_container_width=True, key="next_5"):
                    st.session_state.step = 7
                    st.session_state.running = True
                    st.rerun()
            with col_regen:
                if st.button("🔄 Regenerate Video", use_container_width=True, key="regen_5"):
                    st.session_state.running = True
                    st.rerun()
        else:
            st.success("🎉 Pipeline complete! Auto-upload is off.")
            if st.button("🔄 Regenerate Video", use_container_width=True, key="regen_5_no_upload"):
                st.session_state.running = True
                st.rerun()

    # ── STEP 7: Upload ──
    elif step == 7:
        st.markdown('<div class="step-badge">STEP 7 / 7 — YouTube Upload</div>', unsafe_allow_html=True)
        if st.session_state.uploaded:
            st.markdown("""
            <div class="preview-card" style="text-align:center;">
                <h2 style="color:#34d399;">🎉 Uploaded Successfully!</h2>
                <p style="color:#94a3b8; font-family:'Inter',sans-serif;">Your short has been published to YouTube.</p>
            </div>
            """, unsafe_allow_html=True)
            st.balloons()
        else:
            st.error("⚠️ Upload failed. Check your YouTube OAuth connection and try again.")
            if st.button("🔄 Retry Upload", use_container_width=True, key="regen_6"):
                st.session_state.running = True
                st.rerun()

# ── Pipeline Logs ────────────────────────────────────────────────────────
with st.expander("📄 Pipeline Logs", expanded=False):
    log_path = os.path.join(config.LOGS_DIR, "pipeline.log")
    if os.path.exists(log_path):
        with open(log_path, "r", encoding='utf-8') as f:
            logs = f.readlines()
            st.code("".join(logs[-30:]), language="python")
    else:
        st.write("No logs found yet.")
