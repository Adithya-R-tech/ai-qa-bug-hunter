import os
from playwright.sync_api import sync_playwright


def block_heavy(route):
    """Block heavy media/fonts to prevent OOM crashes on Streamlit Cloud."""
    if route.request.resource_type in ["media", "font"]:
        route.abort()
    else:
        route.continue_()


def run_browser_qa(url: str, output_dir: str = "outputs/screenshots"):
    os.makedirs(output_dir, exist_ok=True)
    desktop_path = os.path.join(output_dir, "desktop.png")
    mobile_path = os.path.join(output_dir, "mobile.png")

    console_errors = []
    failed_requests = []

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--disable-gpu",
                "--disable-extensions",
                "--disable-background-networking",
                "--mute-audio",
            ],
        )

        # --- Desktop View (1280x800) ---
        desktop_context = browser.new_context(viewport={"width": 1280, "height": 800})
        desktop_page = desktop_context.new_page()
        desktop_page.route("**/*", block_heavy)

        desktop_page.on(
            "console",
            lambda msg: console_errors.append(msg.text)
            if msg.type == "error"
            else None,
        )
        desktop_page.on(
            "response",
            lambda res: failed_requests.append(f"{res.status} - {res.url}")
            if res.status >= 400
            else None,
        )

        desktop_page.goto(url, wait_until="domcontentloaded", timeout=30000)
        desktop_page.wait_for_timeout(800)
        desktop_page.screenshot(path=desktop_path, full_page=False)

        total_links = desktop_page.locator("a").count()
        desktop_context.close()

        # --- Mobile View (390x844) ---
        mobile_context = browser.new_context(
            viewport={"width": 390, "height": 844},
            is_mobile=True,
            has_touch=True,
        )
        mobile_page = mobile_context.new_page()
        mobile_page.route("**/*", block_heavy)

        mobile_page.goto(url, wait_until="domcontentloaded", timeout=30000)
        mobile_page.wait_for_timeout(800)
        mobile_page.screenshot(path=mobile_path, full_page=False)

        mobile_overflow = mobile_page.evaluate(
            "document.documentElement.scrollWidth > document.documentElement.clientWidth"
        )
        mobile_context.close()
        browser.close()

    return {
        "url": url,
        "desktop_screenshot": desktop_path,
        "mobile_screenshot": mobile_path,
        "console_errors": list(set(console_errors)),
        "failed_requests": list(set(failed_requests)),
        "total_links": total_links,
        "mobile_overflow": mobile_overflow,
    }