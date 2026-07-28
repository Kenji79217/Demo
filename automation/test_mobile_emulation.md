# **Playwright : Mobile 模擬器 QA筆記**

筆記連結: https://hackmd.io/@-D1wFpMhTz-GMJkW70E23g/r1DT-qAQxe



## 目標說明

> **這個模擬器的目標為**
> - 建立自動化測試環境，模擬手機裝置尺寸/特性，快速驗證行動版畫面與流程。
> - 提供可複用的範例程式碼與操作指令，協助QA及開發團隊進行跨裝置UI與功能驗證。
> - 協助 full regression test 節省一點時間成本



## 適用情境

> - 行動網頁測試 Mweb
> - 不同機型尺寸（如iPhone、Pixel）UI驗證
> - 截圖產生、流程回歸測試
> - 登入態驗證（可載入auth.json直接進行後續操作）


## 開始執行與指令
**檔名:test_mobile_emulation.py**
```
from playwright.sync_api import sync_playwright

def run_mobile_emulation():
    with sync_playwright() as p:
        devices = p.devices

        iphone = devices["iPhone 13 Pro"]
        pixel = devices["Pixel 5"]
        url = "https://your-app.example.com/zh-CN/home"

# iPhone 13 Pro 
        browser = p.webkit.launch(headless=False)
        context = browser.new_context(**iphone, ignore_https_errors=True)
        page = context.new_page()
        page.goto(url)
        page.wait_for_timeout(5000) 
        page.screenshot(path="screenshot_iphone13pro.png")  
        context.close()
        browser.close()

# Pixel 5
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(**pixel, ignore_https_errors=True)
        page = context.new_page()
        page.goto(url)
        page.wait_for_timeout(5000) 
        page.screenshot(path="screenshot_pixel5.png")
        context.close()
        browser.close()

if __name__ == "__main__":
    run_mobile_emulation()
```


## :fire: ↓↓↓ 接下來的指令都要在終端機執行 ↓↓↓ :fire: 


- 執行登入頁面並產出 auth.json 檔
```
playwright codegen --device="iPhone 13 Pro" --ignore-https-errors --save-storage=auth.json https://your-app.example.com/zh-CN/home
```


- 拿到 auth.json 後執行功能測試點擊功能產出程式碼
```
playwright codegen --device="iPhone 13 Pro" --ignore-https-errors --load-storage=auth.json https://your-app.example.com/zh-CN/home
```

- 執行確認此模擬器是否安裝成功
```
pytest test_mobile_emulation.py
```

- Case程式碼內可以添加截圖指令 (檔名請自行更改)
```
page.screenshot(path="Case02_screenshot_iphone13pro.png")
```

