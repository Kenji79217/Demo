import re
import traceback
from playwright.sync_api import Playwright, sync_playwright, expect
from error_handler import handle_test_failure

def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context(
        ignore_https_errors=True, 
        storage_state="../../auth.json"
    )
    page = context.new_page()

    try:
        page.goto("https://your-app.example.com/zh-CN/home")
        page.get_by_role("link", name="彩票").click()
        page.locator("div").filter(has_text=re.compile(r"^快3$")).first.click()
        page.locator("div").filter(has_text=re.compile(r"^极速快3$")).locator("img").nth(2).click()

        frame = page.locator("iframe").content_frame
        
        frame.get_by_text("和數").click()
        frame.get_by_text("4x48").click()
        frame.get_by_text("5x25").click()
        frame.get_by_text("6x15").click()
        frame.get_by_text("7x10").click()
        frame.get_by_text("8x7.2").click()
        frame.get_by_text("9x6.05").click()
        frame.get_by_text("10x5.6").click()
        frame.get_by_text("11x5.6").click()
        frame.get_by_text("12x6.05").click()
        frame.get_by_text("13x7.2").click()
        frame.get_by_text("14x10").click()
        frame.get_by_text("15x15").click()
        frame.get_by_text("16x25").click()
        frame.get_by_text("17x48").click()
        
        expect(frame.get_by_text("已选14注")).to_be_visible()
        expect(frame.get_by_text("共9,240")).to_be_visible()
        
        page.screenshot(path="report/case02_PASS_sum.png")
        
    except Exception as e:
        handle_test_failure(e, page, __file__)
        
    finally:
        context.close()
        browser.close()
        
    with sync_playwright() as playwright:
        run(playwright)