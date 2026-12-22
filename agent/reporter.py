import os
from datetime import datetime
from io import BytesIO
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH


def generate_report(
    qa_data: dict,
    visual_bugs: str,
    fuzz_data: dict = None,
    output_dir: str = "outputs/reports",
):
    """Generates and saves a Markdown (.md) QA & Bug-Hunter report."""
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = os.path.join(output_dir, f"qa_report_{timestamp}.md")

    overflow_status = (
        "Detected (horizontal scroll found!)"
        if qa_data["mobile_overflow"]
        else "Passed (no horizontal overflow)"
    )

    report_content = f"""# AI QA & Bug-Hunter Report
**Target URL:** {qa_data['url']}  
**Scan Date:** {datetime.now().strftime("%Y-%m-%d %H:%M")}  
**Total Links Found:** {qa_data['total_links']}  
**Mobile Overflow Check:** {overflow_status}

## 1. Console Errors ({len(qa_data['console_errors'])})
"""
    if qa_data["console_errors"]:
        for err in qa_data["console_errors"]:
            report_content += f"- `{err}`\n"
    else:
        report_content += "- No console errors detected.\n"

    report_content += (
        f"\n## 2. Broken Links / Failed Requests ({len(qa_data['failed_requests'])})\n"
    )
    if qa_data["failed_requests"]:
        for req in qa_data["failed_requests"]:
            report_content += f"- `{req}`\n"
    else:
        report_content += "- No broken requests detected.\n"

    report_content += f"\n## 3. AI Visual & Responsive Analysis\n{visual_bugs}\n"

    if fuzz_data:
        report_content += (
            f"\n## 4. Form Edge-Case Fuzzing ({fuzz_data['forms_found']} fields found)\n"
        )
        report_content += f"{fuzz_data['summary']}\n\n"
        for t in fuzz_data["tests_run"]:
            report_content += (
                f"- **[{t['status']}]** `{t['field']}` ({t['test']}): {t['note']}\n"
            )

    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_content)

    return report_path, report_content


def generate_docx_report(
    qa_data: dict, visual_bugs: str, fuzz_data: dict = None
) -> bytes:
    """Generates a downloadable Word (.docx) bug report with embedded screenshots."""
    doc = Document()

    # Title
    title = doc.add_heading("AI Website QA & Bug-Hunter Report", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT

    # Metadata
    meta = doc.add_paragraph()
    meta.add_run("Target URL: ").bold = True
    meta.add_run(f"{qa_data['url']}\n")
    meta.add_run("Scan Date: ").bold = True
    meta.add_run(f"{datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
    meta.add_run("Total Links Found: ").bold = True
    meta.add_run(f"{qa_data['total_links']}\n")
    meta.add_run("Mobile Overflow Check: ").bold = True
    overflow_text = (
        "Detected (horizontal scroll found!)"
        if qa_data["mobile_overflow"]
        else "Passed (no horizontal overflow)"
    )
    meta.add_run(overflow_text)

    # 1. Console Errors
    doc.add_heading(
        f"1. Console Errors ({len(qa_data['console_errors'])})", level=1
    )
    if qa_data["console_errors"]:
        for err in qa_data["console_errors"]:
            doc.add_paragraph(err, style="List Bullet")
    else:
        doc.add_paragraph("No console errors detected.")

    # 2. Broken Links / Failed Requests
    doc.add_heading(
        f"2. Broken Links / Failed Requests ({len(qa_data['failed_requests'])})",
        level=1,
    )
    if qa_data["failed_requests"]:
        for req in qa_data["failed_requests"]:
            doc.add_paragraph(req, style="List Bullet")
    else:
        doc.add_paragraph("No broken requests detected.")

    # 3. AI Visual & Responsive Analysis
    doc.add_heading("3. AI Visual & Responsive Analysis", level=1)
    for line in visual_bugs.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("###"):
            doc.add_heading(stripped.replace("###", "").strip(), level=2)
        elif stripped.startswith("- ") or stripped.startswith("* "):
            clean_text = stripped[2:].replace("**", "").replace("*", "")
            doc.add_paragraph(clean_text, style="List Bullet")
        else:
            clean_text = stripped.replace("**", "").replace("*", "")
            doc.add_paragraph(clean_text)

    # 4. Form Edge-Case Fuzzing
    if fuzz_data:
        doc.add_heading(
            f"4. Form Edge-Case Fuzzing ({fuzz_data['forms_found']} fields found)",
            level=1,
        )
        doc.add_paragraph(fuzz_data["summary"])
        for t in fuzz_data["tests_run"]:
            doc.add_paragraph(
                f"[{t['status']}] {t['field']} ({t['test']}): {t['note']}",
                style="List Bullet",
            )

    # 5. Embedded Screenshots
    doc.add_page_break()
    doc.add_heading("5. Captured Screenshots", level=1)

    if os.path.exists(qa_data["desktop_screenshot"]):
        doc.add_heading("Desktop View (1280x800)", level=2)
        doc.add_picture(qa_data["desktop_screenshot"], width=Inches(6.2))

    if os.path.exists(qa_data["mobile_screenshot"]):
        doc.add_heading("Mobile View (390x844)", level=2)
        doc.add_picture(qa_data["mobile_screenshot"], width=Inches(2.8))

    # Save to memory buffer for Streamlit download
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()