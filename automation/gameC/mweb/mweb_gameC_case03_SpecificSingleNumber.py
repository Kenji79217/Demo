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
        frame.get_by_text("SpecificSingleNumber").click()
        frame.get_by_text("1x2.05").first.click()
        frame.get_by_text("2x2.05").first.click()
        frame.get_by_text("3x2.05").first.click()
        frame.get_by_text("4x2.05").first.click()
        frame.get_by_text("5x2.05").first.click()
        frame.get_by_text("6x2.05").first.click()
        
        frame.locator(".inline-flex > ._icon_r43se_2 > svg > path").first.click()
        frame.locator("rect").nth(1).click()
        frame.locator("rect").nth(2).click()
        frame.locator("rect").nth(3).click()
        expect(frame.get_by_text("Selected 6 betsTotal3,960")).to_be_visible()
        
        page.screenshot(path="mweb_gameC_case03_PASS_SpecificSingleNumber.png")

    except Exception as e:
        handle_test_failure(e, page, __file__)

    finally:
        context.close()
        browser.close()

with sync_playwright() as playwright:
    run(playwright)