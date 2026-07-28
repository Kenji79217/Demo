import os
from datetime import datetime
from playwright.sync_api import Playwright, expect
from ..common_runner import run_case, PassInfo
from ..navigation import go_to_gameB_5min
import re
import time

def expect_one_of(*locators, timeout_ms: int = 1000):
    """
    任一 locator 在 timeout 內可見就算通過，否則丟 AssertionError
    """
    end = time.time() + timeout_ms / 1000
    last_err = None

    while time.time() < end:
        for loc in locators:
            try:
                if loc.is_visible():
                    return
            except Exception as e:
                last_err = e
        time.sleep(0.05)

    raise AssertionError(
        f"❌ None of the expected locators became visible within {timeout_ms}ms. "
        f"last_err={last_err}"
    )


CASE_NAME = os.path.basename(__file__).replace(".py", "")
TIMESTAMP = datetime.now().strftime("%Y%m%d-%H%M%S")
RUN_REPORT_DIR = os.path.join("reports", f"{CASE_NAME}_{TIMESTAMP}")

TEST_URL = "https://your-app.example.com/zh-CN/home"
STORAGE_STATE = "../auth.json"


def steps(page):
    go_to_gameB_5min(page)

    frame = page.locator("iframe").content_frame
    
    frame.get_by_role("button", name="随机").click()
    frame.locator(".inline-flex > ._icon_r43se_2 > svg > path").first.click()
    frame.get_by_text("已选1注共").click()
    expect(frame.get_by_text("已选1注")).to_be_visible()
    expect(frame.get_by_text("共10")).to_be_visible()
    
    frame.get_by_role("button", name="添加").click()
    frame.get_by_role("button", name="已选").click()
    item_1_5 = page.locator("iframe").content_frame.get_by_text("五分GameB/号码/1-5")
    expect(item_1_5).to_be_visible()
    #page.pause()
    expect_one_of(
        item_1_5.get_by_text(re.compile(r"可赢额\s*88\.5\*")),
        item_1_5.get_by_text(re.compile(r"可赢额\s*9\.8\*")),
        timeout_ms=500
    )
    expect(frame.get_by_text("五分GameB/号码/1-5")).to_be_visible()
    expect(frame.get_by_text(re.compile(r"可赢额(9.8|88.5)"))).to_be_visible()
    expect(frame.get_by_text("总注 1")).to_be_visible()
    expect(frame.get_by_text("总额 10")).to_be_visible()
    
    page.locator("iframe").content_frame.get_by_text("-10").click()
    frame.get_by_role("button", name="随机").click()
    frame.get_by_role("button", name="添加").click()
    item_6_10 = page.locator("iframe").content_frame.get_by_text("五分GameB/号码/6-10")
    expect(item_6_10).to_be_visible()
    #page.pause()
    expect_one_of(
        item_6_10.get_by_text(re.compile(r"可赢额\s*88\.5\*")),
        item_6_10.get_by_text(re.compile(r"可赢额\s*9\.8\*")),
        timeout_ms=500
    )
    expect(frame.get_by_text("总注 2")).to_be_visible()
    expect(frame.get_by_text("总额 20")).to_be_visible()

    
    frame.get_by_role("button", name="投注").click()
    expect(frame.get_by_text("投注成功")).to_be_visible()
    slip = frame.locator('div:has-text("投注成功")').locator('..')
    #page.pause()
    expect_one_of(
        slip.get_by_text("五分GameB/号码/1-5"),
        frame.get_by_text("五分GameB/号码/1-5")
    )
    #page.pause()
    expect_one_of(
        slip.get_by_text("五分GameB/号码/6-10"),
        frame.get_by_text("五分GameB/号码/6-10")
    )
    expect(frame.get_by_text("总注 2")).to_be_visible()
    expect(frame.get_by_text("总额 20")).to_be_visible()

    pass_img = f"{CASE_NAME}_PASS_dragon_tiger.png"
    details = (
        "成功投注：號碼隨機玩法（共2注）\n"
        "顯示驗證：\n"
        "- 已选2注\n"
        "- 共20"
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