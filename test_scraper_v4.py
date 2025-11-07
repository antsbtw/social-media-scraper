"""测试 Reddit 爬虫 v4 的关键词匹配"""
from scrapers.reddit_scraper_v4 import RedditScraperV4
from strategy.strategy_manager import get_strategy_manager

print("="*60)
print("测试 Reddit 爬虫 v4 + 关键词匹配")
print("="*60)

# 获取策略管理器
manager = get_strategy_manager()

# 获取所有策略
strategies = manager.get_all_strategies()
print(f"\n📋 找到 {len(strategies)} 个策略:")
for s in strategies:
    print(f"  - [{s.id}] {s.display_name} ({s.keyword_logic_type} 模式)")

# 选择一个策略测试
if len(strategies) > 0:
    # 使用最后一个策略（刚创建的高级策略）
    strategy = strategies[-1]
    
    print(f"\n🎯 使用策略: {strategy.display_name}")
    print(f"   关键词逻辑类型: {strategy.keyword_logic_type}")
    
    if strategy.keyword_logic_type == 'advanced':
        print(f"   必须包含: {strategy.keyword_must_have}")
        print(f"   至少一个: {strategy.keyword_should_have}")
        print(f"   必须排除: {strategy.keyword_must_not_have}")
    else:
        print(f"   关键词: {strategy.keywords}")
    
    # 创建爬虫（使用策略模式）
    print(f"\n🕷️  创建爬虫...")
    scraper = RedditScraperV4(
        strategy=strategy,
        headless=True,
        fetch_content=True
    )
    
    print(f"\n⚠️  准备爬取（限制5条测试）...")
    input("按回车开始爬取，或 Ctrl+C 取消...")
    
    # 爬取
    scraped, new, dup = scraper.scrape(limit=5)
    
    print(f"\n✅ 测试完成！")
    print(f"   爬取: {scraped}")
    print(f"   新增: {new}")
    print(f"   重复: {dup}")
else:
    print("❌ 没有找到策略")

print("="*60)
