# GameA 自動化測試指南

本文件說明 GameA 自動化測試的檔案格式規範，供團隊成員撰寫新 case 時遵循。

---

## 目錄結構

```
pps/web/
├── auth.json               # 登入狀態（由 loginpps.py 產生，勿提交）
├── common_runner.py        # 共用：瀏覽器啟動、PASS/FAIL 流程、報告寫入
├── navigation.py           # 共用：各遊戲頁面導航函式
├── report_utils.py         # 共用：截圖、summary.txt 寫入
└── gameA/
    ├── __init__.py
    ├── error_handler.py    # GameA 失敗截圖 + HTML 報告
    ├── case01_xxx.py
    ├── case02_xxx.py
    └── reports/            # 執行後自動產生，勿提交
```

---

## Case 檔案格式

每個 case 固定分為三區：**常數區 → steps 函式 → test 函式**。

```python
import os
import re
from datetime import datetime
from playwright.sync_api import Playwright, expect

from ..common_runner import run_case, PassInfo
from ..navigation import go_to_gameA_5min


# ── 1. 常數區 ───────────────────────────────────────────────
CASE_NAME = os.path.basename(__file__).replace(".py", "")
TIMESTAMP = datetime.now().strftime("%Y%m%d-%H%M%S")
RUN_REPORT_DIR = os.path.join("reports", f"{CASE_NAME}_{TIMESTAMP}")

TEST_URL = "https://your-app.example.com/zh-CN/home"
STORAGE_STATE = "../auth.json"


# ── 2. 測試步驟 ──────────────────────────────────────────────
def steps(page):
    go_to_gameA_5min(page)          # 導航至五分GameA

    frame = page.locator("iframe").content_frame

    # --- 投注操作 ---
    frame.get_by_text("号码", exact=True).click()
    # ... 其餘點擊操作 ...

    # --- 驗證 ---
    expect(frame.get_by_text("已选X注")).to_be_visible()
    expect(frame.get_by_text("共X,XXX")).to_be_visible()

    pass_img = f"{CASE_NAME}_PASS.png"
    details = (
        "成功投注：GameA_玩法名稱（共X注）\n"
        "顯示驗證：\n"
        "- 已选X注\n"
        "- 共X,XXX"
    )
    return PassInfo(pass_img=pass_img, details=details)


# ── 3. pytest 入口 ───────────────────────────────────────────
def test_gameA_xxx(playwright: Playwright) -> None:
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
```

### 命名規則

| 項目 | 格式 | 範例 |
|------|------|------|
| 檔案名稱 | `caseXX_描述.py` | `case01_0-9number_click.py` |
| `steps` 函式 | 固定命名 `steps` | `def steps(page):` |
| `test_` 函式 | `test_gameA_描述` | `def test_gameA_number_click` |
| 截圖檔名 | `{CASE_NAME}_PASS.png` | `case01_0-9number_click_PASS.png` |

---

## Check Points

撰寫 case 時，根據測試情境從下方 check points 中挑選應驗證的項目，確保每個 case 都有對應的 `expect()` 覆蓋。

### UI 互動

- [ ] 點擊投注欄位選項，該選項出現**藍色 hover 選取樣式**
- [ ] 點擊籌碼（10 / 50 / 100 / 500），**金額輸入框顯示對應金額**（例：點 100 → 顯示 660）

### 號碼選取

- [ ] 點擊**隨機**按鈕，自動選取號碼，且符合該玩法的**最少 / 最多選擇規則**

### 購物車 / 已選區

- [ ] 投注項目點擊「**添加**」後，旁邊「**已选**」數字正確更新
- [ ] 購物車清單確認**彩種 / 玩法的文字排序**正確（例：`五分GameA/号码`）
- [ ] 購物車清單確認**投注項目與賠率**（例：`@9.62`）
- [ ] 購物車清單確認**成本與可贏額**（例：`可赢額 862`）
- [ ] 確認**總注**與**總額**數值符合預期
- [ ] 點擊注單小卡旁的「**X**」，確認注單數 **-1**
- [ ] 點擊購物車上方**垃圾桶圖示**，確認購物車**完全清空**

### 投注流程

- [ ] 點擊「**投注**」後，顯示**投注成功小卡**
- [ ] 等待 **20 秒**後至平台投注紀錄，確認**投注詳情正確**
- [ ] 確認**注單紀錄**的投注資料（彩種、玩法、金額、賠率）

### 餘額與扣款

- [ ] 確認**餘額**與**扣款數值**正確（投注前後餘額差 = 投注總額）
- [ ] 修改獎號後，確認**獎號已變更**
- [ ] 獎號變更後確認**餘額不動**（尚未重派）
- [ ] 點擊**重派**後，確認**餘額正確變動**

### 數值驗證

- [ ] 確認**注數**符合預期（例：`已选10注`）
- [ ] 確認**投注額**「共 xxxx 元」數字符合預期（例：`共6,600`）
- [ ] 調整參數後，確認**可贏額與成本**數字隨之變化
- [ ] 確認**成本**計算正確（注數 × 單注金額）

---

## 執行方式

```bash
# 進入 gameA 目錄的上層（pps/web/）執行 pytest
cd pps/web
pytest gameA/case01_0-9number_click.py -v

# 執行全部 gameA cases
pytest gameA/ -v
```

> **注意**：`auth.json` 須先執行 `loginpps.py` 產生登入狀態後才能執行測試。

---

## 報告輸出

每次執行自動在 `gameA/reports/` 下建立獨立資料夾：

```
gameA/reports/
└── case01_0-9number_click_20260320-143000/
    ├── case01_0-9number_click_PASS.png   # PASS 截圖
    ├── FAIL_case01_0-9number_click.png   # FAIL 截圖（若失敗）
    └── summary.txt                        # 執行摘要
```
