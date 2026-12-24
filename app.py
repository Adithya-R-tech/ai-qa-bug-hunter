import os
import subprocess
import sys
import streamlit as st

from agent.browser import run_browser_qa
from agent.crawler import run_multipage_crawl
from agent.form_fuzzer import run_form_fuzzer
from agent.reporter import generate_report
from agent.vision_qa import analyze_ui_with_vision

# Page Configuration
st.set_page_config(
    page_title="BugHunter AI — Autonomous Website QA Agent",
    page_icon="🪲",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# Ensure Playwright Chromium is installed once on Streamlit Cloud
@st.cache_resource
def install_playwright():
    try:
        subprocess.run(
            [sys.executable, "-m", "playwright", "install", "chromium"],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    except Exception as e:
        st.warning(f"Playwright setup note: {e}")


install_playwright()

# Custom Dark Glassmorphism SaaS Styling
st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(circle at top left, #0f172a, #020617 65%);
        color: #f8fafc;
    }
    .hero-box {
        background: rgba(15, 23, 42, 0.72);
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-radius: 18px;
        padding: 36px 40px;
        margin-bottom: 24px;
        backdrop-filter: blur(12px);
        box-shadow: 0 20px 50px rgba(2, 6, 23, 0.6);
    }
    .status-badge {
        display: inline-block;
        background: rgba(56, 189, 248, 0.14);
        color: #38bdf8;
        border: 1px solid rgba(56, 189, 248, 0.35);
        padding: 5px 14px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        margin-bottom: 14px;
    }
    .hero-title {
        font-size: 2.3rem;
        font-weight: 800;
        color: #f8fafc;
        margin: 0 0 10px 0;
    }
    .hero-subtitle {
        font-size: 1.02rem;
        color: #cbd5e1;
        max-width: 780px;
        line-height: 1.6;
        margin: 0;
    }
    .step-card {
        background: rgba(15, 23, 42, 0.65);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 14px;
        padding: 20px 22px;
        height: 100%;
    }
    .step-label {
        color: #38bdf8;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        margin-bottom: 6px;
    }
    .step-title {
        color: #f1f5f9;
        font-size: 1.08rem;
        font-weight: 700;
        margin-bottom: 6px;
    }
    .step-desc {
        color: #94a3b8;
        font-size: 0.9rem;
        line-height: 1.5;
    }
    .metric-card {
        background: rgba(15, 23, 42, 0.75);
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 12px;
        padding: 18px 20px;
        text-align: left;
    }
    .metric-label {
        color: #94a3b8;
        font-size: 0.85rem;
        margin-bottom: 4px;
    }
    .metric-value {
        color: #f8fafc;
        font-size: 1.75rem;
        font-weight: 800;
    }
    div.stButton > button {
        background: linear-gradient(90deg, #0ea5e9, #3b82f6);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.65rem 1.4rem;
        font-weight: 700;
        font-size: 0.98rem;
        width: 100%;
        box-shadow: 0 0 20px rgba(14, 165, 233, 0.35);
    }
    div.stButton > button:hover {
        background: linear-gradient(90deg, #38bdf8, #60a5fa);
        color: white;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Hero Section
st.markdown(
    """
    <div class="hero-box">
        <div class="status-badge">● AUTONOMOUS QA ENGINE READY</div>
        <h1 class="hero-title">🪲 BugHunter AI — Autonomous Website QA Agent</h1>
        <p class="hero-subtitle">
            Paste any website link below. This AI agent acts like a real human software tester—it opens your site on Desktop &amp; Mobile,
            crawls internal pages for broken links, catches console errors, fuzz-tests forms with edge-case inputs, inspects the design using
            Gemini Vision AI, and generates a complete bug report automatically.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# 3-Step Cards
c1, c2, c3 = st.columns(3)
with c1:
    st.markdown(
        """
        <div class="step-card">
            <div class="step-label">STEP 1</div>
            <div class="step-title">Enter Website URL</div>
            <div class="step-desc">Give any public website link you want to test for errors, broken links, forms, or design bugs.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with c2:
    st.markdown(
        """
        <div class="step-card">
            <div class="step-label">STEP 2</div>
            <div class="step-title">Auto Crawl, UI &amp; Form Test</div>
            <div class="step-desc">Playwright captures screenshots, crawls up to 5 internal pages, catches console errors, and fuzzes input fields.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with c3:
    st.markdown(
        """
        <div class="step-card">
            <div class="step-label">STEP 3</div>
            <div class="step-title">AI Bug Report &amp; Fix Ideas</div>
            <div class="step-desc">Get severity-tagged UI/responsive bugs with practical fixes in a downloadable report.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.write("")

# URL Input Bar
col_input, col_btn = st.columns([4, 1])
with col_input:
    url = st.text_input(
        "Website URL to Test",
        value="https://example.com",
        placeholder="https://yourwebsite.com",
    )
with col_btn:
    st.write("")
    st.write("")
    start_scan = st.button("🚀 Start QA Scan")

st.caption("Tip: Always include `https://` at the beginning of the URL.")

# Run Scan Pipeline
if start_scan:
    if not url or not url.startswith(("http://", "https://")):
        st.error("Please enter a valid URL starting with https:// or http://")
        st.stop()

    with st.status("Running Autonomous QA Agent...", expanded=True) as status_box:
        st.write("🌐 Opening website on Desktop (1280×800) & Mobile (390×844)...")
        qa_data = run_browser_qa(url)

        st.write("🕸️ Crawling internal pages (up to 5 pages) for broken links...")
        crawl_data = run_multipage_crawl(url, max_pages=5)

        st.write("🧪 Fuzz-testing visible forms & input fields...")
        fuzz_data = run_form_fuzzer(url)

        st.write("🤖 Inspecting Desktop & Mobile screenshots with Gemini Vision AI...")
        visual_bugs = analyze_ui_with_vision(
            qa_data["desktop_screenshot"],
            qa_data["mobile_screenshot"],
            qa_data["url"],
        )

        st.write("📄 Generating QA Bug Report...")
        report_path = generate_report(qa_data, visual_bugs, fuzz_data)

        status_box.update(label="✅ QA Scan Completed!", state="complete", expanded=False)

    # Scan Summary Metrics
    st.subheader("Scan Summary")
    m1, m2, m3, m4, m5 = st.columns(5)
    with m1:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Console Errors</div>
                <div class="metric-value">{len(qa_data['console_errors'])}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Broken Requests</div>
                <div class="metric-value">{len(qa_data['failed_requests'])}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Pages Crawled</div>
                <div class="metric-value">{crawl_data['pages_scanned']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with m4:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Form Fields Found</div>
                <div class="metric-value">{fuzz_data['forms_found']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with m5:
        overflow_label = "Yes ⚠️" if qa_data["mobile_overflow"] else "No ✅"
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Mobile Overflow</div>
                <div class="metric-value">{overflow_label}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")

    # Result Tabs
    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "📋 AI Bug Report",
            "🖥️ Desktop vs Mobile Screenshots",
            "🧪 Form Fuzzer Results",
            "🕸️ Multi-Page Crawl",
        ]
    )

    with tab1:
        st.markdown(visual_bugs)
        if isinstance(report_path, (tuple, list)):
            report_file = report_path[0]
        else:
            report_file = report_path

        if isinstance(report_file, str) and os.path.exists(report_file):
            with open(report_file, "rb") as f:
                st.download_button(
                    label="📥 Download Full Bug Report",
                    data=f.read(),
                    file_name=os.path.basename(report_file),
                    mime="text/markdown",
                )

    with tab2:
        sc1, sc2 = st.columns([2, 1])
        with sc1:
            st.markdown("**Desktop View (1280×800)**")
            if os.path.exists(qa_data["desktop_screenshot"]):
                st.image(qa_data["desktop_screenshot"], use_container_width=True)
        with sc2:
            st.markdown("**Mobile View (390×844)**")
            if os.path.exists(qa_data["mobile_screenshot"]):
                st.image(qa_data["mobile_screenshot"], use_container_width=True)

    with tab3:
        st.info(fuzz_data.get("summary", "Form fuzzing completed."))
        if fuzz_data.get("tests_run"):
            st.dataframe(fuzz_data["tests_run"], use_container_width=True)
        else:
            st.write("No visible input fields or forms detected on this page.")

    with tab4:
        st.subheader(
            f"🕸️ Multi-Page Crawl Results ({crawl_data['pages_scanned']} pages scanned)"
        )
        if crawl_data["broken_links"]:
            st.error(f"Found {len(crawl_data['broken_links'])} broken link(s):")
            for bl in crawl_data["broken_links"]:
                st.write(f"- {bl}")
        else:
            st.success("✅ No broken internal links found across scanned pages!")

        st.dataframe(crawl_data["results"], use_container_width=True)