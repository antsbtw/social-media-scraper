#!/usr/bin/env python3
"""
系统测试脚本 - 验证配置和调度系统是否正常工作
"""
import sys
import os
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_imports():
    """测试模块导入"""
    print("\n" + "=" * 60)
    print("🧪 测试 1: 模块导入")
    print("=" * 60)
    
    try:
        from config.config_manager import get_config
        print("✅ config_manager 导入成功")
        
        from scheduler.scraper_tasks import ScraperTask
        print("✅ scraper_tasks 导入成功")
        
        from scheduler.scheduler_manager import get_scheduler
        print("✅ scheduler_manager 导入成功")
        
        print("\n✅ 所有模块导入成功！")
        return True
    except Exception as e:
        print(f"\n❌ 模块导入失败: {e}")
        return False


def test_config():
    """测试配置文件"""
    print("\n" + "=" * 60)
    print("🧪 测试 2: 配置文件")
    print("=" * 60)
    
    try:
        from config.config_manager import get_config
        
        config = get_config()
        print("✅ 配置文件加载成功")
        
        # 测试获取关键词
        reddit_keywords = config.get_keywords('reddit')
        x_keywords = config.get_keywords('x')
        
        print(f"\n📋 Reddit 关键词 ({len(reddit_keywords)} 个):")
        for kw in reddit_keywords:
            print(f"  • {kw}")
        
        print(f"\n📋 X 关键词 ({len(x_keywords)} 个):")
        for kw in x_keywords:
            print(f"  • {kw}")
        
        # 测试平台配置
        print(f"\n⚙️  平台状态:")
        for platform in ['reddit', 'x']:
            enabled = config.is_platform_enabled(platform)
            status = "✅ 启用" if enabled else "❌ 禁用"
            print(f"  • {platform.upper()}: {status}")
            
            if enabled:
                cfg = config.get_platform_config(platform)
                print(f"    - 爬取数量: {cfg.get('limit', '?')}")
        
        # 测试调度器配置
        print(f"\n⏰ 调度器配置:")
        scheduler_enabled = config.is_scheduler_enabled()
        print(f"  • 启用: {'✅ 是' if scheduler_enabled else '❌ 否'}")
        
        if scheduler_enabled:
            sched_cfg = config.get_scheduler_config()
            if sched_cfg.get('cron'):
                print(f"  • Cron: {sched_cfg.get('cron')}")
            else:
                interval = sched_cfg.get('interval', {})
                hours = interval.get('hours', 0)
                minutes = interval.get('minutes', 0)
                print(f"  • 间隔: {hours} 小时 {minutes} 分钟")
        
        print("\n✅ 配置文件测试通过！")
        return True
        
    except Exception as e:
        print(f"\n❌ 配置文件测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_dependencies():
    """测试依赖包"""
    print("\n" + "=" * 60)
    print("🧪 测试 3: 依赖包")
    print("=" * 60)
    
    dependencies = [
        ('yaml', 'PyYAML'),
        ('apscheduler', 'APScheduler'),
        ('playwright', 'Playwright'),
        ('sqlalchemy', 'SQLAlchemy'),
        ('psycopg2', 'psycopg2')
    ]
    
    all_ok = True
    for module_name, package_name in dependencies:
        try:
            __import__(module_name)
            print(f"✅ {package_name}")
        except ImportError:
            print(f"❌ {package_name} - 未安装")
            all_ok = False
    
    if all_ok:
        print("\n✅ 所有依赖包已安装！")
    else:
        print("\n⚠️  部分依赖包缺失，请运行: pip install [包名] --break-system-packages")
    
    return all_ok


def test_file_structure():
    """测试文件结构"""
    print("\n" + "=" * 60)
    print("🧪 测试 4: 文件结构")
    print("=" * 60)
    
    required_files = [
        'config/scraper_config.yaml',
        'config/config_manager.py',
        'config/settings.py',
        'scheduler/scraper_tasks.py',
        'scheduler/scheduler_manager.py',
        'manage.py',
        'scrapers/reddit_scraper_v3.py',
        'scrapers/x_scraper.py',
        'database/models.py'
    ]
    
    all_ok = True
    for file_path in required_files:
        full_path = project_root / file_path
        if full_path.exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - 缺失")
            all_ok = False
    
    if all_ok:
        print("\n✅ 文件结构完整！")
    else:
        print("\n⚠️  部分文件缺失")
    
    return all_ok


def test_database_connection():
    """测试数据库连接"""
    print("\n" + "=" * 60)
    print("🧪 测试 5: 数据库连接")
    print("=" * 60)
    
    try:
        from database.models import SessionLocal, RedditPost, XPost
        
        session = SessionLocal()
        
        # 测试查询
        reddit_count = session.query(RedditPost).count()
        x_count = session.query(XPost).count()
        
        print(f"✅ 数据库连接成功")
        print(f"\n📊 数据统计:")
        print(f"  • Reddit 帖子: {reddit_count} 条")
        print(f"  • X 推文: {x_count} 条")
        
        session.close()
        
        print("\n✅ 数据库连接测试通过！")
        return True
        
    except Exception as e:
        print(f"\n❌ 数据库连接失败: {e}")
        return False


def run_all_tests():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("🚀 社交媒体爬虫系统测试")
    print("=" * 60)
    
    tests = [
        ("模块导入", test_imports),
        ("依赖包", test_dependencies),
        ("文件结构", test_file_structure),
        ("配置文件", test_config),
        ("数据库连接", test_database_connection)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n❌ {test_name} 测试异常: {e}")
            results.append((test_name, False))
    
    # 汇总结果
    print("\n" + "=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)
    
    passed = 0
    failed = 0
    
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{status} - {test_name}")
        if result:
            passed += 1
        else:
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"总计: {passed} 通过, {failed} 失败")
    print("=" * 60)
    
    if failed == 0:
        print("\n🎉 所有测试通过！系统已准备就绪！")
        print("\n📋 下一步:")
        print("  1. 编辑配置: nano config/scraper_config.yaml")
        print("  2. 测试运行: python manage.py run")
        print("  3. 启动调度器: python manage.py start --daemon")
        return True
    else:
        print("\n⚠️  部分测试失败，请检查上述错误信息")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)