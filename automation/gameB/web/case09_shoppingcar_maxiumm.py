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
        page.locator("div").filter(has_text=re.compile(r"^GameB$")).first.click()
        page.locator("div").filter(has_text=re.compile(r"^极速GameB五分GameB$")).locator("img").nth(2).click()

        frame = frame
        frame.locator("rect").nth(1).click()
        frame.locator("rect").nth(1).click()
        frame.locator("rect").nth(1).click()
        frame.locator("rect").nth(1).click()
        frame.locator("rect").nth(1).click()
        frame.locator("rect").nth(1).click()
        frame.locator("rect").nth(1).click()
        frame.locator("rect").nth(1).click()
        frame.locator("rect").nth(1).click()
        frame.locator("rect").nth(1).click()
        frame.get_by_text("2x9.85").nth(1).click()
        frame.get_by_role("button", name="添加").click()
        frame.get_by_role("button", name="已选").click()
        frame.locator("div").filter(has_text=re.compile(r"^第2507020131期倒数封盘00:00:39五分GameB/号码\/1-5亚军2@9\.85可赢额442\.51注$")).get_by_placeholder("输入金额").dblclick()
        frame.locator("div").filter(has_text=re.compile(r"^第2507020137期倒数封盘00:03:11五分GameB/号码\/1-5亚军2@9\.85可赢额4,433\.851注$")).get_by_placeholder("输入金额").press("ArrowRight")
        frame.locator("div").filter(has_text=re.compile(r"^第2507020131期倒数封盘00:00:33五分GameB/号码\/1-5亚军2@9\.85可赢额442\.51注$")).get_by_placeholder("输入金额").fill("5001")
        expect(frame.get_by_text("同玩法每注上限投注金额为")).to_be_visible()
        expect(frame.get_by_text("5,000")).to_be_visible()
        
        
        page.screenshot(path="report/case09_PASS_shoppingcae_maxiumm.png")

    except Exception as e:
        handle_test_failure(e, page, __file__)

    finally:
        context.close()
        browser.close()

with sync_playwright() as playwright:
    run(playwright)