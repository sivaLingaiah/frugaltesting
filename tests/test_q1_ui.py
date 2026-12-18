import asyncio
import json
import random
import time
from pathlib import Path

import pytest
from playwright.async_api import async_playwright, Error as PlaywrightError


BASE_URL = "http://127.0.0.1:8000"


# Custom asynchronous DOM state polling
async def poll_dom(page, condition, description, timeout=10):
    start = time.monotonic()

    while time.monotonic() - start < timeout:
        state = await page.evaluate("""
            () => ({
                busy: document.querySelector("#products")
                    ?.getAttribute("aria-busy"),
                skeleton: !!document.querySelector("#skeleton"),
                productVisible: !!document.querySelector("#product")
                    && !document.querySelector("#product").hidden
            })
        """)

        if condition(state):
            print(f"[PASS] {description}")
            return time.monotonic()

        await asyncio.sleep(0.01)

    raise AssertionError(f"Timeout waiting for: {description}")


async def main():

    Path("videos").mkdir(exist_ok=True)
    Path("screenshots").mkdir(exist_ok=True)

    async with async_playwright() as playwright:

        browser = await playwright.chromium.launch(
            headless=False
        )

        context = await browser.new_context(
            record_video_dir="videos",
            record_video_size={
                "width": 1280,
                "height": 720
            }
        )

        page = await context.new_page()

        try:

            # Browser error monitoring
            page.on(
                "pageerror",
                lambda error: print("[BROWSER ERROR]", error)
            )

            # 1. Inject randomized product API latency
            async def delay_products(route):

                delay = random.randint(3000, 6000)

                print(f"[LATENCY] Injecting {delay} ms delay")

                response = await route.fetch()

                await asyncio.sleep(delay / 1000)

                await route.fulfill(response=response)

                print("[NETWORK] Product response released")

            await page.route(
                "**/api/products",
                delay_products
            )

            # 2. Intercept and corrupt cart response
            corruption_detected = False

            async def corrupt_cart(route):

                nonlocal corruption_detected

                response = await route.fetch()
                payload = await response.json()

                payload["quantity"] = 1.5

                corruption_detected = True

                print(
                    "[MUTATOR] Injecting corrupted quantity:",
                    1.5
                )

                await route.fulfill(
                    status=response.status,
                    content_type="application/json",
                    body=json.dumps(payload)
                )

            await page.route(
                "**/api/cart/quantity",
                corrupt_cart
            )

            # 3. Open shopping website
            print("\n[STEP 1] Opening shopping website")

            await page.goto(
                BASE_URL + "/storefront.html",
                wait_until="domcontentloaded"
            )

            # 4. Detect loading state and skeleton
            await poll_dom(
                page,
                lambda s: (
                    s["busy"] == "true"
                    and s["skeleton"]
                ),
                "aria-busy=true and skeleton detected"
            )

            # 5. Detect skeleton disappearance
            skeleton_gone_at = await poll_dom(
                page,
                lambda s: (
                    s["busy"] == "false"
                    and not s["skeleton"]
                    and s["productVisible"]
                ),
                "Skeleton disappeared and product loaded"
            )

            # 6. Rapid double click
            print("\n[STEP 2] Testing rapid double click")

            max_retries = 3
            click_success = False

            for attempt in range(1, max_retries + 1):

                try:

                    elapsed = (
                        time.monotonic() - skeleton_gone_at
                    ) * 1000

                    if attempt == 1 and elapsed > 100:
                        raise AssertionError(
                            "Could not start click within 100 ms"
                        )

                    print(
                        f"[CLICK] Attempt {attempt}, "
                        f"elapsed {elapsed:.2f} ms"
                    )

                    size_button = page.locator(
                        'button.size[data-size="M"]'
                    )

                    await size_button.dblclick(
                        delay=30,
                        timeout=1500
                    )

                    click_success = True

                    print("[PASS] Double click completed")

                    break

                except PlaywrightError as error:

                    print("[RETRY] Click failed:", error)

                    if attempt == max_retries:
                        print("[CIRCUIT BREAKER] OPEN")
                        raise

            assert click_success, "Size selection failed"

            await page.locator("#add-cart").click()

            assert await page.locator("#cart").is_visible()

            print("[PASS] Product added to cart")

            # 7. Trigger corrupted cart response
            print("\n[STEP 3] Testing cart response mutation")

            async with page.expect_response(
                "**/api/cart/quantity"
            ) as response_info:

                await page.locator("#update-cart").click()

            cart_response = await response_info.value

            print(
                "[API] Cart response received:",
                cart_response.status
            )

            assert corruption_detected, (
                "Cart response was not corrupted"
            )

            # 8. Verify frontend behavior
            status = await page.locator(
                "#cart-status"
            ).inner_text()

            assert "1.5" in status

            print(
                "[HIGH RISK] Frontend accepted and displayed "
                "an invalid fractional quantity."
            )

            print("\n========== Q1 TEST FINISHED ==========")

            # Screenshot
            await page.screenshot(
                path="screenshots/q1_final.png",
                full_page=True
            )

        finally:

            # Close context to finalize video
            await context.close()

            await browser.close()

            print(
                "\n[VIDEO] Recording finalized in videos folder"
            )


@pytest.mark.asyncio
async def test_q1_ui():
    await main()


if __name__ == "__main__":
    asyncio.run(main())