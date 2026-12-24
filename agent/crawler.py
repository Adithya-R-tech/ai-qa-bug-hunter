from urllib.parse import urljoin, urlparse
from playwright.sync_api import sync_playwright


def block_heavy(route):
    """Block media/fonts/images to keep crawling super fast and RAM-safe."""
    if route.request.resource_type in ["media", "font", "image"]:
        route.abort()
    else:
        route.continue_()


def run_multipage_crawl(start_url: str, max_pages: int = 5):
    """Crawls internal links on the same domain and checks status codes, titles, and console errors."""
    parsed_start = urlparse(start_url)
    base_domain = parsed_start.netloc.replace("www.", "")

    visited = set()
    to_visit = [start_url]
    page_results = []
    broken_links = []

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
        context = browser.new_context(viewport={"width": 1280, "height": 800})
        page = context.new_page()
        page.route("**/*", block_heavy)

        while to_visit and len(visited) < max_pages:
            current_url = to_visit.pop(0)
            if current_url in visited:
                continue
            visited.add(current_url)

            console_errors = []
            page.on(
                "console",
                lambda msg: console_errors.append(msg.text)
                if msg.type == "error"
                else None,
            )

            try:
                response = page.goto(
                    current_url, wait_until="domcontentloaded", timeout=20000
                )
                status = response.status if response else 0
                title = (page.title() or "").strip()

                result = {
                    "url": current_url,
                    "status": status,
                    "title": title if title else "Missing Title",
                    "console_errors": len(set(console_errors)),
                    "is_broken": status >= 400 or status == 0,
                }
                page_results.append(result)

                if result["is_broken"]:
                    broken_links.append(f"{status} — {current_url}")

                # Discover internal links only from the first page to stay fast
                if len(visited) == 1:
                    raw_links = page.evaluate(
                        "() => Array.from(document.querySelectorAll('a[href]')).map(a => a.getAttribute('href'))"
                    )
                    for href in raw_links:
                        if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
                            continue
                        full_url = urljoin(current_url, href).split("#")[0]
                        parsed = urlparse(full_url)
                        domain = parsed.netloc.replace("www.", "")
                        if (
                            parsed.scheme in ["http", "https"]
                            and domain == base_domain
                            and full_url not in visited
                            and full_url not in to_visit
                        ):
                            to_visit.append(full_url)

            except Exception as e:
                page_results.append(
                    {
                        "url": current_url,
                        "status": 0,
                        "title": "Failed to load",
                        "console_errors": 0,
                        "is_broken": True,
                        "error": str(e)[:120],
                    }
                )
                broken_links.append(f"Timeout/Error — {current_url}")

            page.remove_listener("console", lambda msg: None)

        context.close()
        browser.close()

    return {
        "pages_scanned": len(page_results),
        "broken_links": broken_links,
        "results": page_results,
    }