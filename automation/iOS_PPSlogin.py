import re
from playwright.sync_api import Playwright, sync_playwright, expect

# account and password need to change
def run(playwright: Playwright) -> None:
    browser = playwright.webkit.launch(headless=False)
    context = browser.new_context(**playwright.devices["iPhone 13 Pro"], ignore_https_errors=True)
    page = context.new_page()
    page.goto("https://your-app.example.com/zh-CN/login")
    page.locator("div:nth-child(2) > div:nth-child(2) > div > div > div > .css-175oi2r > svg").click()
    page.get_by_text("Login/Register").click()
    page.get_by_test_id("Account").click(force=True)
    page.get_by_test_id("Account").type("YOUR_TEST_ACCOUNT", delay=100)
    page.get_by_test_id("Password").click(force=True)
    page.get_by_test_id("Password").type("YOUR_TEST_PASSWORD", delay=100)
    page.get_by_text("Log in").click()
    page.locator("div").filter(has_text=re.compile(r"^OK$")).first.click()
    page.get_by_role("button", name="Game").click()
    page.locator("div").filter(has_text=re.compile(r"^Lottery$")).nth(2).click()
    expect(page.get_by_text("Lottery")).to_be_visible()

    # ---------------------
    context.storage_state(path="auth.json")
    context.close()
    browser.close()


with sync_playwright() as playwright:
    run(playwright)
