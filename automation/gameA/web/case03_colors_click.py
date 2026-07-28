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
    frame.get_by_text("颜色").click()

    # 绿
    frame.locator("div").filter(has_text=re.compile(r"^绿$")).first.click()
    frame.locator("div").filter(has_text=re.compile(r"^默认$")).locator("path").first.click()
    frame.locator("rect").nth(1).click()
    frame.locator("rect").nth(2).click()
    frame.locator("rect").nth(3).click()
    expect(frame.get_by_text("已选1注")).to_be_visible()
    expect(frame.get_by_text("共660")).to_be_visible()

    frame.get_by_placeholder("输入金额").click()
    frame.locator("div").filter(has_text=re.compile(r"^默认$")).get_by_role("img").nth(4).click()

    # 黄
    frame.locator("div").filter(has_text=re.compile(r"^黄$")).first.click()
    frame.locator("div").filter(has_text=re.compile(r"^默认$")).locator("path").first.click()
    frame.locator("rect").nth(1).click()
    frame.locator("rect").nth(2).click()
    frame.locator("rect").nth(3).click()
    expect(frame.get_by_text("已选1注")).to_be_visible()
    expect(frame.get_by_text("共660")).to_be_visible()

    frame.get_by_placeholder("输入金额").click()
    frame.locator("div").filter(has_text=re.compile(r"^默认$")).get_by_role("img").nth(4).click()

    # 红
    frame.locator("div").filter(has_text=re.compile(r"^红$")).first.click()
    frame.locator("div").filter(has_text=re.compile(r"^默认$")).locator("path").first.click()
    frame.locator("rect").nth(1).click()
    frame.locator("rect").nth(2).click()
    frame.locator("rect").nth(3).click()
    expect(frame.get_by_text("已选1注")).to_be_visible()
    expect(frame.get_by_text("共660")).to_be_visible()

    pass_img = f"{CASE_NAME}_PASS.png"
    details = (
        "成功投注：GameA_顏色玩法（綠/黃/紅 各1注）\n"
        "顯示驗證：\n"
        "- 每色 已选1注\n"
        "- 每色 共660"
    )
    return PassInfo(pass_img=pass_img, details=details)


def test_gameA_colors_click(playwright: Playwright) -> None:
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
