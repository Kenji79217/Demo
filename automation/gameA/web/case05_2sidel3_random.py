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
    frame.get_by_role("button", name="随机").click()
    frame.locator("rect").nth(2).click()

    expect(frame.get_by_text("五分GameA").nth(2)).to_be_visible()
    expect(frame.get_by_text("已选1注")).to_be_visible()
    expect(frame.get_by_text("共100")).to_be_visible()

    frame.get_by_role("button", name="添加").click()
    frame.get_by_role("button", name="已选").click()

    expect(frame.get_by_text("五分GameA/两面")).to_be_visible()
    expect(frame.get_by_text("@1.96")).to_be_visible()
    expect(frame.get_by_text("可赢额96")).to_be_visible()
    expect(frame.get_by_text("总注 1")).to_be_visible()
    expect(frame.get_by_text("总额 100")).to_be_visible()

    frame.get_by_role("button", name="投注", exact=True).click()

    expect(frame.get_by_text("五分GameA/两面")).to_be_visible()
    expect(frame.get_by_text("@1.96")).to_be_visible()
    expect(frame.get_by_text("总注 1")).to_be_visible()
    expect(frame.get_by_text("总额 100")).to_be_visible()

    pass_img = f"{CASE_NAME}_PASS.png"
    details = (
        "成功投注：GameA_两面_隨機玩法（共1注）\n"
        "顯示驗證：\n"
        "- 已选1注\n"
        "- 共100"
    )
    return PassInfo(pass_img=pass_img, details=details)


def test_gameA_2side_random(playwright: Playwright) -> None:
    run_case(
        playwright,
        case_name=CASE_NAME,
        test_url=TEST_URL,
        run_report_dir=RUN_REPORT_DIR,
        storage_state=STORAGE_STATE,
        steps_func=steps,
        headless=False,
        slow_mo=1000,
    )
