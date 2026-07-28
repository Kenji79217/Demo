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