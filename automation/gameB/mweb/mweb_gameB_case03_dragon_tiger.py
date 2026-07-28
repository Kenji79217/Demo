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
        page.get_by_text("GameB 5min").click()

        
        frame = page.locator("iframe").content_frame
        frame.get_by_text("Dragon-Tiger").click()
        frame.get_by_text("Dragonx1.98").first.click()
        frame.get_by_text("Tigerx1.98").first.click()
        frame.get_by_text("Dragonx1.98").nth(1).click()
        frame.get_by_text("Tigerx1.98").nth(1).click()
        frame.get_by_text("Dragonx1.98").nth(2).click()
        frame.get_by_text("Tigerx1.98").nth(2).click()
        frame.get_by_text("Dragonx1.98").nth(3).click()
        frame.get_by_text("Tigerx1.98").nth(3).click()
        frame.get_by_text("Dragonx1.98").nth(4).click()
        frame.get_by_text("Tigerx1.98").nth(4).click()

        frame.locator(".inline-flex > ._icon_r43se_2 > svg > path").first.click()
        frame.locator("rect").nth(1).click()
        frame.locator("rect").nth(2).click()
        frame.locator("rect").nth(3).click()
        expect(frame.get_by_text("Selected 10 betsTotal6,600")).to_be_visible()
        
        
        page.screenshot(path="mweb_gameB_case03_PASS_dragon_tiger.png")

    except Exception as e:
        handle_test_failure(e, page, __file__)

    finally:
        context.close()
        browser.close()

with sync_playwright() as playwright:
    run(playwright)
        