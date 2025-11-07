from playwright.sync_api import sync_playwright

print("🧪 正在测试 Playwright...")
try:
    with sync_playwright() as p:
        print("📦 启动 Chromium 浏览器...")
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        print("🌐 访问测试网站...")
        page.goto("https://example.com")
        title = page.title()
        print(f"✅ 成功！页面标题：{title}")
        browser.close()
        print("✅ Playwright 完全正常，可以开始爬虫项目了！")
except Exception as e:
    print(f"❌ 错误：{e}")
