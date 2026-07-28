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
    frame.locator("div").filter(has_text=re.compile(r"^两面$")).nth(1).click()
    frame.locator("div").filter(has_text=re.compile(r"^大x1\.96$")).first.click()
    frame.locator("div").filter(has_text=re.compile(r"^小x1\.96$")).first.click()
    frame.locator("div").filter(has_text=re.compile(r"^默认$")).locator("path").first.click()
    frame.locator("rect").nth(1).click()
    frame.locator("rect").nth(2).click()
    frame.locator("rect").nth(3).click()

    expect(frame.get_by_text("已选2注")).to_be_visible()
    expect(frame.get_by_text("共1,320")).to_be_visible()

    pass_img = f"{CASE_NAME}_PASS.png"
    details = (
        "成功投注：GameA_兩面玩法（共2注）\n"
        "顯示驗證：\n"
        "- 已选2注\n"
        "- 共1,320"
    )
    return PassInfo(pass_img=pass_img, details=details)


def test_gameA_2side_click(playwright: Playwright) -> None:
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
