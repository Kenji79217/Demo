import os
import re
import time
import traceback
from datetime import datetime
from playwright.sync_api import Playwright, sync_playwright, expect
from error_handler import handle_test_failure


CASE_NAME = os.path.basename(__file__).replace(".py", "")
TIMESTAMP = datetime.now().strftime("%Y%m%d-%H%M%S")
RUN_REPORT_DIR = os.path.join("reports", f"{CASE_NAME}_{TIMESTAMP}")

def init_case_report_dir():
    os.makedirs(RUN_REPORT_DIR, exist_ok=True)

def save_screenshot(page, filename):
    full_path = os.path.join(RUN_REPORT_DIR, filename)
    page.screenshot(path=full_path, full_page=True)

def write_summary(status: str, details: str, url: str = ""):
    summary_path = os.path.join(RUN_REPORT_DIR, "summary.txt")
    with open(summary_path, "a", encoding="utf-8") as f:
        f.write(f"[CASE] {CASE_NAME}\n")
        f.write(f"[TIME] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        if url:
            f.write(f"[URL] {url}\n")
        f.write(f"[STATUS] {status}\n")
        f.write(f"[DETAILS]\n{details}\n")
        f.write("=" * 40 + "\n\n")


def test_dragon_tiger(playwright: Playwright) -> None:
    init_case_report_dir()

    browser = playwright.chromium.launch(headless=False, slow_mo=500)
    context = browser.new_context(
        ignore_https_errors=True,
        storage_state="../auth.json"
    )
    page = context.new_page()

    try:
        test_url = "https://your-app.example.com/zh-CN/home"
        page.goto(test_url)
        page.get_by_role("link", name="彩票").click()
        page.get_by_text("GameB").first.click()
        page.get_by_text("五分GameB").click()

        frame = page.locator("iframe").content_frame
        
        frame.get_by_text("两面").click()
        frame.get_by_text("大x1.98").click()
        frame.get_by_text("小x1.98").click()
        frame.get_by_text("单x1.98").click()
        frame.get_by_text("双x1.98").click()
        
        frame.locator(".inline-flex > ._icon_r43se_2 > svg > path").first.click()
        frame.locator("rect").nth(1).click()
        frame.locator("rect").nth(2).click()
        frame.locator("rect").nth(3).click()
        
        expect(frame.get_by_text("已选4注")).to_be_visible()
        expect(frame.get_by_text("共2,640")).to_be_visible()
        
        pass_img = "case01_PASS_two_side.png"
        save_screenshot(page, pass_img)


        write_summary(
            status="PASS ✅",
            url=test_url,
            details=(
                "成功投注：GameB_號碼 玩法（共140注）\n"
                "顯示驗證：\n"
                "- 已选140注\n"
                "- 共92,400\n"
                f"已截圖：{pass_img}"
            )
        )

    except Exception as e:
        fail_file = f"FAIL_{CASE_NAME}.png"
        fail_path = os.path.join(RUN_REPORT_DIR, fail_file)

        try:
            page.screenshot(path=fail_path, full_page=True)
        except Exception as ss_err:
            print("[ERROR] Screenshot fail:", ss_err)

        write_summary(
            status="FAIL ❌",
            url=page.url if page else "",
            details=f"錯誤訊息：\n{''.join(traceback.format_exception_only(type(e), e))}\n截圖：{fail_file}"
        )

        # 呼叫 error handler
        handle_test_failure(e, page, __file__, RUN_REPORT_DIR)

    finally:
        context.close()
        browser.close()
