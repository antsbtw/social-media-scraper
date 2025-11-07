"""
Reddit 爬虫 - 支持 Cookie 登录
"""
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from datetime import datetime
import sys
import os
import time
import urllib.parse
import json

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.models import RedditPost, SessionLocal
from config.settings import REDDIT_CONFIG, PLAYWRIGHT_CONFIG


class RedditScraper:
    """Reddit 爬虫类 - 支持登录"""
    
    def __init__(self, subreddit=None, headless=True, search_keyword=None):
        self.subreddit = subreddit or REDDIT_CONFIG['target_subreddit']
        self.headless = headless if headless is not None else PLAYWRIGHT_CONFIG['headless']
        self.search_keyword = search_keyword
        self.cookies_file = "config/reddit_cookies.json"
        
        if self.search_keyword:
            encoded_keyword = urllib.parse.quote(self.search_keyword)
            self.base_url = f"https://www.reddit.com/search/?q={encoded_keyword}&type=link&sort=new"
        else:
            self.base_url = f"https://www.reddit.com/r/{self.subreddit}/"
        
        self.session = SessionLocal()
    
    def scrape(self, limit=10):
        """爬取 Reddit 帖子"""
        if self.search_keyword:
            print(f"🚀 开始搜索关键词：{self.search_keyword}")
        else:
            print(f"🚀 开始爬取 r/{self.subreddit}...")
        
        print(f"📊 目标数量：{limit} 条帖子")
        print(f"🌐 URL: {self.base_url}")
        
        # 检查 Cookie 文件
        if not os.path.exists(self.cookies_file):
            print("\n❌ 未找到登录 Cookie！")
            print("💡 请先运行：python3 login_reddit.py")
            return 0, 0, 0
        
        print(f"🔐 使用保存的登录状态：{self.cookies_file}")
        
        scraped_count = 0
        new_count = 0
        duplicate_count = 0
        
        with sync_playwright() as p:
            print(f"🌐 启动浏览器（headless={self.headless}）...")
            browser = p.chromium.launch(headless=self.headless)
            
            # 加载保存的 Cookie
            context = browser.new_context(
                storage_state=self.cookies_file,
                user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
                viewport={'width': 1920, 'height': 1080}
            )
            page = context.new_page()
            
            try:
                print(f"📡 正在访问 {self.base_url}...")
                page.goto(self.base_url, wait_until='domcontentloaded', timeout=30000)
                
                print("⏳ 等待页面加载...")
                time.sleep(3)
                
                # 保存截图
                os.makedirs('logs', exist_ok=True)
                page.screenshot(path='logs/reddit_page_logged_in.png')
                print("📸 页面截图已保存")
                
                # 查找帖子
                print("🔍 查找帖子元素...")
                try:
                    page.wait_for_selector('shreddit-post', timeout=10000)
                    posts = page.locator('shreddit-post').all()
                    print(f"✅ 找到 {len(posts)} 条帖子")
                except PlaywrightTimeout:
                    print("❌ 未找到帖子元素")
                    print("💡 可能原因：搜索无结果或页面结构变化")
                    return 0, 0, 0
                
                # 处理帖子
                for i, post in enumerate(posts[:limit], 1):
                    try:
                        print(f"\n--- 处理第 {i}/{min(limit, len(posts))} 条帖子 ---")
                        post_data = self._extract_post_data(post)
                        
                        if post_data:
                            if self._save_post(post_data):
                                new_count += 1
                                print(f"✅ 保存：{post_data['title'][:50]}...")
                            else:
                                duplicate_count += 1
                                print(f"⏭️  跳过：{post_data['title'][:50]}...")
                            scraped_count += 1
                        
                    except Exception as e:
                        print(f"❌ 处理帖子 {i} 时出错：{e}")
                        continue
                
            except Exception as e:
                print(f"❌ 爬取过程出错：{e}")
                import traceback
                traceback.print_exc()
            
            finally:
                browser.close()
                self.session.close()
        
        print("\n" + "="*60)
        print("📊 爬取完成！")
        print(f"   📥 爬取总数：{scraped_count}")
        print(f"   ✅ 新增帖子：{new_count}")
        print(f"   ⏭️  重复跳过：{duplicate_count}")
        print("="*60)
        
        return scraped_count, new_count, duplicate_count
    
    def _extract_post_data(self, post_element):
        """提取帖子数据"""
        try:
            post_id = post_element.get_attribute('id') or post_element.get_attribute('post-id')
            
            title_elem = post_element.locator('[slot="title"]').first
            title = title_elem.inner_text() if title_elem.count() > 0 else "无标题"
            
            author = post_element.get_attribute('author') or "unknown"
            permalink = post_element.get_attribute('permalink')
            url = f"https://www.reddit.com{permalink}" if permalink else ""
            
            score = post_element.get_attribute('score')
            upvotes = int(score) if score and score.isdigit() else 0
            
            comment_count = post_element.get_attribute('comment-count')
            comments_count = int(comment_count) if comment_count and comment_count.isdigit() else 0
            
            content = ""
            try:
                content_elem = post_element.locator('[slot="text-body"]').first
                if content_elem.count() > 0:
                    content = content_elem.inner_text()
            except:
                pass
            
            subreddit = self.subreddit
            if self.search_keyword:
                subreddit_attr = post_element.get_attribute('subreddit-prefixed-name')
                if subreddit_attr:
                    subreddit = subreddit_attr.replace('r/', '')
            
            post_data = {
                'post_id': post_id or f"reddit_{int(time.time() * 1000)}",
                'subreddit': subreddit,
                'title': title.strip(),
                'author': author,
                'content': content.strip() if content else None,
                'url': url,
                'upvotes': upvotes,
                'comments_count': comments_count,
                'created_at': datetime.now(),
                'scraped_at': datetime.now()
            }
            
            return post_data
            
        except Exception as e:
            print(f"   ❌ 提取数据失败：{e}")
            return None
    
    def _save_post(self, post_data):
        """保存帖子"""
        try:
            existing = self.session.query(RedditPost).filter_by(
                post_id=post_data['post_id']
            ).first()
            
            if existing:
                return False
            
            post = RedditPost(**post_data)
            self.session.add(post)
            self.session.commit()
            return True
            
        except Exception as e:
            self.session.rollback()
            print(f"   ❌ 保存失败：{e}")
            return False


def main():
    """主函数"""
    print("🕷️  Reddit 爬虫 - 搜索关键词：翻墙")
    print("="*60)
    
    scraper = RedditScraper(
        search_keyword="翻墙",
        headless=True
    )
    
    scraper.scrape(limit=10)


if __name__ == "__main__":
    main()
