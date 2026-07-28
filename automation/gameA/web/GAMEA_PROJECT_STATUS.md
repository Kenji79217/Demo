# GameA 自動化測試 — 專案現況

> 最後更新：2026-03-23

---

## 目錄結構

```
pps/web/
├── common_runner.py       # 瀏覽器啟動 / PASS・FAIL 流程 / 計時 / HTML 報告觸發
├── navigation.py          # 各遊戲導航函式（go_to_gameA_5min 等）
├── report_utils.py        # save_screenshot / write_summary / write_html_report
├── pages/
│   ├── gameA_page.py      # GameAPage POM（iframe 操作）
│   ├── cart_page.py       # CartPage POM（購物車 iframe 操作）
│   └── history_page.py    # HistoryPage POM（首頁→頭像→投注記錄）
└── gameA/
    ├── case01_0-9number_click.py
    ├── case02_2sidel3_click.py          ⚠️ selector 待更新
    ├── case03_colors_click.py           ⚠️ selector 待更新
    ├── case04_number_random.py
    ├── case05_2sidel3_random.py         ⚠️ selector 待更新
    ├── case06_number.py                 ✅ 主力整合 case
    ├── case06_number_click_chips_balance.py   🗑 已被 case06_number 取代
    ├── case07_cart_and_history.py             🗑 已被 case06_number 取代
    └── GAMEA_TEST_GUIDE.md
```

---

## 基礎設施狀態

| 檔案 | 狀態 | 說明 |
|------|------|------|
| `common_runner.py` | ✅ 正常 | 含執行時間計算、PASS/FAIL 皆產出 HTML 報告 |
| `report_utils.py` | ✅ 正常 | `write_html_report` 自動內嵌所有截圖（base64）|
| `navigation.py` | ✅ 正常 | `go_to_gameA_5min` 已實作 |
| `pages/gameA_page.py` | ✅ 正常 | select_numbers / set_chips_660 / click_random 等 |
| `pages/cart_page.py` | ✅ 正常 | card_count / verify_item / verify_totals / delete / clear_all |
| `pages/history_page.py` | ✅ 正常 | go_to_bet_history / expand_first_detail |

---

## GameA Cases 逐一狀態

### case01 — 號碼 0~9 點擊
| 項目 | 狀態 |
|------|------|
| 使用 POM | ❌ 直接用 frame |
| 截圖 | ❌ 只有最終 PASS 截圖 |
| HTML 報告 | ✅（common_runner 自動產生）|
| 驗證 | ✅ 已选10注 / 共6,600 |

---

### case02 — 兩面點擊
| 項目 | 狀態 |
|------|------|
| 使用 POM | ❌ 直接用 frame |
| 截圖 | ❌ 只有最終 PASS 截圖 |
| HTML 報告 | ✅ |
| 驗證 | ✅ 已选2注 / 共1,320 |
| ⚠️ **Selector 風險** | `filter(has_text=re.compile(r"^两面$")).nth(1)` — UI 更新後需重新確認 |

---

### case03 — 顏色點擊（綠/黃/紅）
| 項目 | 狀態 |
|------|------|
| 使用 POM | ❌ 直接用 frame |
| 截圖 | ❌ 只有最終 PASS 截圖 |
| HTML 報告 | ✅ |
| 驗證 | ✅ 每色 已选1注 / 共660 |
| ⚠️ **Selector 風險** | `get_by_text("颜色")` / `filter(has_text=re.compile(r"^绿$"))` 等 — UI 更新後需重新確認 |

---

### case04 — 號碼隨機投注
| 項目 | 狀態 |
|------|------|
| 使用 POM | ❌ 直接用 frame |
| 截圖 | ❌ 只有最終 PASS 截圖 |
| HTML 報告 | ✅ |
| 驗證 | ✅ 已选1注 / 共100 / @9.62 / 可赢额862 / 总注1 / 总额100 |
| ⚠️ **Hardcode 風險** | `可赢额862` 數值寫死 — 賠率調整後 case 會失敗 |

---

### case05 — 兩面隨機投注
| 項目 | 狀態 |
|------|------|
| 使用 POM | ❌ 直接用 frame |
| 截圖 | ❌ 只有最終 PASS 截圖 |
| HTML 報告 | ✅ |
| 驗證 | ✅ 已选1注 / 共100 / @1.96 / 可赢额96 / 总注1 / 总额100 |
| ⚠️ **Selector 風險** | `filter(has_text=re.compile(r"^两面$")).nth(1)` — 同 case02 |

---

### case06_number — 號碼完整 E2E 流程（主力）

**流程：** 首頁餘額 → 進入五分GameA → 選號 → 籌碼 → 加入購物車 → 購物車驗證 → 刪除操作 → 隨機投注 → 確認成功 → 餘額驗證 → 投注紀錄

| Step | 操作 | 狀態 |
|------|------|------|
| ① | 首頁讀取投注前餘額 (x) | ✅ |
| ② | 進入五分GameA，讀取期號 | ✅ |
| ③ | 點擊號碼 0~9，截圖（hover 視覺確認）| ✅ |
| ④ | 籌碼 10+50+100+500，驗證輸入框顯示 660 / 已选10注 / 共6,600 | ✅ |
| ⑤ | 添加→購物車，驗證 card_count == 10 | ✅ |
| ⑥ | 驗證購物車：彩種玩法 / 賠率 / 總注10 / 總額6,600 | ✅ |
| ⑥ | 驗證購物車：**成本 / 可贏額** | ❌ summary 寫了 ✅ 但代碼沒有 expect |
| ⑦ | 刪除 2 張（X），驗證 count 10→8 | ✅ |
| ⑦ | 刪除後驗證**總注/總額同步更新**（总注8 / 总额5,280）| ❌ 未實作 |
| ⑧ | 垃圾桶清空，驗證空購物車 | ✅ |
| ⑨ | 隨機選取，驗證已选1注 | ✅ |
| ⑩ | 加入購物車→投注，確認成功小卡 | ✅ |
| ⑪ | 回首頁驗餘額 = x - 660 | ✅ |
| ⑫ | 等待 5 秒（原需求 20 秒，已調整）| ⚠️ |
| ⑬ | 投注紀錄：驗證五分GameA / 660 文字 | ✅ 基本 |
| ⑬ | 投注紀錄：**詳細欄位驗證**（玩法/賠率/金額對應本次投注）| ❌ 未實作 |

---

### case06_number_click_chips_balance（舊版）
> 🗑 已被 `case06_number.py` 取代，建議刪除避免混淆。

### case07_cart_and_history（舊版）
> 🗑 已被 `case06_number.py` 取代，建議刪除避免混淆。

---

## Check Points 完整對照

### ✅ 已完成（13 項）
- 點擊籌碼 10/50/100/500 → 輸入框顯示 660
- 添加後「已选」counter 顯示正確張數
- 隨機按鈕自動選取，符合玩法規則（已选1注）
- 購物車彩種玩法文字排序（五分GameA/号码）
- 購物車賠率（@9.62）
- 購物車總注 / 總額
- 已选10注 / 共6,600 注數與投注額確認
- X 刪除單張，注單數 -1（驗 10→8）
- 垃圾桶清空購物車
- 顯示投注成功小卡
- 確認餘額與扣款數值正確
- 投注紀錄存在（彩種 + 金額文字）
- 展開詳情截圖

### ❌ 尚未完成（4 項）
| Check Point | 原因 |
|-------------|------|
| 購物車成本 / 可贏額驗證 | summary 假 ✅，代碼無 expect，待確認實際文字格式後補上 |
| 刪除後總注 / 總額數值同步 | 只驗 count，未驗金額更新 |
| 調整參數後可贏額 / 成本變化 | 完全未實作 |
| 投注紀錄詳細欄位驗證 | 只有基本文字，未驗玩法/賠率/金額是否對應本次投注 |

### ⏭ 下週實作（3 項）
- 修改獎號後確認獎號已變更
- 獎號變更後確認餘額不動
- 重派後餘額變動

---

## ⚠️ 待更新的 Selector（UI 更新後）

以下 case 的 selector 在 **五分GameA 兩面 / 顏色** UI 更新後需同步修改：

| Case | 受影響的 Selector |
|------|-----------------|
| `case02_2sidel3_click.py` | `filter(has_text=re.compile(r"^两面$")).nth(1)` / `大x1.96` / `小x1.96` |
| `case03_colors_click.py` | `get_by_text("颜色")` / `filter(^绿$)` / `filter(^黄$)` / `filter(^红$)` |
| `case05_2sidel3_random.py` | `filter(has_text=re.compile(r"^两面$")).nth(1)` |

> 更新方式：UI 改版後用 DevTools 重新 copy selector，對應修改上述三個檔案的 locator，或將這些 locator 集中移至 `GameAPage` POM class 統一管理（改一處即可）。

---

## 建議下一步行動

| 優先 | 項目 |
|------|------|
| 🔴 高 | 修掉 case06_number 的假 ✅（成本/可贏額） |
| 🔴 高 | 補刪除後總注/總額同步驗證 |
| 🟡 中 | 刪除 case06_number_click_chips_balance.py、case07_cart_and_history.py |
| 🟡 中 | 將 case02/03/05 的兩面/顏色 selector 移至 GameAPage POM，UI 更新時只需改一處 |
| 🟢 低 | case01~05 補上截圖步驟（目前只有最終 PASS 截圖）|
| 🟢 低 | case04 的 `可赢额862` 改為 regex 匹配，避免賠率調整後失敗 |
