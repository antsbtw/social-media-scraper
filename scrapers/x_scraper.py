"""
X (Twitter) 爬虫
"""
from playwright.sync_api import sync_playwright
from datetime import datetime
import sys
import os
import time
import urllib.parse
import re
import json
from typing import Optional, Dict

# 导入数据库模型
from database.models import XPost, SessionLocal


class XScraper:
    """X (Twitter) 爬虫"""
    
    def __init__(self, search_keyword=None, headless=True):
        # 获取当前文件所在目录的绝对路径
        import os
        scraper_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(scraper_dir)
        self.search_keyword = search_keyword
        self.headless = headless
        # 【关键修改】将 cookies 路径从 "config/x_cookies.json" 
        # 修改为 "../config/x_cookies.json"，指向上一级目录
        self.cookies_file = os.path.join(project_root, "config", "x_cookies.json") 
        
        # 使用 'latest' 筛选器代替 'live'，更加稳定
        if self.search_keyword:
            encoded = urllib.parse.quote(self.search_keyword)
            self.base_url = f"https://x.com/search?q={encoded}&src=typed_query&f=latest"
        else:
            self.base_url = "https://x.com/home"
        
        self.session = SessionLocal()

    def _load_and_clean_cookies(self) -> Optional[list]:
        """加载并清洗 Cookie，以解决 sameSite 错误"""
        if not os.path.exists(self.cookies_file):
            return None
        
        try:
            with open(self.cookies_file, 'r') as f:
                # 关键修正：直接加载 JSON 列表
                cookies_raw = json.load(f)
                
            cleaned_cookies = []
            for cookie in cookies_raw:
                c = cookie.copy()
                # 关键修正：确保 sameSite 值合法
                same_site_value = c.get('sameSite')
                # Playwright 只接受 'Strict', 'Lax', 'None'
                if same_site_value not in ['Strict', 'Lax', 'None']:
                    c['sameSite'] = 'Lax'
                
                # 确保 domain 存在，否则 Playwright 会报错
                if 'domain' not in c:
                    continue 

                cleaned_cookies.append(c)
                
            return cleaned_cookies
            
        except Exception as e:
            print(f"❌ Cookie file loading/cleaning failed: {e}")
            return None
            
    
    def scrape(self, limit=10):
        """爬取 X 推文"""
        print(f"🚀 Starting X keyword search: {self.search_keyword}")
        print(f"📊 Target count: {limit} posts")
        print(f"🌐 URL: {self.base_url}")
        
        cookies = self._load_and_clean_cookies()
        if not cookies:
            print("\n❌ X login Cookie not found or failed to load!")
            return 0, 0, 0
            
        print(f"🔐 Using {len(cookies)} Cookies for login status")
        
        scraped_count = 0
        new_count = 0
        duplicate_count = 0
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless)
            
            # 关键修正：移除 storage_state，使用 add_cookies
            context = browser.new_context(
                user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
                viewport={'width': 1920, 'height': 1080}
            )
            # 关键修正：手动添加 Cookies
            context.add_cookies(cookies) 
            
            page = context.new_page()
            
            try:
                print(f"📡 Accessing X search page...")
                page.goto(self.base_url, wait_until='domcontentloaded', timeout=60000) 
                
                # Check for redirect to login page
                if "login" in page.url or "signin" in page.url or "auth" in page.url:
                    print(f"❌ Login failed! Cookie expired or invalid. Current URL: {page.url}")
                    # Screenshot for debugging
                    os.makedirs('logs', exist_ok=True)
                    page.screenshot(path='logs/x_login_failed.png')
                    print("📸 Screenshot of failed login page saved to logs/x_login_failed.png")
                    browser.close()
                    return 0, 0, 0

                print("⏳ Waiting for tweets to load...")
                time.sleep(3) 
                
                os.makedirs('logs', exist_ok=True)
                page.screenshot(path='logs/x_page.png')
                print("📸 Screenshot saved to logs/x_page.png")
                
                # Scroll to load more tweets
                print("📜 Scrolling page to load more content...")
                for i in range(5): # Increase scroll count to ensure loading
                    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    time.sleep(2)
                
                # Find tweet elements
                print("\n🔍 Finding tweet elements...")
                
                # Use the most reliable selector
                TWEET_SELECTOR = 'article[data-testid="tweet"]'
                tweets = page.locator(TWEET_SELECTOR).all()
                
                if len(tweets) == 0:
                    print(f"❌ No tweet elements found (Search result: {page.url})")
                    print("💡 Possible reason: no results for search keyword or selector changed.")
                    return 0, 0, 0
                
                print(f"✅ Found {len(tweets)} tweet elements")
                
                # Process tweets
                processed_ids = set()
                for i, tweet in enumerate(tweets, 1): 
                    try:
                        if scraped_count >= limit:
                            break
                        
                        print(f"\n{'='*60}")
                        print(f"Processing tweet element {i}")
                        print(f"{'='*60}")
                        
                        tweet_data = self._extract_tweet_data(tweet) 
                        
                        if tweet_data and tweet_data['post_id'] not in processed_ids:
                            processed_ids.add(tweet_data['post_id'])
                            
                            if self._save_tweet(tweet_data):
                                new_count += 1
                                print(f"✅ Save successful")
                                print(f"   @{tweet_data['username']}: {tweet_data['content'][:50]}...")
                            else:
                                duplicate_count += 1
                                print(f"⏭️  Already exists")
                            
                            scraped_count += 1
                        
                    except Exception as e:
                        print(f"❌ Error processing tweet {i}: {e}")
                        import traceback
                        traceback.print_exc()
                        continue
                
            except Exception as e:
                print(f"❌ Scraping error: {e}")
                import traceback
                traceback.print_exc()
            
            finally:
                browser.close()
                self.session.close()
        
        print("\n" + "="*60)
        print("📊 Scraping complete!")
        print(f"   📥 Total scraped: {scraped_count}")
        print(f"   ✅ New posts added: {new_count}")
        print(f"   ⏭️  Duplicates skipped: {duplicate_count}")
        print("="*60)
        
        return scraped_count, new_count, duplicate_count
    
    # 提取推文数据
    def _extract_tweet_data(self, tweet_element) -> Optional[Dict]: 
        """Extracts tweet data"""
        try:
            # --- Extract URL and Post ID ---
            link_elem = tweet_element.locator('a[href*="/status/"]').first
            if link_elem.count() == 0:
                # Might be an ad or promoted post, skip
                return None
            
            href = link_elem.get_attribute('href')
            
            match = re.search(r'/status/(\d+)', href)
            if not match:
                return None
            post_id = match.group(1)
            
            # --- Extract username and display name ---
            username = "unknown"
            username_match = re.search(r'/([^/]+)/status/', href)
            if username_match:
                username = username_match.group(1)
            
            display_name = username
            try:
                # Try to get display name (usually in the first child element)
                name_elem = tweet_element.locator('div[data-testid="User-Name"] div[role="link"]').first
                if name_elem.count() > 0:
                    display_name = name_elem.inner_text().split('\n')[0]
            except:
                pass
            
            # --- Extract tweet content ---
            content = ""
            try:
                # Try finding the primary content container
                content_elem = tweet_element.locator('div[data-testid="tweetText"] div').first
                if content_elem.count() == 0:
                    # Backup selector: find text nodes with language attribute
                    content_elem = tweet_element.locator('div[lang]').first
                    
                if content_elem.count() > 0:
                    content = content_elem.inner_text()
            except:
                pass
            
            # --- Extract interaction data ---
            likes = 0
            retweets = 0
            replies = 0
            views = 0 # Views are hard to get reliably without API
            
            try:
                def _get_interaction_count(data_testid):
                    button_locator = tweet_element.locator(f'button[data-testid="{data_testid}"]')
                    if button_locator.count() == 0:
                        return 0
                    
                    # Find the number span/div inside the button
                    count_text_locator = button_locator.locator('span span').first
                    if count_text_locator.count() > 0:
                        text = count_text_locator.inner_text()
                        if text:
                            text = text.replace(',', '')
                            if 'K' in text:
                                return int(float(text.replace('K', '')) * 1000)
                            if 'M' in text:
                                return int(float(text.replace('M', '')) * 1000000)
                            # Handle empty string or non-digit text
                            return int(text) if text.isdigit() else 0
                    return 0

                replies = _get_interaction_count("reply")
                retweets = _get_interaction_count("retweet")
                likes = _get_interaction_count("like")

            except Exception as e:
                # print(f"   ❌ Interaction data extraction failed: {e}")
                pass
            
            # Construct full URL
            url = f"https://x.com{href}" if href.startswith('/') else href
            
            tweet_data = {
                'post_id': post_id,
                'username': username,
                'display_name': display_name,
                'content': content.strip() if content else None,
                'url': url,
                'likes': likes,
                'retweets': retweets,
                'replies': replies,
                'views': views,
                'posted_at': self._extract_post_time(tweet_element), # Corrected call
                'scraped_at': datetime.now()
            }
            
            return tweet_data
            
        except Exception as e:
            # print(f"   ❌ Extraction failed: {e}")
            return None
            
    def _extract_post_time(self, tweet_element) -> Optional[datetime]:
        """Extracts the post time from the tweet element"""
        try:
            # Find the time element, which usually contains a 'datetime' attribute with the ISO 8601 string
            time_elem = tweet_element.locator('time').first
            if time_elem.count() > 0:
                datetime_str = time_elem.get_attribute('datetime')
                if datetime_str:
                    # Parse the ISO 8601 string
                    return datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))
            
            # As a fallback, try to extract from the link element's title/inner text if needed
            # For simplicity and reliability, relying on the 'time' tag is best.
            return datetime.now() # Fallback to now if time cannot be found
        except Exception as e:
            print(f"   ❌ Time extraction failed: {e}")
            return datetime.now()


    def _save_tweet(self, tweet_data):
        """保存推文到数据库"""
        try:
            # 检查是否已存在
            existing = self.session.query(XPost).filter_by(
                post_id=tweet_data['post_id']
            ).first()
            
            if existing:
                return False
            
            # 保存到数据库
            tweet = XPost(**tweet_data)
            self.session.add(tweet)
            self.session.commit()
            return True
            
        except Exception as e:
            self.session.rollback()
            print(f"   ❌ 保存失败: {e}")
            return False


def main():
    """Main function"""
    print("🕷️  X (Twitter) Scraper")
    print("="*60)
    
    scraper = XScraper(
        search_keyword="我们需要一个更好的工具", # Use a more needs-based keyword for testing
        headless=True
    )
    
    scraper.scrape(limit=10)


if __name__ == "__main__":
    # Ensure the config directory exists for the cookie file path
    # NOTE: Since the file is expected in the parent directory (../config/), 
    # we don't need to create the 'config' folder here, as it's outside 'scrapers/'.
    
    # We will check for the parent config directory existence for user convenience
    config_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'config')
    cookies_file_path = os.path.join(config_dir, 'x_cookies.json')
    
    if not os.path.exists(config_dir):
        # If the parent config directory is missing, create it
        os.makedirs(config_dir)
        print(f"Created directory: {config_dir}")

    # FIX: Update the printed message to reflect the correct path relative to the scraper script
    print(f"Please place your X cookies (JSON list format) in {cookies_file_path}")
    
    main()