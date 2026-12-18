
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE_URL = "http://127.0.0.1:8000/storefront.html"

SCREENSHOT_DIR = Path("screenshots")
BASELINE = SCREENSHOT_DIR / "baseline_storefront.png"


def test_capture_baseline():
    SCREENSHOT_DIR.mkdir(exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        page = browser.new_page(
            viewport={"width": 1366, "height": 768}
        )

        page.goto(BASE_URL)

        # Wait until products finish loading
        page.locator("#product").wait_for(
            state="visible",
            timeout=10000
        )

        # Capture the original website appearance
        page.screenshot(
            path=str(BASELINE),
            full_page=True
        )

        browser.close()

    assert BASELINE.exists()

    print("Visual baseline screenshot created!")
    print("Saved at:", BASELINE)


def test_visual_comparison():
    from PIL import Image, ImageChops

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        page = browser.new_page(
            viewport={"width": 1366, "height": 768}
        )

        page.goto(BASE_URL)

        page.locator("#product").wait_for(
            state="visible",
            timeout=10000
        )

        current_screenshot = SCREENSHOT_DIR / "current_storefront.png"

        page.screenshot(
            path=str(current_screenshot),
            full_page=True
        )

        browser.close()

    baseline = Image.open(BASELINE).convert("RGB")
    current = Image.open(current_screenshot).convert("RGB")

    assert baseline.size == current.size, "Screenshot dimensions changed!"

    difference = ImageChops.difference(baseline, current)

    difference_path = SCREENSHOT_DIR / "visual_difference.png"
    difference.save(difference_path)

    difference_pixels = sum(
        1 for pixel in difference.get_flattened_data()
        if pixel != (0, 0, 0)
    )

    print("Different pixels:", difference_pixels)

    assert difference_pixels == 0, "Visual regression detected!"

    print("Visual comparison passed!")


def test_ui_elements_visibility():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        page.goto(BASE_URL)

        # Wait for products to load
        page.locator("#product").wait_for(
            state="visible",
            timeout=10000
        )

        # Check product elements
        assert page.locator("#product").is_visible()
        assert page.locator("#selected-size").is_visible()
        assert page.locator("#add-cart").is_visible()

        # Check size buttons
        assert page.locator("button.size").count() == 3

        # Select size M
        page.locator('button.size[data-size="M"]').click()

        # Add product to cart
        page.locator("#add-cart").click()

        # Wait for cart to become visible
        page.locator("#cart").wait_for(
            state="visible",
            timeout=5000
        )

        assert page.locator("#update-cart").is_visible()

        print("All important UI elements are visible!")

        browser.close()


def test_responsive_design():
    viewports = [
        {"width": 1366, "height": 768},
        {"width": 768, "height": 1024},
        {"width": 375, "height": 812}
    ]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        for viewport in viewports:
            page = browser.new_page(
                viewport=viewport
            )

            page.goto(BASE_URL)

            page.locator("#product").wait_for(
                state="visible",
                timeout=10000
            )

            assert page.locator("#product").is_visible()
            assert page.locator("#add-cart").is_visible()

            print(
                f"Passed viewport: "
                f"{viewport['width']}x{viewport['height']}"
            )

            page.close()

        browser.close()


def test_browser_console_errors():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        console_errors = []
        page_errors = []

        page.on(
            "console",
            lambda message: console_errors.append(message.text)
            if message.type == "error" else None
        )

        page.on(
            "pageerror",
            lambda error: page_errors.append(str(error))
        )

        page.goto(BASE_URL)

        page.locator("#product").wait_for(
            state="visible",
            timeout=10000
        )

        assert len(console_errors) == 0, console_errors
        assert len(page_errors) == 0, page_errors

        print("Browser console errors:", console_errors)
        print("JavaScript errors:", page_errors)
        print("Browser error test passed!")

        browser.close()
