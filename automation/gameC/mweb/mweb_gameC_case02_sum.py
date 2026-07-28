import re
import traceback
from playwright.sync_api import Playwright, sync_playwright, expect
from error_handler import handle_test_failure

def run(playwright: Playwright) -> None:
    browser = playwright.webkit.launch(headless=False)
    context = browser.new_context(
        **playwright.devices["iPhone 13 Pro"], 
        ignore_https_errors=True, 
        storage_state="../auth.json"
    )
    page = context.new_page()

    try:
        page.goto("https://your-app.example.com/m/home")

        page.locator("div:nth-child(2) > div:nth-child(2) > div > div > div > .css-175oi2r > svg").click()
        page.get_by_role("button", name="Game").click()
        page.locator("div:nth-child(4) > div > div > div > div > div:nth-child(2) > div > div > div > svg").click()
        page.locator("div:nth-child(3) > div > div > div > div:nth-child(2)").click()
        page.get_by_text("GameC 5min").click()
        
        frame = page.frame_locator("iframe")
        frame.get_by_text("Sum").click()
        frame.get_by_text("4x48").click()
        frame.get_by_text("5x25").click()
        frame.get_by_text("6x15").click()
        frame.get_by_text("7x10", exact=True).click()
        frame.get_by_text("8x7.2").click()
        frame.get_by_text("9x6.05").click()
        frame.get_by_text("10x5.6").click()
        frame.get_by_text("11x5.6").click()
        frame.get_by_text("12x8.4").click()
        
        frame.locator(".inline-flex > ._icon_r43se_2 > svg > path").first.click()
        frame.locator("rect").nth(1).click()
        frame.locator("rect").nth(2).click()
        frame.locator("rect").nth(3).click()
        expect(frame.get_by_text("Selected 14 betsTotal92,40")).to_be_visible()

        
        page.screenshot(path="mweb_gameC_case02_PASS_sum.png")

    except Exception as e:
        handle_test_failure(e, page, __file__)

    finally:
        context.close()
        browser.close()

with sync_playwright() as playwright:
    run(playwright)