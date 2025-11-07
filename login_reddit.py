"""
Reddit 登录脚本 - 手动登录并保存 Cookie
"""
from playwright.sync_api import sync_playwright
import json
import os

def login_reddit():
    """
    打开浏览器，手动登录 Reddit，然后保存 Cookie
    """
    print("🔐 Reddit 登录助手")
    print("="*60)
    print("📝 说明：")
    print("   1. 浏览器会自动打开 Reddit 登录页面")
    print("   2. 请手动登录你的 Reddit 账号")
    print("   3. 登录成功后，在终端按回车键")
    print("   4. Cookie 会自动保存，以后就不需要再登录了")
    print("="*60)
    input("\n按回车键开始...")
    
    with sync_playwright() as p:
        print("\n🌐 启动浏览器...")
        browser = p.chromium.launch(headless=False)  # 显示浏览器
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        )
        page = context.new_page()
        
        # 访问 Reddit 登录页面
        print("📡 打开 Reddit 登录页面...")
        page.goto("https://www.reddit.com/login/")
        
        print("\n" + "="*60)
        print("👉 请在浏览器中登录你的 Reddit 账号")
        print("👉 登录成功后，回到终端按回车键")
        print("="*60)
        input("\n登录完成后，按回车键继续...")
        
        # 保存 Cookie
        cookies_dir = "config"
        os.makedirs(cookies_dir, exist_ok=True)
        cookies_file = f"{cookies_dir}/reddit_cookies.json"
        
        # 保存认证状态
        storage_state = context.storage_state(path=cookies_file)
        
        print(f"\n✅ Cookie 已保存到：{cookies_file}")
        print("✅ 以后运行爬虫会自动使用这个登录状态")
        
        # 验证登录状态
        print("\n🧪 验证登录状态...")
        page.goto("https://www.reddit.com/")
        
        try:
            # 检查是否有用户菜单（说明已登录）
            user_menu = page.locator('[id^="USER_DROPDOWN"]').first
            if user_menu.is_visible(timeout=3000):
                print("✅ 登录状态验证成功！")
            else:
                print("⚠️  可能未登录，请重试")
        except:
            print("⚠️  无法验证登录状态，但 Cookie 已保存")
        
        print("\n按回车键关闭浏览器...")
        input()
        
        browser.close()
        print("\n✅ 完成！现在可以运行爬虫了")

if __name__ == "__main__":
    login_reddit()
