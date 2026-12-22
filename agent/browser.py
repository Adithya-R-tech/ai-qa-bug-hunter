from playwright.sync_api import sync_playwright
import os

def run_browser_qa(url: str, output_dir: str = "outputs/screenshots"):
    os.makedirs(output_dir, exist_ok=True)
    console_errors = []
    failed_requests = []
    desktop_path = os.path.join(output_dir, "desktop_view.png")
    mobile_path = os.path.join(output_dir, "mobile_view.png")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        # --- 1. DESKTOP VIEW (1280x800) ---
        desktop_page = browser.new_page(viewport={"width": 1280, "height": 800})
        desktop_page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        desktop_page.on("response", lambda res: failed_requests.append(f"{res.status} - {res.url}") if res.status >= 400 else None)

        desktop_page.goto(url, wait_until="networkidle", timeout=30000)
        desktop_page.screenshot(path=desktop_path, full_page=True)
        links = desktop_page.locator("a[href]").evaluate_all("els => els.map(e => e.href)")
        desktop_page.close()

        # --- 2. MOBILE VIEW (iPhone size: 390x844) ---
        mobile_page = browser.new_page(
            viewport={"width": 390, "height": 844},
            is_mobile=True,
            has_touch=True
        )
        mobile_page.goto(url, wait_until="networkidle", timeout=30000)
        mobile_page.screenshot(path=mobile_path, full_page=True)

        # Check horizontal scroll overflow on mobile
        has_horizontal_overflow = mobile_page.evaluate(
            "document.documentElement.scrollWidth > document.documentElement.clientWidth"
        )
        mobile_page.close()
        browser.close()

    return {
        "url": url,
        "desktop_screenshot": desktop_path,
        "mobile_screenshot": mobile_path,
        "console_errors": console_errors,
        "failed_requests": failed_requests,
        "total_links": len(links),
        "mobile_overflow": has_horizontal_overflow
    }