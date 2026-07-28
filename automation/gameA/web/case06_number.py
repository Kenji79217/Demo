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

BET_AMOUNT = 660  # 隨機 1 注 × 沿用籌碼金額 660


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

    # ── 倒計時檢查：剩餘 ≤ 60 秒時跳過本次測項 ───────────────
    remaining = _countdown_seconds(frame)
    if remaining <= 60:
        pytest.skip(f"倒計時剩餘 {remaining} 秒（≤ 60 秒），跳過本次測項")

    # ══════════════════════════════════════════════════════════
    # ③ 點擊號碼 0 ~ 9 → 截圖（hover 視覺確認）
    # ══════════════════════════════════════════════════════════
    gameA.select_numbers_0_to_9()
    save_screenshot(page, RUN_REPORT_DIR, "step1_numbers_selected.png")

    # ══════════════════════════════════════════════════════════
    # ④ 點擊籌碼 10 → 50 → 100 → 500
    #    驗證：輸入框顯示 660
    #    驗證：已选10注 / 共6,600
    # ══════════════════════════════════════════════════════════
    gameA.set_chips_660()
    page.wait_for_timeout(1500)
    expect(frame.get_by_placeholder("输入金额")).to_have_value("660")
    expect(frame.get_by_text("已选10注")).to_be_visible()
    expect(frame.get_by_text("共6,600")).to_be_visible()
    save_screenshot(page, RUN_REPORT_DIR, "step2_chips_set.png")

    # ══════════════════════════════════════════════════════════
    # ⑤ 點擊「添加」→ 開購物車 → 驗證 badge 持有 10 張
    # ══════════════════════════════════════════════════════════
    gameA.click_add()
    gameA.click_open_cart()
    expect(cart.cards_locator).to_have_count(10)

    # ══════════════════════════════════════════════════════════
    # ⑥ 驗證購物車內容（購物車已在 ⑤ 開啟）
    #    彩種玩法文字 / 賠率 / 總注 / 總額
    # ══════════════════════════════════════════════════════════
    cart.verify_item("五分GameA/号码", "@9.62")
    cart.verify_totals("总注 10", "总额 6,600")
    save_screenshot(page, RUN_REPORT_DIR, "step3_cart_content.png")

    # ══════════════════════════════════════════════════════════
    # ⑦ 刪除 2 張小卡（X icon）→ 驗證 10 → 8
    # ══════════════════════════════════════════════════════════
    cart.delete_first_card()
    expect(cart.cards_locator).to_have_count(9)
    cart.delete_first_card()
    expect(cart.cards_locator).to_have_count(8)
    # 驗證刪除後總注數與總額同步更新
    cart.verify_totals("总注 8", "总额 5,280")
    save_screenshot(page, RUN_REPORT_DIR, "step4_delete_two_cards.png")

    # ══════════════════════════════════════════════════════════
    # ⑧ 點擊垃圾桶 icon 清空購物車 → 驗證清空
    # ══════════════════════════════════════════════════════════
    cart.clear_all()
    cart.verify_empty()
    save_screenshot(page, RUN_REPORT_DIR, "step5_cart_cleared.png")

    # ══════════════════════════════════════════════════════════
    # ⑨ 隨機選取 → 設定金額
    #    驗證：已选1注（符合號碼玩法選取規則）
    # ══════════════════════════════════════════════════════════
    gameA.click_random()
    expect(frame.get_by_text("已选1注")).to_be_visible()
    save_screenshot(page, RUN_REPORT_DIR, "step6_random_selected.png")

    # ══════════════════════════════════════════════════════════
    # ⑩ 添加至購物車 → 開購物車 → 投注
    #    確認投注成功小卡
    # ══════════════════════════════════════════════════════════
    gameA.click_add()
    gameA.click_open_cart()
    page.wait_for_timeout(1000)
    expect(frame.get_by_text("五分GameA/号码")).to_be_visible()
    expect(frame.get_by_text("总注 1")).to_be_visible()
    expect(frame.get_by_text("总额 660")).to_be_visible()
    save_screenshot(page, RUN_REPORT_DIR, "step7_random_cart.png")

    frame.get_by_role("button", name="投注", exact=True).click()
    expect(frame.get_by_text("投注成功")).to_be_visible(timeout=15000)
    save_screenshot(page, RUN_REPORT_DIR, "step8_bet_success.png")
    frame.get_by_role("button", name="确定").click()

    # ══════════════════════════════════════════════════════════
    # ⑪ 回首頁驗證餘額 = x - 投注金額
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
    # 已在首頁（步驟⑪ goto 回來），直接點頭像 → 投注紀錄
    history.click_avatar()
    history.click_bet_record()
    page.wait_for_timeout(3000)  # 等投注紀錄頁載入

    # 驗證投注紀錄列表中有對應的彩種與金額
    expect(page.get_by_text("五分GameA").first).to_be_visible()
    expect(page.get_by_text(re.compile(r"660")).first).to_be_visible()

    history.expand_first_detail()
    page.wait_for_timeout(1000)
    # 將第一張投注卡捲入畫面，確保局號 header + 詳情內容都可見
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
        "【③ 號碼 0~9 選取】截圖 ✅\n"
        "【④ 籌碼 10+50+100+500 = 660／注】\n"
        "  - 輸入框顯示 660 ✅\n"
        "  - 已选10注 / 共6,600 ✅\n"
        "【⑤ 添加後已选 counter 顯示 10 ✅】\n"
        "【⑥ 購物車內容驗證】\n"
        "  - 五分GameA/号码 ✅\n"
        "  - @9.62 ✅\n"
        "  - 总注 10 / 总额 6,600 ✅\n"
        "【⑦ 刪除 2 張小卡（X）：10 → 8 注單，總額同步更新 ✅】\n"
        "【⑧ 垃圾桶 icon 清空購物車 ✅】\n"
        "【⑨ 隨機 1 注（沿用 660）✅】\n"
        "【⑩ 投注成功小卡 ✅】\n"
        "【⑪ 餘額驗證】\n"
        f"  - 投注前：{balance_before:,.2f}\n"
        f"  - 投注後：{balance_after:,.2f}（扣 {BET_AMOUNT}）✅\n"
        "【⑬ 投注紀錄欄位驗證 + 詳情截圖 ✅】"
    )
    return PassInfo(pass_img=pass_img, details=details)


def test_gameA_number(playwright: Playwright) -> None:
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
