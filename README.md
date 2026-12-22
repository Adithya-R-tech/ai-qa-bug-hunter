# 🔍 BugHunter AI — Autonomous Website QA Agent

An autonomous AI-powered web QA and bug-hunting agent that tests any public website like a human software engineer. It captures **Desktop & Mobile** full-page screenshots, tracks console & network errors, fuzz-tests forms with edge-case inputs, inspects UI/UX issues using **Gemini Vision AI** (with actionable *How to Fix / Prevent* guidance), and generates a downloadable **Word (`.docx`)** report with embedded screenshots.

## ✨ Key Features
- **Dual-Viewport Testing:** Automatically scans websites on both **Desktop (1280×800)** and **Mobile (390×844)** viewports and detects horizontal overflow.
- **Console & Network Monitoring:** Captures JavaScript console errors and failed HTTP requests (4xx/5xx).
- **Gemini Vision UI/UX Inspector:** Identifies visual, alignment, contrast, and responsive bugs with severity tags (`[High]`, `[Medium]`, `[Low]`) and CSS/HTML fix recommendations.
- **Form Edge-Case Fuzzer:** Automatically detects visible input fields and tests whitespace-only values, invalid email formats, long text overflows (250+ chars), and special characters.
- **Professional Report Export:** Downloads a clean **`.docx` Word Report** containing findings, fuzzer results, and embedded Desktop/Mobile screenshots.

## 🛠️ Tech Stack
- **Frontend:** Streamlit (Glassmorphism + interactive cursor spotlight UI)
- **Browser Automation:** Playwright (Chromium)
- **AI Vision:** Google GenAI (`gemini-3.5-flash-lite`)
- **Reporting:** `python-docx`, Pillow

## 🚀 Local Setup
```bash
# 1. Clone the repository
git clone [https://github.com/Adithya-R-tech/ai-qa-bug-hunter.git](https://github.com/Adithya-R-tech/ai-qa-bug-hunter.git)
cd ai-qa-bug-hunter

# 2. Create & activate virtual environment
python -m venv venv
venv\Scripts\activate   # Windows

# 3. Install dependencies & Playwright browser
pip install -r requirements.txt
playwright install chromium

# 4. Add your Gemini API key
# Create a .env file in the root directory:
GEMINI_API_KEY=your_api_key_here

# 5. Run the app
streamlit run app.py