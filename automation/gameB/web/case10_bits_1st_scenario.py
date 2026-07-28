import re
import traceback
import time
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

        frame = page.locator("iframe").content_frame
        frame.get_by_text("1-5").click()
        frame.get_by_text("号码").click()
        frame.get_by_placeholder("输入金额").fill("10")
        time.sleep(5)
        frame.get_by_text("1x9.85").first.click()
        frame.get_by_text("2x9.85").first.click()
        frame.get_by_text("3x9.85").first.click()
        frame.get_by_text("4x9.85").first.click()
        frame.get_by_text("5x9.85").first.click()
        frame.get_by_text("6x9.85").first.click()
        frame.get_by_text("7x9.85").first.click()
        frame.get_by_text("8x9.85").first.click()
        frame.get_by_text("9x9.85").first.click()
        frame.get_by_text("10x9.85").first.click()
        frame.get_by_role("button", name="立即投注").click()
        expect(page.locator("iframe").content_frame.get_by_text("总注 10")).to_be_visible()
        expect(page.locator("iframe").content_frame.get_by_text("总额 100")).to_be_visible()
        expect(page.locator("iframe").content_frame.get_by_text("投注成功")).to_be_visible()
        page.screenshot(path="case10_PASS_1st_bits_num.png")
        frame.get_by_text("确定").click()
        time.sleep(2)

        # 大小单双
        frame.get_by_text("大x1.98").first.click()
        frame.get_by_role("button", name="立即投注").click()
        expect(page.locator("iframe").content_frame.get_by_text("总注 1")).to_be_visible()
        expect(page.locator("iframe").content_frame.get_by_text("总额 10")).to_be_visible()
        expect(page.locator("iframe").content_frame.get_by_text("投注成功")).to_be_visible()
        page.screenshot(path="case10_PASS_1st_bits_big.png")
        frame.get_by_text("确定").click()
        time.sleep(2)
        
        frame.get_by_text("小x1.98").first.click()
        frame.get_by_role("button", name="立即投注").click()
        expect(page.locator("iframe").content_frame.get_by_text("总注 1")).to_be_visible()
        expect(page.locator("iframe").content_frame.get_by_text("总额 10")).to_be_visible()
        expect(page.locator("iframe").content_frame.get_by_text("投注成功")).to_be_visible()
        page.screenshot(path="case10_PASS_1st_bits_small.png")
        frame.get_by_text("确定").click()
        time.sleep(2)
        
        frame.get_by_text("单x1.98").first.click()
        frame.get_by_role("button", name="立即投注").click()
        expect(page.locator("iframe").content_frame.get_by_text("总注 1")).to_be_visible()
        expect(page.locator("iframe").content_frame.get_by_text("总额 10")).to_be_visible()
        expect(page.locator("iframe").content_frame.get_by_text("投注成功")).to_be_visible()
        page.screenshot(path="case10_PASS_1st_bits_odd.png")
        frame.get_by_text("确定").click()
        time.sleep(2)
        
        frame.get_by_text("双x1.98").first.click()
        frame.get_by_role("button", name="立即投注").click()
        expect(page.locator("iframe").content_frame.get_by_text("总注 1")).to_be_visible()
        expect(page.locator("iframe").content_frame.get_by_text("总额 10")).to_be_visible()
        expect(page.locator("iframe").content_frame.get_by_text("投注成功")).to_be_visible()
        page.screenshot(path="case10_PASS_1st_bits_even.png")
        frame.get_by_text("确定").click()
        time.sleep(2)

    except Exception as e:
        handle_test_failure(e, page, __file__)

    finally:
        context.close()
        browser.close()

with sync_playwright() as playwright:
    run(playwright)