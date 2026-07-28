import os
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


def steps(page):
    go_to_gameA_5min(page)

    gameA = GameAPage(page)
    cart = CartPage(page)
    history = HistoryPage(page)

    # ══════════════════════════════════════════════════════════
    # Part 1：購物車驗證（不實際投注）
    # ══════════════════════════════════════════════════════════

    # ── 選號 + 設定籌碼 ───────────────────────────────────────
    gameA.select_numbers_0_to_9()
    gameA.set_chips_660()
    gameA.verify_bet_summary("已选10注", "共6,600")

    # 截圖①：選號完成，籌碼設定完成
    save_screenshot(page, RUN_REPORT_DIR, "step1_numbers_and_chips.png")

    # ── 加入購物車並驗證內容 ──────────────────────────────────
    gameA.click_add()
    gameA.click_open_cart()

    # 驗證購物車：彩種玩法文字、賠率
    cart.verify_item("五分GameA/号码", "@9.62")

    # 截圖②：購物車內容
    save_screenshot(page, RUN_REPORT_DIR, "step2_cart_content.png")

    # ── 刪除單張（X icon）────────────────────────────────────
    count_before = cart.card_count()
    cart.delete_first_card()

    # 驗證刪除後注單數 -1
    expect(page.locator(CartPage._CART_CARDS)).to_have_count(count_before - 1)

    # 截圖③：刪除單張後
    save_screenshot(page, RUN_REPORT_DIR, "step3_after_delete_one.png")

    # ── 垃圾桶清空購物車 ──────────────────────────────────────
    # 若刪除後仍有剩餘項目，直接用垃圾桶清空；若已清空則重新加入再清
    if cart.card_count() > 0:
        cart.clear_all()
    else:
        gameA.click_add()
        gameA.click_open_cart()
        cart.clear_all()

    cart.verify_empty()

    # 截圖④：購物車已清空
    save_screenshot(page, RUN_REPORT_DIR, "step4_cart_cleared.png")

    # ══════════════════════════════════════════════════════════
    # Part 2：實際投注 + 投注紀錄驗證
    # ══════════════════════════════════════════════════════════

    # ── 隨機選取 1 注並立即投注 ───────────────────────────────
    gameA.click_random()
    gameA.set_amount_default()      # 預設金額 100

    # 截圖⑤：隨機選取完成
    save_screenshot(page, RUN_REPORT_DIR, "step5_random_selected.png")

    gameA.click_place_bet()
    gameA.confirm_success()

    # 截圖⑥：投注成功小卡
    save_screenshot(page, RUN_REPORT_DIR, "step6_bet_success.png")

    # ── 等待後台入帳（20 秒）─────────────────────────────────
    page.wait_for_timeout(20000)

    # ── 前往投注紀錄 ──────────────────────────────────────────
    history.go_to_bet_history()

    # 展開第一筆詳情
    history.expand_first_detail()

    # 截圖⑦：投注紀錄詳情展開後
    save_screenshot(page, RUN_REPORT_DIR, "step7_bet_history_detail.png")

    pass_img = f"{CASE_NAME}_PASS.png"
    details = (
        "【Part 1 購物車驗證】\n"
        "- 彩種玩法文字：五分GameA/号码 ✅\n"
        "- 賠率顯示：@9.62 ✅\n"
        "- 刪除單張（X）：注單數 -1 ✅\n"
        "- 垃圾桶清空：購物車清空 ✅\n"
        "\n"
        "【Part 2 投注紀錄驗證】\n"
        "- 投注成功小卡顯示 ✅\n"
        "- 投注紀錄詳情展開截圖 ✅"
    )
    return PassInfo(pass_img=pass_img, details=details)


def test_gameA_cart_and_history(playwright: Playwright) -> None:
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
