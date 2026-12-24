from playwright.sync_api import sync_playwright


def run_form_fuzzer(url: str):
    """Automatically detects forms/inputs and tests them with edge-case payloads."""
    results = []
    console_errors_during_fuzz = []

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
        page = browser.new_page(viewport={"width": 1280, "height": 800})

        page.on(
            "console",
            lambda msg: console_errors_during_fuzz.append(msg.text)
            if msg.type == "error"
            else None,
        )

        page.goto(url, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(800)

        # Find visible text/email/search/password inputs and textareas
        inputs = page.locator(
            "input:visible:not([type='hidden']):not([type='submit']):not([type='button']):not([type='checkbox']):not([type='radio']), textarea:visible"
        )
        input_count = inputs.count()

        if input_count == 0:
            browser.close()
            return {
                "forms_found": 0,
                "tests_run": [],
                "console_errors": [],
                "summary": "No visible input fields or forms detected on this page.",
            }

        # Test up to first 5 visible inputs to keep scan fast
        max_inputs = min(input_count, 5)
        for i in range(max_inputs):
            el = inputs.nth(i)
            input_type = (el.get_attribute("type") or "text").lower()
            placeholder = (
                el.get_attribute("placeholder")
                or el.get_attribute("name")
                or f"Field #{i+1}"
            )

            # 1. Empty / Whitespace test
            try:
                el.fill("   ")
                val = el.input_value()
                results.append(
                    {
                        "field": placeholder,
                        "type": input_type,
                        "test": "Whitespace-only Input",
                        "status": "Warning" if val == "   " else "Passed",
                        "note": "Accepts spaces without trimming."
                        if val == "   "
                        else "Handles whitespace cleanly.",
                    }
                )
            except Exception as e:
                results.append(
                    {
                        "field": placeholder,
                        "type": input_type,
                        "test": "Whitespace-only Input",
                        "status": "Error",
                        "note": str(e)[:120],
                    }
                )

            # 2. Invalid Email format test (if email field)
            if input_type == "email" or "email" in placeholder.lower():
                try:
                    el.fill("invalid-email-123")
                    is_valid = el.evaluate("e => e.checkValidity()")
                    results.append(
                        {
                            "field": placeholder,
                            "type": input_type,
                            "test": "Invalid Email Format",
                            "status": "Bug" if is_valid else "Passed",
                            "note": "Field accepted 'invalid-email-123' without HTML5 validation!"
                            if is_valid
                            else "Properly rejected invalid email format.",
                        }
                    )
                except Exception:
                    pass

            # 3. Long Text (250+ chars) overflow test
            try:
                long_text = "A" * 250
                el.fill(long_text)
                max_len = el.get_attribute("maxlength")
                actual_len = len(el.input_value())
                results.append(
                    {
                        "field": placeholder,
                        "type": input_type,
                        "test": "Long Text (250 chars)",
                        "status": "Warning"
                        if (actual_len >= 250 and not max_len)
                        else "Passed",
                        "note": "No maxlength limit set (accepts 250+ chars)."
                        if (actual_len >= 250 and not max_len)
                        else f"Handled safely (maxlength={max_len}).",
                    }
                )
            except Exception:
                pass

            # 4. Special Characters test
            try:
                el.fill("!@#$%^&*()<script>test</script>")
                results.append(
                    {
                        "field": placeholder,
                        "type": input_type,
                        "test": "Special Characters / Script Tag",
                        "status": "Passed",
                        "note": "Input accepted safely without immediate client-side crash.",
                    }
                )
            except Exception as e:
                results.append(
                    {
                        "field": placeholder,
                        "type": input_type,
                        "test": "Special Characters / Script Tag",
                        "status": "Bug",
                        "note": f"Crash/error on special chars: {str(e)[:120]}",
                    }
                )

        browser.close()

    return {
        "forms_found": input_count,
        "tests_run": results,
        "console_errors": console_errors_during_fuzz,
        "summary": f"Tested {max_inputs} visible input field(s) out of {input_count} found.",
    }