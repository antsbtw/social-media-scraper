"""
爬虫任务执行器 - 负责执行具体的爬虫任务
"""
import sys
import os
from datetime import datetime
from typing import Dict, List, Tuple
import logging

from concurrent.futures import ThreadPoolExecutor
import asyncio
import time

# 添加项目路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from strategy.strategy_manager import get_strategy_manager
from config.config_manager import get_config
from scrapers.reddit_scraper_v3 import RedditScraperV3 as RedditScraperV3
from scrapers.x_scraper import XScraper

logger = logging.getLogger(__name__)

def _get_strategy_keywords(strategy):
    """
    获取策略的所有搜索关键词（支持简单模式和高级模式）
    
    Returns:
        list: 用于搜索的关键词列表
    """
    if hasattr(strategy, 'keyword_logic_type') and strategy.keyword_logic_type == 'advanced':
        keywords = []
        if hasattr(strategy, 'keyword_must_have') and strategy.keyword_must_have:
            keywords.extend(strategy.keyword_must_have)
        if hasattr(strategy, 'keyword_should_have') and strategy.keyword_should_have:
            keywords.extend(strategy.keyword_should_have)
        return keywords
    
    if hasattr(strategy, 'keywords') and strategy.keywords:
        return strategy.keywords
    
    return []


class ScraperTask:
    """爬虫任务执行器"""
    
    def __init__(self):
        self.config = get_config()
        self.stats = {
            'total_runs': 0,
            'successful_runs': 0,
            'failed_runs': 0,
            'last_run_time': None,
            'last_run_status': None,
            'total_scraped': 0
        }
    
    def execute_reddit(self, keyword: str) -> Tuple[int, int, int]:
        """
        执行 Reddit 爬虫任务
        
        Args:
            keyword: 搜索关键词
        
        Returns:
            (总爬取数, 新增数, 重复数)
        """
        try:
            config = self.config.get_platform_config('reddit')
            
            logger.info(f"🔵 开始 Reddit 爬虫任务 - 关键词: {keyword}")
            
            scraper = RedditScraperV3(
                search_keyword=keyword,
                headless=config.get('headless', True),
                fetch_content=config.get('fetch_content', True)
            )
            
            limit = config.get('limit', 20)
            scraped, new, duplicate = scraper.scrape(limit=limit)
            
            logger.info(f"✅ Reddit 爬取完成 - 关键词: {keyword}")
            logger.info(f"   总计: {scraped}, 新增: {new}, 重复: {duplicate}")
            
            return scraped, new, duplicate
            
        except Exception as e:
            logger.error(f"❌ Reddit 爬虫失败 - 关键词: {keyword}, 错误: {e}", exc_info=True)
            raise
    
    def execute_x(self, keyword: str) -> Tuple[int, int, int]:
        """
        执行 X (Twitter) 爬虫任务
        
        Args:
            keyword: 搜索关键词
        
        Returns:
            (总爬取数, 新增数, 重复数)
        """
        try:
            config = self.config.get_platform_config('x')
            
            logger.info(f"🔵 开始 X 爬虫任务 - 关键词: {keyword}")
            
            scraper = XScraper(
                search_keyword=keyword,
                headless=config.get('headless', True)
            )
            
            limit = config.get('limit', 20)
            scraped, new, duplicate = scraper.scrape(limit=limit)
            
            logger.info(f"✅ X 爬取完成 - 关键词: {keyword}")
            logger.info(f"   总计: {scraped}, 新增: {new}, 重复: {duplicate}")
            
            return scraped, new, duplicate
            
        except Exception as e:
            logger.error(f"❌ X 爬虫失败 - 关键词: {keyword}, 错误: {e}", exc_info=True)
            raise
    
    def execute_all(self) -> Dict[str, any]:
        """
        执行所有启用平台的爬虫任务
        
        Returns:
            任务执行结果统计
        """
        start_time = datetime.now()
        results = {
            'start_time': start_time,
            'platforms': {},
            'total_scraped': 0,
            'total_new': 0,
            'total_duplicate': 0,
            'errors': []
        }
        
        logger.info("=" * 80)
        logger.info(f"🚀 开始执行爬虫任务 - {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("=" * 80)
        
        # 重新加载配置（支持热重载）
        self.config.reload()
        
        # 获取启用的平台
        enabled_platforms = self.config.get_all_enabled_platforms()
        logger.info(f"📋 启用的平台: {', '.join(enabled_platforms)}")
        
        if not enabled_platforms:
            logger.warning("⚠️  没有启用任何平台！")
            return results
        
        # 执行 Reddit 爬虫
        if 'reddit' in enabled_platforms:
            results['platforms']['reddit'] = self._execute_platform_tasks(
                platform='reddit',
                executor=self.execute_reddit
            )
        
        # 执行 X 爬虫
        if 'x' in enabled_platforms:
            results['platforms']['x'] = self._execute_platform_tasks(
                platform='x',
                executor=self.execute_x
            )
        
        # 汇总统计
        for platform, data in results['platforms'].items():
            results['total_scraped'] += data['total_scraped']
            results['total_new'] += data['total_new']
            results['total_duplicate'] += data['total_duplicate']
            results['errors'].extend(data['errors'])
        
        # 更新统计信息
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        results['end_time'] = end_time
        results['duration'] = duration
        
        self.stats['total_runs'] += 1
        self.stats['last_run_time'] = start_time
        self.stats['total_scraped'] += results['total_scraped']
        
        if results['errors']:
            self.stats['failed_runs'] += 1
            self.stats['last_run_status'] = 'failed'
        else:
            self.stats['successful_runs'] += 1
            self.stats['last_run_status'] = 'success'
        
        # 打印总结
        logger.info("=" * 80)
        logger.info(f"✅ 爬虫任务完成 - 用时: {duration:.2f} 秒")
        logger.info(f"📊 总计爬取: {results['total_scraped']}, "
                   f"新增: {results['total_new']}, "
                   f"重复: {results['total_duplicate']}")
        if results['errors']:
            logger.warning(f"⚠️  错误数量: {len(results['errors'])}")
        logger.info("=" * 80)
        
        return results
    
    def _execute_platform_tasks(self, platform: str, executor) -> Dict:
        """
        执行单个平台的所有关键词任务
        
        Args:
            platform: 平台名称
            executor: 执行函数
        
        Returns:
            平台任务结果
        """
        result = {
            'keywords': {},
            'total_scraped': 0,
            'total_new': 0,
            'total_duplicate': 0,
            'errors': []
        }
        
        keywords = self.config.get_keywords(platform)
        logger.info(f"🔍 {platform.upper()} - 关键词列表: {keywords}")
        
        if not keywords:
            logger.warning(f"⚠️  {platform.upper()} - 没有配置关键词！")
            return result
        
        # 获取重试配置
        retry_config = self.config.get('scheduler.retry', {})
        max_attempts = retry_config.get('max_attempts', 3)
        retry_delay = retry_config.get('delay', 60)
        
        # 获取速率限制配置
        rate_limit = self.config.get('rate_limit', {})
        delay_between = rate_limit.get('delay_between_requests', 2)
        
        for keyword in keywords:
            attempts = 0
            success = False
            
            while attempts < max_attempts and not success:
                attempts += 1
                try:
                    if attempts > 1:
                        logger.info(f"🔄 重试第 {attempts}/{max_attempts} 次 - {platform}: {keyword}")
                        time.sleep(retry_delay)
                    
                    scraped, new, duplicate = executor(keyword)
                    
                    result['keywords'][keyword] = {
                        'scraped': scraped,
                        'new': new,
                        'duplicate': duplicate,
                        'status': 'success'
                    }
                    result['total_scraped'] += scraped
                    result['total_new'] += new
                    result['total_duplicate'] += duplicate
                    
                    success = True
                    
                    # 速率限制：关键词之间的延迟
                    if keyword != keywords[-1]:  # 不是最后一个关键词
                        logger.debug(f"⏱️  延迟 {delay_between} 秒...")
                        time.sleep(delay_between)
                    
                except Exception as e:
                    error_msg = f"{platform} - {keyword}: {str(e)}"
                    logger.error(f"❌ 尝试 {attempts}/{max_attempts} 失败: {error_msg}")
                    
                    if attempts >= max_attempts:
                        result['keywords'][keyword] = {
                            'scraped': 0,
                            'new': 0,
                            'duplicate': 0,
                            'status': 'failed',
                            'error': str(e)
                        }
                        result['errors'].append(error_msg)
        
        return result
    
    def get_stats(self) -> Dict:
        """获取任务统计信息"""
        return self.stats.copy()



def _execute_scrapers_sync(enabled_strategies):
    """在线程中执行同步爬虫"""
    import logging
    logger = logging.getLogger(__name__)
    
    total_scraped = 0
    total_new = 0
    total_duplicate = 0
    platform_results = {}
    
    for strategy in enabled_strategies:
        logger.info(f"{'='*60}")
        logger.info(f"📌 执行策略: {strategy.display_name}")
        logger.info(f"   平台: {strategy.platform}")
        logger.info(f"   优先级: {strategy.priority}")
        logger.info(f"   关键词: {strategy.keywords}")
        logger.info(f"{'='*60}")
        
        try:
            if strategy.platform == 'x':
                from scrapers.x_scraper import XScraper
                
                for keyword in strategy.keywords:
                    # 更新当前关键词
                    if _task_progress is not None:
                        _task_progress['current_keyword'] = keyword
                    
                    logger.info(f"🔍 爬取关键词: {keyword}")
                    scraper = XScraper(search_keyword=keyword, headless=True)
                    scraped, new, dup = scraper.scrape(limit=strategy.limit_per_run)
                    
                    total_scraped += scraped
                    total_new += new
                    total_duplicate += dup
                    
                    logger.info(f"   ✅ 完成: 爬取{scraped}, 新增{new}, 重复{dup}")
            
            elif strategy.platform == 'reddit':
                from scrapers.reddit_scraper_v3 import RedditScraperV3 as RedditScraper
                
                for keyword in strategy.keywords:
                    # 更新当前关键词
                    if _task_progress is not None:
                        _task_progress['current_keyword'] = keyword
                    
                    logger.info(f"🔍 爬取关键词: {keyword}")
                    scraper = RedditScraper(search_keyword=keyword, headless=True, fetch_content=True)
                    scraped, new, dup = scraper.scrape(limit=strategy.limit_per_run)
                    
                    total_scraped += scraped
                    total_new += new
                    total_duplicate += dup
                    
                    logger.info(f"   ✅ 完成: 爬取{scraped}, 新增{new}, 重复{dup}")
                    
        except Exception as e:
            logger.error(f"❌ 策略执行失败: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    return total_scraped, total_new, total_duplicate, platform_results

def run_scraper_task():
    """执行爬虫任务"""
    logger.info("\n" + "="*60)
    logger.info("🚀 开始执行爬虫任务")
    logger.info("="*60)
    
    try:
        from strategy.strategy_manager import get_strategy_manager
        import subprocess
        import json
        
        manager = get_strategy_manager()
        
        # 获取所有启用的策略
        strategies = manager.get_all_strategies()
        enabled = [s for s in strategies if s.enabled]
        
        logger.info(f"📋 找到 {len(enabled)} 个启用的策略")
        
        if not enabled:
            logger.warning("⚠️  没有启用的策略，跳过执行")
            return {
                'total_scraped': 0,
                'total_new': 0,
                'total_duplicate': 0,
                'platforms': {}
            }
        
        # 按优先级排序
        enabled.sort(key=lambda s: s.priority)
        
        total_scraped = 0
        total_new = 0
        total_duplicate = 0
        
        # 使用子进程执行爬虫（避免异步冲突）
        # 导入进度更新模块
        try:
            from api.routes.scheduler import _task_progress
        except:
            _task_progress = None
        
        # 计算总目标数量
        if _task_progress is not None:
            total_target = sum(strategy.limit_per_run * len(_get_strategy_keywords(strategy)) for strategy in enabled)
            _task_progress['total_strategies'] = len(enabled)
            _task_progress['total_target'] = total_target
            _task_progress['total_scraped'] = 0
            _task_progress['total_new'] = 0
        
        for idx, strategy in enumerate(enabled, 1):
            # 获取策略关键词（支持简单模式和高级模式）
            keywords = _get_strategy_keywords(strategy)  # ← 新增这行
            
            # 更新进度
            if _task_progress is not None:
                _task_progress['completed_strategies'] = idx - 1
                _task_progress['current_strategy'] = strategy.display_name or strategy.name
            logger.info(f"{'='*60}")
            logger.info(f"📌 执行策略: {strategy.display_name}")
            logger.info(f"   平台: {strategy.platform}")
            logger.info(f"   关键词: {keywords}")  # ← 改为 keywords
            logger.info(f"{'='*60}")
            
            try:
                for keyword in keywords:
                    # 更新当前关键词
                    if _task_progress is not None:
                        _task_progress['current_keyword'] = keyword
                    
                    logger.info(f"🔍 爬取关键词: {keyword}")
                    
                    # 构建子进程命令
                    if strategy.platform == 'x':
                        script = f"""
import sys
sys.path.insert(0, '.')
from scrapers.x_scraper import XScraper
scraper = XScraper(search_keyword='{keyword}', headless=True)
scraped, new, dup = scraper.scrape(limit={strategy.limit_per_run})
print(f'{scraped},{new},{dup}')
"""
                    elif strategy.platform == 'reddit':
                        script = f"""
import sys
sys.path.insert(0, '.')
from scrapers.reddit_scraper_v3 import RedditScraperV3
scraper = RedditScraperV3(search_keyword='{keyword}', headless=True, fetch_content=True)
scraped, new, dup = scraper.scrape(limit={strategy.limit_per_run})
print(f'{{scraped}},{{new}},{{dup}}')
"""
                    else:
                        continue
                    
                    # 执行子进程
                    result = subprocess.run(
                        ['python3', '-c', script],
                        capture_output=True,
                        text=True,
                        timeout=300,
                        cwd='/home/antsbtw/social-media-scraper'
                    )
                    
                    if result.returncode == 0:
                        # 解析结果
                        output = result.stdout.strip().split('\n')[-1]
                        try:
                            scraped, new, dup = map(int, output.split(','))
                            total_scraped += scraped
                            total_new += new
                            total_duplicate += dup
                            
                            # 更新累计进度
                            if _task_progress is not None:
                                _task_progress['total_scraped'] = total_scraped
                                _task_progress['total_new'] = total_new
                            
                            logger.info(f"   ✅ 完成: 爬取{scraped}, 新增{new}, 重复{dup}")
                        except:
                            logger.error(f"   ⚠️  无法解析输出: {output}")
                    else:
                        logger.error(f"   ❌ 执行失败: {result.stderr}")
                        
            except Exception as e:
                logger.error(f"❌ 策略执行失败: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        # 返回结果
        logger.info(f"\n{'='*60}")
        logger.info(f"📊 任务执行完成")
        logger.info(f"   总爬取: {total_scraped}")
        logger.info(f"   新增: {total_new}")
        logger.info(f"   重复: {total_duplicate}")
        logger.info(f"{'='*60}")
        
        return {
            'total_scraped': total_scraped,
            'total_new': total_new,
            'total_duplicate': total_duplicate,
            'platforms': {}
        }
        
    except Exception as e:
        logger.error(f"❌ 任务执行异常: {e}")
        import traceback
        traceback.print_exc()
        
        return {
            'total_scraped': 0,
            'total_new': 0,
            'total_duplicate': 0,
            'platforms': {},
            'error': str(e)
        }

