import os
from datetime import datetime
from playwright.sync_api import Playwright, expect

from ..common_runner import run_case, PassInfo
from ..navigation import go_to_gameB_5min


CASE_NAME = os.path.basename(__file__).replace(".py", "")
TIMESTAMP = datetime.now().strftime("%Y%m%d-%H%M%S")
RUN_REPORT_DIR = os.path.join("reports", f"{CASE_NAME}_{TIMESTAMP}")

TEST_URL = "https://your-app.example.com/zh-CN/home"
STORAGE_STATE = "../auth.json"


def steps(page):
    go_to_gameB_5min(page)

    frame = page.locator("iframe").content_frame
    frame.get_by_text("龙虎").click()
    frame.get_by_text("龙x1.98").first.click()
    frame.get_by_text("虎x1.98").first.click()
    frame.get_by_text("龙x1.98").nth(1).click()
    frame.get_by_text("虎x1.98").nth(1).click()
    frame.get_by_text("龙x1.98").nth(2).click()
    frame.get_by_text("虎x1.98").nth(2).click()
    frame.get_by_text("龙x1.98").nth(3).click()
    frame.get_by_text("虎x1.98").nth(3).click()
    frame.get_by_text("龙x1.98").nth(4).click()
    frame.get_by_text("虎x1.98").nth(4).click()

    frame.locator(".inline-flex > ._icon_r43se_2 > svg > path").first.click()
    frame.locator("rect").nth(1).click()
    frame.locator("rect").nth(2).click()
    frame.locator("rect").nth(3).click()

    expect(frame.get_by_text("已选10注")).to_be_visible()
    expect(frame.get_by_text("共6,600")).to_be_visible()


    pass_img = f"{CASE_NAME}_PASS_dragon_tiger.png"
    details = (
        "成功投注：龍虎玩法（共10注）\n"
        "顯示驗證：\n"
        "- 已选10注\n"
        "- 共6,600"
    )
    return PassInfo(pass_img=pass_img, details=details)


def test_dragon_tiger(playwright: Playwright) -> None:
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
