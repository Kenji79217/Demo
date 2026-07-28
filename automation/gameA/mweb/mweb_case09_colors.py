import os
import re
import pytest
from datetime import datetime
from playwright.sync_api import Playwright, expect

from ..common_runner import run_case, PassInfo
from ..navigation import go_to_gameA_5min
from ..report_utils import save_screenshot
from ..pages.gameA_page import GameAPage
from ..pages.cart_page import CartPage
from ..pages.history_page import HistoryPage


CASE_NAME = os.path.basename(__file__).replace(".py", "")
TIMESTAMP = datetime.now().strftime("%Y%m%d-%H%M%S")
RUN_REPORT_DIR = os.path.join("reports", f"{CASE_NAME}_{TIMESTAMP}")

TEST_URL = "https://your-app.example.com/zh-CN/home"
STORAGE_STATE = "../auth.json"

BET_AMOUNT = 660  # 隨機 1 注 × 籌碼金額 660


def _countdown_seconds(frame) -> int:
    """讀取 iframe 內倒計時，回傳剩餘秒數（MM:SS 格式）。"""
    raw = frame.locator("text=/\\d{2}:\\d{2}/").first.inner_text(timeout=5000)
    m = re.search(r"(\d{2}):(\d{2})", raw)
    if m:
        return int(m.group(1)) * 60 + int(m.group(2))
    raise ValueError(f"無法解析倒計時文字：{raw!r}")


def parse_balance(text: str) -> float:
    cleaned = re.sub(r"[^\d.]", "", text.strip())
    return float(cleaned) if cleaned else 0.0


def wait_for_balance(page) -> float:
    """等待首頁主錢包餘額載入完成後回傳數值"""
    page.wait_for_load_state("networkidle")
    page.wait_for_function(
        "() => { const el = document.querySelector('.text-subtitleL.text-neutral-100'); "
        "return el && parseFloat(el.innerText.replace(/,/g,'')) > 0; }",
        timeout=15000
    )
    return parse_balance(
        page.locator(".text-subtitleL.text-neutral-100").first.inner_text()
    )


def steps(page):
    gameA = GameAPage(page)
    cart = CartPage(page)
    history = HistoryPage(page)
    frame = gameA.frame

    # ══════════════════════════════════════════════════════════
    # ① 首頁讀取投注前餘額 (x)
    # ══════════════════════════════════════════════════════════
    balance_before = wait_for_balance(page)
    save_screenshot(page, RUN_REPORT_DIR, "step0_balance_before.png")

    # ══════════════════════════════════════════════════════════
    # ② 進入五分GameA，讀取期號
    # ══════════════════════════════════════════════════════════
    go_to_gameA_5min(page)
    page.wait_for_timeout(2000)
    period_no = frame.locator("text=/第\\d+期/").first.inner_text().strip()

    # ── 倒計時檢查：剩餘 ≤ 60 秒時跳過本次測項 ──────────────
    remaining = _countdown_seconds(frame)
    if remaining <= 60:
        pytest.skip(f"倒計時剩餘 {remaining} 秒（≤ 60 秒），跳過本次測項")

    # ══════════════════════════════════════════════════════════
    # ③ 點擊「颜色」Tab（只需一次；顏色為單選，每次點擊取代前一個）
    # ══════════════════════════════════════════════════════════
    gameA.click_colors_tab()

    # ══════════════════════════════════════════════════════════
    # ④ 逐一驗證每種顏色：選取 → 設籌碼 → 截圖
    #         → 加入購物車 → 開購物車 → 驗賠率 → 截圖 → 清空
    #    顏色賠率：绿 @2 ／ 黄 @4.5 ／ 红 @2
    # ══════════════════════════════════════════════════════════
    colors = [
        ("绿", "@1.96", "step1_green_selected.png",  "step2_green_cart.png"),
        ("黄", "@4.41", "step3_yellow_selected.png", "step4_yellow_cart.png"),
        ("红", "@1.96", "step5_red_selected.png",    "step6_red_cart.png"),
    ]

    for color, odds, ss_selected, ss_cart in colors:
        # 選取顏色（單選；Tab 已在上方點擊，此處直接點顏色按鈕）
        gameA.select_color(color)
        # 直接填入 660，避免籌碼 token 疊加或最小值問題
        frame.get_by_placeholder("输入金额").fill("660")
        page.wait_for_timeout(1500)

        # 驗證選取狀態
        expect(frame.get_by_placeholder("输入金额")).to_have_value("660")
        expect(frame.get_by_text("已选1注")).to_be_visible()
        expect(frame.get_by_text("共660")).to_be_visible()
        save_screenshot(page, RUN_REPORT_DIR, ss_selected)

        # 加入購物車 → 開購物車 → 驗賠率
        gameA.click_add()
        gameA.click_open_cart()
        page.wait_for_timeout(800)
        save_screenshot(page, RUN_REPORT_DIR, ss_cart)  # 先截圖，再驗
        cart.verify_item("五分GameA/颜色", odds)
        cart.verify_totals("总注 1", "总额 660")

        # 清空購物車 → 驗證清空，再繼續下一顏色
        cart.clear_all()
        cart.verify_empty()

    # ══════════════════════════════════════════════════════════
    # ⑤ 隨機選取顏色 → 驗 已选1注
    # ══════════════════════════════════════════════════════════
    gameA.click_random()
    expect(frame.get_by_text("已选1注")).to_be_visible()
    save_screenshot(page, RUN_REPORT_DIR, "step7_random_selected.png")

    # ══════════════════════════════════════════════════════════
    # ⑥ 加入購物車 → 開購物車 → 驗內容 → 投注 → 確認成功
    # ══════════════════════════════════════════════════════════
    gameA.click_add()
    gameA.click_open_cart()
    page.wait_for_timeout(1000)
    expect(frame.get_by_text("五分GameA/颜色")).to_be_visible()
    expect(frame.get_by_text("总注 1")).to_be_visible()
    expect(frame.get_by_text("总额 660")).to_be_visible()
    save_screenshot(page, RUN_REPORT_DIR, "step8_random_cart.png")

    frame.get_by_role("button", name="投注", exact=True).click()
    expect(frame.get_by_text("投注成功")).to_be_visible(timeout=15000)
    save_screenshot(page, RUN_REPORT_DIR, "step9_bet_success.png")
    frame.get_by_role("button", name="确定").click()

    # ══════════════════════════════════════════════════════════
    # ⑦ 回首頁驗證餘額 = x - 投注金額
    # ══════════════════════════════════════════════════════════
    page.goto(TEST_URL)
    balance_after = wait_for_balance(page)
    expected = round(balance_before - BET_AMOUNT, 2)

    assert balance_after == expected, (
        f"餘額驗證失敗\n"
        f"  投注前：{balance_before}\n"
        f"  投注額：{BET_AMOUNT}\n"
        f"  預期後：{expected}\n"
        f"  實際後：{balance_after}"
    )
    save_screenshot(page, RUN_REPORT_DIR, "step9_balance_after.png")

    # ══════════════════════════════════════════════════════════
    # ⑫ 等待 5 秒（開獎入帳緩衝）
    # ══════════════════════════════════════════════════════════
    page.wait_for_timeout(5000)

    # ══════════════════════════════════════════════════════════
    # ⑬ 頭像 → 投注紀錄 → 驗證欄位文字 → 展開詳情 → 截圖
    # ══════════════════════════════════════════════════════════
    history.click_avatar()
    history.click_bet_record()
    page.wait_for_timeout(3000)

    expect(page.get_by_text("五分GameA").first).to_be_visible()
    expect(page.get_by_text(re.compile(r"660")).first).to_be_visible()

    history.expand_first_detail()
    page.wait_for_timeout(1000)
    page.locator("div.rounded-sm.bg-neutral-10").first.scroll_into_view_if_needed()
    page.wait_for_timeout(500)
    save_screenshot(page, RUN_REPORT_DIR, "step10_history_detail.png")

    # ══════════════════════════════════════════════════════════
    # Summary
    # ══════════════════════════════════════════════════════════
    pass_img = f"{CASE_NAME}_PASS.png"
    details = (
        f"期號：{period_no}\n"
        "\n"
        "【顏色玩法（單選）逐一驗證】\n"
        "  绿 @1.96 → 已选1注 / 共660 / 購物車賠率 ✅\n"
        "  黄 @4.41 → 已选1注 / 共660 / 購物車賠率 ✅\n"
        "  红 @1.96 → 已选1注 / 共660 / 購物車賠率 ✅\n"
        "【⑤ 隨機選取 1 注（顏色）✅】\n"
        "【⑥ 投注成功小卡 ✅】\n"
        "【⑦ 餘額驗證】\n"
        f"  - 投注前：{balance_before:,.2f}\n"
        f"  - 投注後：{balance_after:,.2f}（扣 {BET_AMOUNT}）✅\n"
        "【⑧ 投注紀錄欄位驗證 + 詳情截圖 ✅】"
    )
    return PassInfo(pass_img=pass_img, details=details)


def test_gameA_colors(playwright: Playwright) -> None:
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
