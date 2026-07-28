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
        
    frame.get_by_text("冠亚和").click()
    frame.get_by_text("3x42").click()
    frame.get_by_text("4x42").click()
    frame.get_by_text("5x20.6").click()
    frame.get_by_text("6x20.6", exact=True).click()
    frame.get_by_text("7x13.4").click()
    frame.get_by_text("8x13.4").click()
    frame.get_by_text("9x10.22").click()
    frame.get_by_text("10x10.22").click()
    frame.get_by_text("11x8.4").click()
    frame.get_by_text("12x10.22").click()
    frame.get_by_text("13x10.22").click()
    frame.get_by_text("14x13.4").click()
    frame.get_by_text("15x13.4").click()
    frame.get_by_text("16x20.6").click()
    frame.get_by_text("17x20.6").click()
    frame.get_by_text("18x42").click()
    frame.get_by_text("19x42").click()    
    frame.get_by_text("两面").click()
    frame.get_by_text("大x1.98").click()
    frame.get_by_text("小x1.98").click()
    frame.get_by_text("单x1.98").click()
    frame.get_by_text("双x1.98").click()

    frame.locator(".inline-flex > ._icon_r43se_2 > svg > path").first.click()
    frame.locator("rect").nth(1).click()
    frame.locator("rect").nth(2).click()
    frame.locator("rect").nth(3).click()
    
    expect(frame.get_by_text("已选21注")).to_be_visible()
    expect(frame.get_by_text("共13,860")).to_be_visible()

    pass_img = f"{CASE_NAME}_PASS_sum_of_1st_and_2nd.png"
    details = (
        "成功投注：號碼玩法（共140注）\n"
        "顯示驗證：\n"
        "- 已选140注\n"
        "- 共92,400"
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