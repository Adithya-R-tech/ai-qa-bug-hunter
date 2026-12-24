import subprocess
import sys
import streamlit as st
import streamlit.components.v1 as components
from agent.browser import run_browser_qa
from agent.vision_qa import analyze_ui_with_vision
from agent.form_fuzzer import run_form_fuzzer
from agent.reporter import generate_report, generate_docx_report

st.set_page_config(
    page_title="BugHunter AI — Autonomous Website QA",
    page_icon="🔍",
    layout="wide"
)

# --- CLOUD DEPLOYMENT: Auto-install Playwright Chromium ---
@st.cache_resource
def install_playwright():
    subprocess.run(
        [sys.executable, "-m", "playwright", "install", "chromium"],
        check=True
    )

install_playwright()

# --- INTERACTIVE CURSOR SPOTLIGHT GLOW (Injected into Parent DOM) ---
components.html("""
<script>
(function() {
    const parentDoc = window.parent.document;
    if (parentDoc.getElementById('cursor-spotlight-glow')) return;

    const glow = parentDoc.createElement('div');
    glow.id = 'cursor-spotlight-glow';
    glow.style.position = 'fixed';
    glow.style.top = '0';
    glow.style.left = '0';
    glow.style.width = '520px';
    glow.style.height = '520px';
    glow.style.borderRadius = '50%';
    glow.style.pointerEvents = 'none';
    glow.style.zIndex = '0';
    glow.style.transform = 'translate(-50%, -50%)';
    glow.style.background = 'radial-gradient(circle, rgba(56, 189, 248, 0.16) 0%, rgba(139, 92, 246, 0.08) 38%, transparent 70%)';
    glow.style.transition = 'opacity 0.3s ease';
    glow.style.opacity = '0';
    parentDoc.body.appendChild(glow);

    let mouseX = 0, mouseY = 0, currentX = 0, currentY = 0;

    parentDoc.addEventListener('mousemove', (e) => {
        mouseX = e.clientX;
        mouseY = e.clientY;
        glow.style.opacity = '1';
    });

    parentDoc.addEventListener('mouseleave', () => {
        glow.style.opacity = '0';
    });

    function animate() {
        currentX += (mouseX - currentX) * 0.12;
        currentY += (mouseY - currentY) * 0.12;
        glow.style.left = currentX + 'px';
        glow.style.top = currentY + 'px';
        requestAnimationFrame(animate);
    }
    animate();
})();
</script>
""", height=0)

# --- CREATIVE SAAS CSS (Cyber Grid + Glassmorphism + Hover Accents) ---
st.markdown("""
<style>
    /* 1. Deep Obsidian + Subtle Grid Background */
    .stApp {
        background-color: #030712;
        background-image:
            radial-gradient(at 15% 10%, rgba(56, 189, 248, 0.12) 0px, transparent 45%),
            radial-gradient(at 85% 15%, rgba(139, 92, 246, 0.12) 0px, transparent 45%),
            radial-gradient(at 50% 95%, rgba(16, 185, 129, 0.08) 0px, transparent 45%),
            linear-gradient(rgba(255, 255, 255, 0.03) 1px, transparent 1px),
            linear-gradient(90deg, rgba(255, 255, 255, 0.03) 1px, transparent 1px);
        background-size: 100% 100%, 100% 100%, 100% 100%, 44px 44px, 44px 44px;
        background-attachment: fixed;
    }

    header[data-testid="stHeader"] {
        background: transparent;
    }

    /* Keep content above spotlight glow */
    .block-container {
        position: relative;
        z-index: 1;
        padding-top: 2rem;
    }

    /* 2. Status Badge */
    .live-badge {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 5px 14px;
        border-radius: 999px;
        background: rgba(56, 189, 248, 0.1);
        border: 1px solid rgba(56, 189, 248, 0.3);
        color: #7dd3fc;
        font-size: 0.78rem;
        font-weight: 600;
        letter-spacing: 0.04em;
        margin-bottom: 1rem;
    }
    .pulse-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background-color: #38bdf8;
        box-shadow: 0 0 10px #38bdf8;
        animation: pulse 1.8s infinite;
    }
    @keyframes pulse {
        0%, 100% { opacity: 1; transform: scale(1); }
        50% { opacity: 0.4; transform: scale(0.85); }
    }

    /* 3. Glassmorphism Hero Box */
    .hero-box {
        background: rgba(15, 23, 42, 0.62);
        backdrop-filter: blur(18px);
        -webkit-backdrop-filter: blur(18px);
        padding: 2.3rem 2.5rem;
        border-radius: 22px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 24px 60px rgba(0, 0, 0, 0.5), inset 0 1px 0 rgba(255, 255, 255, 0.08);
        margin-bottom: 1.5rem;
        transition: border-color 0.3s ease;
    }
    .hero-box:hover {
        border-color: rgba(56, 189, 248, 0.4);
    }
    .hero-title {
        font-size: 2.5rem;
        font-weight: 800;
        background: linear-gradient(90deg, #ffffff 0%, #38bdf8 50%, #a78bfa 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.6rem;
        line-height: 1.2;
    }
    .hero-sub {
        font-size: 1.05rem;
        color: #cbd5e1;
        line-height: 1.65;
        max-width: 820px;
        margin-bottom: 0;
    }

    /* 4. Interactive Step Cards */
    .step-card {
        background: rgba(17, 24, 39, 0.55);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 1.3rem 1.4rem;
        height: 100%;
        transition: all 0.25s ease;
    }
    .step-card:hover {
        border-color: rgba(139, 92, 246, 0.5);
        transform: translateY(-4px);
        box-shadow: 0 14px 34px rgba(56, 189, 248, 0.14);
    }
    .step-num {
        color: #38bdf8;
        font-weight: 700;
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }
    .step-title {
        color: #f8fafc;
        font-weight: 700;
        font-size: 1.08rem;
        margin: 0.35rem 0;
    }
    .step-desc {
        color: #94a3b8;
        font-size: 0.9rem;
        line-height: 1.5;
        margin: 0;
    }

    /* 5. Glowing Primary Button */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #0ea5e9 0%, #6366f1 100%);
        border: none;
        border-radius: 12px;
        font-weight: 600;
        padding: 0.55rem 1.2rem;
        box-shadow: 0 0 22px rgba(14, 165, 233, 0.35);
        transition: all 0.2s ease;
    }
    div.stButton > button[kind="primary"]:hover {
        box-shadow: 0 0 32px rgba(99, 102, 241, 0.65);
        transform: translateY(-2px);
    }

    /* 6. Glassy Metric Cards */
    div[data-testid="stMetric"] {
        background: rgba(17, 24, 39, 0.58);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.09);
        border-radius: 14px;
        padding: 1rem 1.2rem;
        transition: border-color 0.25s ease;
    }
    div[data-testid="stMetric"]:hover {
        border-color: rgba(56, 189, 248, 0.45);
    }

    /* 7. Input Field Focus Glow */
    div[data-testid="stTextInput"] input {
        background-color: rgba(15, 23, 42, 0.85);
        border: 1px solid rgba(255, 255, 255, 0.14);
        border-radius: 12px;
        color: #f8fafc;
        padding: 0.65rem 1rem;
    }
    div[data-testid="stTextInput"] input:focus {
        border-color: #38bdf8;
        box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.22);
    }
</style>
""", unsafe_allow_html=True)

# --- HERO SECTION ---
st.markdown("""
<div class="hero-box">
    <div class="live-badge"><span class="pulse-dot"></span> AUTONOMOUS QA ENGINE READY</div>
    <div class="hero-title">🔍 BugHunter AI — Autonomous Website QA Agent</div>
    <p class="hero-sub">
        Paste any website link below. This AI agent acts like a real human software tester—it opens your site on
        <b>Desktop & Mobile</b>, catches broken links and console errors, fuzz-tests forms with edge-case inputs,
        inspects the design using <b>Gemini Vision AI</b>, and generates a complete Word bug report automatically.
    </p>
</div>
""", unsafe_allow_html=True)

# --- HOW IT WORKS ---
c1, c2, c3 = st.columns(3)
with c1:
    st.markdown("""
    <div class="step-card">
        <div class="step-num">Step 1</div>
        <div class="step-title">Enter Website URL</div>
        <p class="step-desc">Give any public website link you want to test for errors, forms, or design bugs.</p>
    </div>
    """, unsafe_allow_html=True)
with c2:
    st.markdown("""
    <div class="step-card">
        <div class="step-num">Step 2</div>
        <div class="step-title">Auto Desktop, Mobile & Form Test</div>
        <p class="step-desc">Playwright captures full-page screenshots, catches console errors, and fuzzes input fields.</p>
    </div>
    """, unsafe_allow_html=True)
with c3:
    st.markdown("""
    <div class="step-card">
        <div class="step-num">Step 3</div>
        <div class="step-title">AI Bug Report & Fix Ideas</div>
        <p class="step-desc">Get severity-tagged UI/responsive bugs with practical fixes in a downloadable Word (.docx) report.</p>
    </div>
    """, unsafe_allow_html=True)

st.write("")

# --- INPUT SECTION ---
col_input, col_btn = st.columns([4, 1], vertical_alignment="bottom")
with col_input:
    url = st.text_input(
        "Website URL to Test",
        value="https://example.com",
        placeholder="https://your-website.com"
    )
with col_btn:
    scan_clicked = st.button("🚀 Start QA Scan", use_container_width=True, type="primary")

st.caption("Tip: Always include `https://` at the beginning of the URL.")

# --- SCAN EXECUTION ---
if scan_clicked:
    if not url.startswith(("http://", "https://")):
        st.error("Please enter a valid URL starting with `https://` or `http://`.")
        st.stop()

    with st.status("Running Autonomous QA Agent...", expanded=True) as status:
        st.write("🌐 Opening website on Desktop (1280×800) & Mobile (390×844)...")
        qa_data = run_browser_qa(url)

        st.write("👁️ Inspecting Desktop & Mobile screenshots with Gemini Vision AI...")
        visual_bugs = analyze_ui_with_vision(
            qa_data["desktop_screenshot"],
            qa_data["mobile_screenshot"],
            url
        )

        st.write("🧪 Testing forms & inputs with edge-case payloads...")
        fuzz_data = run_form_fuzzer(url)

        st.write("📋 Compiling final bug report...")
        report_path, report_md = generate_report(qa_data, visual_bugs, fuzz_data)
        status.update(label="✅ QA Scan Completed!", state="complete", expanded=False)

    # --- SUMMARY METRICS ---
    st.subheader("Scan Summary")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Console Errors", len(qa_data["console_errors"]))
    m2.metric("Broken Requests", len(qa_data["failed_requests"]))
    m3.metric("Form Fields Found", fuzz_data["forms_found"])
    m4.metric("Mobile Overflow", "Yes ⚠️" if qa_data["mobile_overflow"] else "No ✅")

    st.write("")

    # --- TABBED RESULTS ---
    tab_report, tab_screens, tab_fuzz = st.tabs([
        "📋 AI Bug Report",
        "📱 Desktop vs Mobile Screenshots",
        "🧪 Form Fuzzer Results"
    ])

    with tab_report:
        st.markdown(report_md)
        docx_bytes = generate_docx_report(qa_data, visual_bugs, fuzz_data)
        st.download_button(
            "⬇️ Download Bug Report (.docx)",
            data=docx_bytes,
            file_name="bughunter_qa_report.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            type="primary"
        )

    with tab_screens:
        sc1, sc2 = st.columns([2, 1])
        with sc1:
            st.markdown("#### Desktop View (1280×800)")
            st.image(qa_data["desktop_screenshot"], use_container_width=True)
        with sc2:
            st.markdown("#### Mobile View (390×844)")
            st.image(qa_data["mobile_screenshot"], use_container_width=True)

    with tab_fuzz:
        st.markdown(f"### {fuzz_data['summary']}")
        if fuzz_data["tests_run"]:
            st.dataframe(fuzz_data["tests_run"], use_container_width=True)
        else:
            st.info("No visible forms/inputs were found on this page to fuzz.")