import os
import re
from datetime import datetime
from playwright.sync_api import Playwright, expect

from ..common_runner import run_case, PassInfo
from ..navigation import go_to_gameA_5min


CASE_NAME = os.path.basename(__file__).replace(".py", "")
TIMESTAMP = datetime.now().strftime("%Y%m%d-%H%M%S")
RUN_REPORT_DIR = os.path.join("reports", f"{CASE_NAME}_{TIMESTAMP}")

TEST_URL = "https://your-app.example.com/zh-CN/home"
STORAGE_STATE = "../auth.json"


def steps(page):
    go_to_gameA_5min(page)

    frame = page.locator("iframe").content_frame
    frame.get_by_text("号码", exact=True).click()
    frame.locator("._container_17cud_2").first.click()
    frame.locator(".grid > div:nth-child(2)").click()
    frame.locator(".grid > div:nth-child(3)").click()
    frame.locator(".grid > div:nth-child(4)").click()
    frame.locator(".grid > div:nth-child(5)").click()
    frame.locator(".grid > div:nth-child(6)").click()
    frame.locator("div:nth-child(7)").first.click()
    frame.locator("div:nth-child(8)").first.click()
    frame.locator("div:nth-child(9)").first.click()
    frame.locator("div:nth-child(10)").first.click()
    frame.locator("div").filter(has_text=re.compile(r"^默认$")).locator("path").first.click()
    frame.locator("rect").nth(1).click()
    frame.locator("rect").nth(2).click()
    frame.locator("rect").nth(3).click()

    expect(frame.get_by_text("已选10注")).to_be_visible()
    expect(frame.get_by_text("共6,600")).to_be_visible()

    pass_img = f"{CASE_NAME}_PASS.png"
    details = (
        "成功投注：GameA_號碼玩法（共10注）\n"
        "顯示驗證：\n"
        "- 已选10注\n"
        "- 共6,600"
    )
    return PassInfo(pass_img=pass_img, details=details)


def test_gameA_number_click(playwright: Playwright) -> None:
    run_case(
        playwright,
        case_name=CASE_NAME,
        test_url=TEST_URL,
        run_report_dir=RUN_REPORT_DIR,
        storage_state=STORAGE_STATE,
        steps_func=steps,
        headless=False,
        slow_mo=800,
    )
