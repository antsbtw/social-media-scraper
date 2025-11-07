"""
Reddit 爬虫 v2 - 改进的元素选择器
"""
from playwright.sync_api import sync_playwright
from datetime import datetime
import sys
import os
import time
import urllib.parse
import re

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.models import RedditPost, SessionLocal


class RedditScraperV2:
    """Reddit 爬虫 v2 - 改进版"""
    
    def __init__(self, search_keyword=None, headless=True):
        self.search_keyword = search_keyword
        self.headless = headless
        self.cookies_file = "config/reddit_cookies.json"
        
        if self.search_keyword:
            encoded = urllib.parse.quote(self.search_keyword)
            self.base_url = f"https://www.reddit.com/search/?q={encoded}&type=link&sort=new"
        else:
            self.base_url = "https://www.reddit.com/"
        
        self.session = SessionLocal()
    
    def scrape(self, limit=10):
        """爬取 Reddit 帖子"""
        print(f"🚀 开始搜索关键词：{self.search_keyword}")
        print(f"📊 目标数量：{limit} 条")
        print(f"🌐 URL: {self.base_url}")
        
        scraped_count = 0
        new_count = 0
        duplicate_count = 0
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless)
            
            # 尝试加载 Cookie（如果存在）
            context_params = {
                'user_agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
                'viewport': {'width': 1920, 'height': 1080}
            }
            
            if os.path.exists(self.cookies_file):
                print(f"🔐 尝试使用登录状态：{self.cookies_file}")
                context_params['storage_state'] = self.cookies_file
            else:
                print("⚠️  未找到 Cookie，使用匿名模式")
            
            context = browser.new_context(**context_params)
            page = context.new_page()
            
            try:
                print(f"📡 访问页面...")
                page.goto(self.base_url, wait_until='domcontentloaded', timeout=30000)
                
                print("⏳ 等待内容加载...")
                time.sleep(4)
                
                # 保存截图
                os.makedirs('logs', exist_ok=True)
                page.screenshot(path='logs/reddit_v2.png')
                print("📸 截图已保存")
                
                # 尝试多种选择器查找帖子
                print("\n🔍 查找帖子...")
                posts = []
                
                selectors_to_try = [
                    ('shreddit-post', '新版元素'),
                    ('article[data-testid*="post"]', 'Article 元素'),
                    ('[data-click-id="background"]', '背景点击区域'),
                    ('div[data-testid="post-container"]', '帖子容器'),
                ]
                
                for selector, name in selectors_to_try:
                    try:
                        elements = page.locator(selector).all()
                        if len(elements) > 0:
                            print(f"   ✅ 使用 {name}：找到 {len(elements)} 个元素")
                            posts = elements
                            break
                    except:
                        continue
                
                if len(posts) == 0:
                    print("❌ 未找到帖子元素")
                    print("💡 尝试通过文本内容提取...")
                    
                    # 备用方案：直接解析页面内容
                    html = page.content()
                    
                    # 查找 subreddit 链接作为帖子标识
                    post_links = page.locator('a[href*="/r/"][href*="/comments/"]').all()
                    print(f"   🔍 找到 {len(post_links[:limit])} 个帖子链接")
                    
                    for i, link in enumerate(post_links[:limit], 1):
                        try:
                            print(f"\n--- 处理第 {i}/{min(limit, len(post_links))} 条帖子 ---")
                            
                            href = link.get_attribute('href')
                            
                            # 从 href 提取信息
                            # 格式: /r/subreddit/comments/post_id/title/
                            match = re.search(r'/r/([^/]+)/comments/([^/]+)/([^/]+)', href)
                            if not match:
                                continue
                            
                            subreddit = match.group(1)
                            post_id = match.group(2)
                            title_slug = match.group(3)
                            
                            # 获取标题文本
                            title = link.inner_text().strip()
                            if not title or len(title) < 3:
                                continue
                            
                            url = f"https://www.reddit.com{href}" if href.startswith('/') else href
                            
                            post_data = {
                                'post_id': f"t3_{post_id}",
                                'subreddit': subreddit,
                                'title': title,
                                'author': 'unknown',
                                'content': None,
                                'url': url,
                                'upvotes': 0,
                                'comments_count': 0,
                                'created_at': datetime.now(),
                                'scraped_at': datetime.now()
                            }
                            
                            if self._save_post(post_data):
                                new_count += 1
                                print(f"✅ 保存：{title[:50]}...")
                            else:
                                duplicate_count += 1
                                print(f"⏭️  跳过：{title[:50]}...")
                            
                            scraped_count += 1
                            
                        except Exception as e:
                            print(f"❌ 处理帖子 {i} 出错：{e}")
                            continue
                
                else:
                    # 使用找到的元素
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
                            print(f"❌ 处理帖子 {i} 出错：{e}")
                            continue
                
            except Exception as e:
                print(f"❌ 爬取出错：{e}")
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
            
            subreddit = "unknown"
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
            print(f"   ❌ 提取失败：{e}")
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
    print("🕷️  Reddit 爬虫 v2 - 改进版")
    print("="*60)
    
    scraper = RedditScraperV2(
        search_keyword="翻墙",
        headless=True
    )
    
    scraper.scrape(limit=10)


if __name__ == "__main__":
    main()
