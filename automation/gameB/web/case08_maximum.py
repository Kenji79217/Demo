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
        test_url = "https://your-app.example.com/zh-CN/home"
        page.goto(test_url)
        page.get_by_role("link", name="彩票").click()
        page.get_by_text("GameB").first.click()
        page.get_by_text("五分GameB").click()
        
        frame = page.locator("iframe").content_frame
        
        frame.get_by_text("大x1.98").first.click()
        frame.get_by_placeholder("输入金额").press("ArrowRight")
        frame.get_by_placeholder("输入金额").fill("50001")
        expect(frame.locator("div").filter(has_text=re.compile(r"^同玩法每注上限投注金额为5,000")).nth(2)).to_be_visible()
        
        page.screenshot(path="report/case08_PASS_not_enough_balance.png")

    except Exception as e:
        handle_test_failure(e, page, __file__)

    finally:
        context.close()
        browser.close()

with sync_playwright() as playwright:
    run(playwright)