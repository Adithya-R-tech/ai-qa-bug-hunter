import os
from PIL import Image
from google import genai
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def analyze_ui_with_vision(desktop_path: str, mobile_path: str, url: str):
    desktop_img = Image.open(desktop_path)
    mobile_img = Image.open(mobile_path)

    prompt = f"""
    You are a Senior QA & Responsive UI Engineer inspecting {url}.
    I have provided two full-page screenshots:
    - Image 1: Desktop View (1280x800)
    - Image 2: Mobile View (390x844)

    Inspect BOTH carefully and return a clean, well-structured report with two sections:

    ### Desktop UI Issues (1280x800)
    Check for overlapping text/buttons, broken images, poor contrast, spacing/alignment bugs.

    ### Mobile Responsive Issues (390x844)
    Check for cut-off elements, text too small to read, cramped buttons, horizontal overflow, or bad stacking.

    For EVERY bug you find, format it EXACTLY like this:
    - **[Severity]** **Bug Title:** Clear description of what is wrong and where.
      - *How to Fix / Prevent:* Give 1–2 practical, specific frontend/CSS/HTML fixes (e.g., flexbox/grid properties, media queries, min-height, contrast ratio, padding, touch target >= 44px) so a developer can fix it immediately.

    Keep severity tags as **[High]**, **[Medium]**, or **[Low]**.
    Keep it concise and actionable. If a view has no bugs, clearly state that.
    """
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[desktop_img, mobile_img, prompt]
    )
    return response.text