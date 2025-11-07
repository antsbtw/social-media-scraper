from playwright.sync_api import sync_playwright
import json
import time
import os

print("🔍 测试 X Cookie")
print("="*60)

# --- 1. 加载和清洗 Cookie ---
try:
    # 修正 JSON 结构问题：直接加载列表
    with open('config/x_cookies.json', 'r') as f:
        cookies_raw = json.load(f)
except FileNotFoundError:
    print("❌ 错误: 找不到 config/x_cookies.json 文件。请检查路径。")
    exit(1)
except json.JSONDecodeError:
    print("❌ 错误: config/x_cookies.json 文件格式错误，无法解析。")
    exit(1)
    
# 修正 Playwright 格式问题：标准化 sameSite 属性
cleaned_cookies = []
for cookie in cookies_raw:
    # 复制一份，避免修改原始数据源
    c = cookie.copy()
    
    # 检查 sameSite 属性，Playwright 只接受 'Strict', 'Lax', 'None'
    same_site_value = c.get('sameSite')
    
    # 如果 sameSite 无效或缺失，设置为 'Lax' 作为默认值
    if same_site_value not in ['Strict', 'Lax', 'None']:
        c['sameSite'] = 'Lax'
        
    cleaned_cookies.append(c)

cookies = cleaned_cookies
print(f"📋 Cookie 数量：{len(cookies)}")
print(f"✅ Cookie 数据已清洗，准备 Playwright")
# --- 结束 Cookie 加载和清洗 ---

# 确保 logs 目录存在
if not os.path.exists('logs'):
    os.makedirs('logs')

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    
    # 修正 Playwright context：使用 add_cookies 替代 storage_state 文件路径
    context = browser.new_context()
    
    if cookies:
        # 将清洗后的 cookies 列表添加到 context
        context.add_cookies(cookies) 
        
    page = context.new_page()
    
    print("\n📡 访问 X 首页...")
    # 增加超时时间，避免网络慢导致失败
    try:
        page.goto("https://x.com/home", timeout=60000) 
        time.sleep(5)
    except Exception as e:
        print(f"⚠️ 访问 X 首页失败 (超时或网络错误): {e}")
        browser.close()
        exit(1)
        
    
    screenshot_path = 'logs/x_test_home.png'
    page.screenshot(path=screenshot_path)
    print(f"📸 截图：{screenshot_path}")
    
    # 检查是否登录
    current_url = page.url
    print(f"🌐 当前 URL：{current_url}")
    
    # X/Twitter 会重定向到 'i/flow/login' 或包含 'login' 关键词的页面
    if "login" in current_url or "signin" in current_url or "auth" in current_url:
        print("❌ Cookie 已过期、无效或权限不足，页面跳转到登录页。")
    else:
        print("✅ Cookie 可能有效，成功停留在主页或时间线。")
        
        # 尝试访问搜索页
        print("\n📡 访问搜索页...")
        page.goto("https://x.com/search?q=test&src=typed_query", timeout=60000)
        time.sleep(5)
        
        search_screenshot_path = 'logs/x_search_test.png'
        page.screenshot(path=search_screenshot_path)
        print(f"📸 搜索页截图：{search_screenshot_path}")
        
    browser.close()
    print("\n任务完成，浏览器已关闭。")

# 修正：移除命令行中错误的截图路径和多余的命令