"""
Reddit 爬虫 v4 - 集成高级关键词匹配逻辑
版本: v4.0
新功能:
1. 支持 AND/OR/NOT 关键词逻辑
2. 集成 KeywordMatcher
3. 可接收策略对象作为参数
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

# 导入关键词匹配器
from utils.keyword_matcher import KeywordMatcher

class RedditScraperV4:
    """
    Reddit 爬虫 v4 - 支持高级关键词匹配
    
    使用方式:
    1. 传统方式（向后兼容）：
       scraper = RedditScraperV4(search_keyword="python")
    
    2. 策略模式（推荐）：
       scraper = RedditScraperV4(strategy=strategy_obj)
    """
    
    def __init__(self, search_keyword=None, strategy=None, headless=True, fetch_content=True):
        """
        初始化爬虫
        
        Args:
            search_keyword: 搜索关键词（简单模式，向后兼容）
            strategy: 策略对象（高级模式，支持完整关键词逻辑）
            headless: 是否无头模式
            fetch_content: 是否爬取正文
        """
        self.strategy = strategy
        self.search_keyword = search_keyword
        self.headless = headless
        self.fetch_content = fetch_content
        self.cookies_file = "config/reddit_cookies.json"
        
        # 初始化关键词匹配器
        if strategy:
            self.keyword_matcher = KeywordMatcher(strategy)
            # 从策略中提取搜索关键词（用于构建URL）
            if strategy.keyword_logic_type == 'simple' and strategy.keywords:
                # 简单模式：使用第一个关键词作为搜索词
                self.search_keyword = strategy.keywords[0]
            elif strategy.keyword_should_have:
                # 高级模式：使用第一个 should_have 关键词
                self.search_keyword = strategy.keyword_should_have[0]
            elif strategy.keyword_must_have:
                # 使用第一个 must_have 关键词
                self.search_keyword = strategy.keyword_must_have[0]
            
            print(f"📋 使用策略: {strategy.display_name or strategy.name}")
            print(f"🔍 关键词逻辑: {self.keyword_matcher.explain_logic()}")
        else:
            self.keyword_matcher = None
            print(f"🔍 简单搜索模式: {search_keyword}")
        
        # 构建搜索URL
        if self.search_keyword:
            encoded = urllib.parse.quote(self.search_keyword)
            self.base_url = f"https://www.reddit.com/search/?q={encoded}&type=link&sort=new"
        else:
            self.base_url = "https://www.reddit.com/"
        
        self.session = SessionLocal()
    
    def scrape(self, limit=10):
        """爬取 Reddit 帖子"""
        print(f"\n{'='*60}")
        print(f"🚀 开始爬取 Reddit")
        print(f"{'='*60}")
        print(f"🌐 URL: {self.base_url}")
        print(f"📊 目标数量：{limit} 条")
        print(f"📄 是否爬取正文：{'是' if self.fetch_content else '否'}")
        
        if self.keyword_matcher:
            print(f"🎯 关键词匹配：{self.keyword_matcher.explain_logic()}")
        
        scraped_count = 0
        new_count = 0
        duplicate_count = 0
        filtered_count = 0  # ⭐ 新增：被关键词过滤的数量
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless)
            
            context_params = {
                'user_agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
                'viewport': {'width': 1920, 'height': 1080}
            }
            
            if os.path.exists(self.cookies_file):
                print(f"🔐 使用登录状态")
                context_params['storage_state'] = self.cookies_file
            
            context = browser.new_context(**context_params)
            page = context.new_page()
            
            try:
                print(f"\n📡 访问搜索页...")
                page.goto(self.base_url, wait_until='domcontentloaded', timeout=30000)
                time.sleep(3)
                
                # 获取帖子链接
                print("\n🔍 查找帖子链接...")
                post_links = page.locator('a[href*="/r/"][href*="/comments/"]').all()
                
                # 去重（相同帖子可能有多个链接）
                unique_urls = {}
                for link in post_links:
                    href = link.get_attribute('href')
                    if href:
                        # 提取 post_id
                        match = re.search(r'/comments/([^/]+)/', href)
                        if match:
                            post_id = match.group(1)
                            if post_id not in unique_urls:
                                unique_urls[post_id] = href
                
                print(f"✅ 找到 {len(unique_urls)} 个唯一帖子")
                
                # 处理帖子
                processed = 0
                for i, (post_id, url) in enumerate(list(unique_urls.items()), 1):
                    # 如果已达到目标数量，停止
                    if new_count >= limit:
                        print(f"\n✅ 已达到目标数量 {limit}，停止爬取")
                        break
                    
                    try:
                        print(f"\n{'='*60}")
                        print(f"处理第 {i} 条帖子")
                        print(f"{'='*60}")
                        
                        # 构造完整 URL
                        full_url = f"https://www.reddit.com{url}" if url.startswith('/') else url
                        
                        # 检查是否已存在
                        existing = self.session.query(RedditPost).filter_by(
                            post_id=f"t3_{post_id}"
                        ).first()
                        
                        if existing and existing.content:
                            duplicate_count += 1
                            print(f"⏭️  跳过：已存在且有内容")
                            continue
                        
                        # 访问帖子详情页
                        print(f"📡 访问详情页：{full_url[:80]}...")
                        page.goto(full_url, wait_until='domcontentloaded', timeout=30000)
                        time.sleep(2)
                        
                        # 提取数据
                        post_data = self._extract_post_detail(page, post_id)
                        
                        if post_data:
                            # ⭐ 关键词匹配检查
                            if self.keyword_matcher:
                                title = post_data.get('title', '')
                                content = post_data.get('content', '')
                                
                                print(f"   🔍 检查关键词匹配...")
                                is_match = self.keyword_matcher.match(content, title)
                                
                                if not is_match:
                                    filtered_count += 1
                                    print(f"   ⏭️  跳过：不符合关键词逻辑")
                                    continue
                            
                            # 保存帖子
                            if self._save_post(post_data):
                                new_count += 1
                                print(f"✅ 保存成功")
                                print(f"   标题：{post_data['title'][:50]}...")
                                if post_data['content']:
                                    print(f"   正文：{len(post_data['content'])} 字符")
                            else:
                                duplicate_count += 1
                                print(f"⏭️  已存在")
                            
                            scraped_count += 1
                            processed += 1
                        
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
        
        # 打印统计
        print("\n" + "="*60)
        print("📊 爬取完成！")
        print(f"   📥 爬取总数：{scraped_count}")
        print(f"   ✅ 新增帖子：{new_count}")
        print(f"   ⏭️  重复跳过：{duplicate_count}")
        if self.keyword_matcher:
            print(f"   🔍 关键词过滤：{filtered_count}")
        print("="*60)
        
        return scraped_count, new_count, duplicate_count
    
    def _extract_post_detail(self, page, post_id):
        """从详情页提取帖子数据"""
        try:
            # 等待内容加载
            time.sleep(1)
            
            # 提取标题
            title = ""
            try:
                title_elem = page.locator('h1, [slot="title"]').first
                title = title_elem.inner_text() if title_elem.count() > 0 else ""
            except:
                pass
            
            if not title:
                # 备用方案：从 meta 标签获取
                title = page.locator('meta[property="og:title"]').get_attribute('content') or ""
            
            # 提取作者
            author = ""
            try:
                author_elem = page.locator('[data-testid="post_author_link"], shreddit-post').first
                if author_elem.count() > 0:
                    author = author_elem.get_attribute('author') or "unknown"
            except:
                author = "unknown"
            
            # 提取 subreddit
            subreddit = ""
            try:
                match = re.search(r'/r/([^/]+)/', page.url)
                if match:
                    subreddit = match.group(1)
            except:
                subreddit = "unknown"
            
            # 提取正文内容
            content = ""
            if self.fetch_content:
                print("   📄 提取正文内容...")
                try:
                    selectors = [
                        '[slot="text-body"]',
                        'div[data-testid="post-content"]',
                        'div.usertext-body',
                        'div._3xX726aBn29LDbsDtzr_6E',
                        'shreddit-post div[slot="text-body"]'
                    ]
                    
                    for selector in selectors:
                        content_elem = page.locator(selector).first
                        if content_elem.count() > 0:
                            content = content_elem.inner_text()
                            if content and len(content.strip()) > 0:
                                print(f"   ✅ 成功提取正文：{len(content)} 字符")
                                break
                    
                    if not content:
                        paragraphs = page.locator('shreddit-post p').all()
                        if len(paragraphs) > 0:
                            content = '\n\n'.join([p.inner_text() for p in paragraphs if p.inner_text().strip()])
                            print(f"   ✅ 从段落提取：{len(content)} 字符")
                
                except Exception as e:
                    print(f"   ⚠️  正文提取失败：{e}")
            
            # 提取点赞数和评论数
            upvotes = 0
            comments_count = 0
            try:
                shreddit_elem = page.locator('shreddit-post').first
                if shreddit_elem.count() > 0:
                    score = shreddit_elem.get_attribute('score')
                    upvotes = int(score) if score and score.isdigit() else 0
                    
                    comment_count = shreddit_elem.get_attribute('comment-count')
                    comments_count = int(comment_count) if comment_count and comment_count.isdigit() else 0
            except:
                pass
            
            post_data = {
                'post_id': f"t3_{post_id}",
                'subreddit': subreddit,
                'title': title.strip(),
                'author': author,
                'content': content.strip() if content else None,
                'url': page.url,
                'upvotes': upvotes,
                'comments_count': comments_count,
                'created_at': self._extract_post_time(page),
                'scraped_at': datetime.now()
            }
            
            return post_data
            
        except Exception as e:
            print(f"   ❌ 提取失败：{e}")
            return None
    
    def _extract_post_time(self, page):
        """提取帖子发布时间"""
        try:
            shreddit_elem = page.locator('shreddit-post').first
            if shreddit_elem.count() > 0:
                created_timestamp = shreddit_elem.get_attribute('created-timestamp')
                if created_timestamp:
                    if 'T' in str(created_timestamp):
                        return datetime.fromisoformat(created_timestamp.replace('+0000', '+00:00'))
                    else:
                        try:
                            timestamp_ms = int(created_timestamp)
                            return datetime.fromtimestamp(timestamp_ms / 1000)
                        except (ValueError, TypeError):
                            pass
            
            time_elem = page.locator('time').first
            if time_elem.count() > 0:
                datetime_str = time_elem.get_attribute('datetime')
                if datetime_str:
                    return datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))
            
            return None
            
        except Exception as e:
            print(f"   ⚠️  时间提取失败：{e}")
            return None
    
    def _save_post(self, post_data):
        """保存帖子"""
        try:
            existing = self.session.query(RedditPost).filter_by(
                post_id=post_data['post_id']
            ).first()
            
            if existing:
                if not existing.content and post_data['content']:
                    existing.content = post_data['content']
                    existing.upvotes = post_data['upvotes']
                    existing.comments_count = post_data['comments_count']
                    self.session.commit()
                    print(f"   🔄 更新了正文内容")
                    return True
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
    """主函数 - 测试"""
    print("🕷️  Reddit 爬虫 v4 - 支持高级关键词匹配")
    print("="*60)
    
    # 测试1：简单模式（向后兼容）
    print("\n【测试1】简单模式")
    scraper = RedditScraperV4(
        search_keyword="python",
        headless=True,
        fetch_content=True
    )
    scraper.scrape(limit=5)
    
    # 测试2：策略模式（需要策略对象）
    # scraper = RedditScraperV4(strategy=strategy_obj)
    # scraper.scrape(limit=10)


if __name__ == "__main__":
    main()
