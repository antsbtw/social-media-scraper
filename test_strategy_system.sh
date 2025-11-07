#!/usr/bin/env python3
"""
策略系统测试脚本
"""
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.models import SessionLocal
from sqlalchemy import text

def test_database_connection():
    """测试数据库连接"""
    print("\n" + "="*60)
    print("🧪 测试 1: 数据库连接")
    print("="*60)
    
    try:
        session = SessionLocal()
        # 测试查询
        result = session.execute(text("SELECT 1")).fetchone()
        session.close()
        print("✅ 数据库连接成功")
        return True
    except Exception as e:
        print(f"❌ 数据库连接失败: {e}")
        return False


def test_strategy_table():
    """测试策略表是否存在"""
    print("\n" + "="*60)
    print("🧪 测试 2: 策略表检查")
    print("="*60)
    
    try:
        session = SessionLocal()
        result = session.execute(text("""
            SELECT COUNT(*) FROM information_schema.tables 
            WHERE table_name = 'scraping_strategies'
        """)).fetchone()
        
        if result[0] > 0:
            # 查询策略数量
            count = session.execute(text("SELECT COUNT(*) FROM scraping_strategies")).fetchone()[0]
            print(f"✅ 策略表存在")
            print(f"📊 当前策略数: {count}")
            
            # 显示策略列表
            if count > 0:
                strategies = session.execute(text("""
                    SELECT name, display_name, platform, enabled, priority
                    FROM scraping_strategies
                    ORDER BY priority
                    LIMIT 5
                """)).fetchall()
                
                print("\n策略列表:")
                for s in strategies:
                    status = "✓" if s[3] else "✗"
                    print(f"  {status} [P{s[4]}] {s[1]} ({s[2]})")
            
            session.close()
            return True
        else:
            print("❌ 策略表不存在")
            print("💡 提示: 请先运行 python3 migrate_strategies.py")
            session.close()
            return False
            
    except Exception as e:
        print(f"❌ 检查失败: {e}")
        return False


def test_strategy_manager():
    """测试策略管理器"""
    print("\n" + "="*60)
    print("🧪 测试 3: 策略管理器")
    print("="*60)
    
    try:
        from strategy.strategy_manager import get_strategy_manager
        
        manager = get_strategy_manager()
        print("✅ 策略管理器加载成功")
        
        # 获取所有策略
        strategies = manager.get_all_strategies()
        print(f"✅ 获取策略列表成功: {len(strategies)} 个策略")
        
        # 获取可执行策略
        executable = manager.get_executable_strategies()
        print(f"✅ 当前可执行策略: {len(executable)} 个")
        
        return True
        
    except Exception as e:
        print(f"❌ 策略管理器测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_time_window_checker():
    """测试时间窗口检查器"""
    print("\n" + "="*60)
    print("🧪 测试 4: 时间窗口检查器")
    print("="*60)
    
    try:
        from strategy.strategy_manager import get_strategy_manager
        from strategy.time_window_checker import TimeWindowChecker
        
        manager = get_strategy_manager()
        strategies = manager.get_all_strategies(enabled_only=True)
        
        if not strategies:
            print("⚠️  没有启用的策略，跳过测试")
            return True
        
        print(f"检查 {len(strategies)} 个启用的策略...")
        
        for strategy in strategies[:3]:  # 只测试前3个
            checker = TimeWindowChecker(strategy)
            in_window = checker.is_in_window()
            window_info = checker.format_window_info()
            
            status = "✓ 在窗口内" if in_window else "✗ 不在窗口内"
            print(f"  {status} - {strategy.display_name}")
            print(f"    时间窗口: {window_info}")
        
        print("✅ 时间窗口检查器测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 时间窗口检查器测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_api_routes():
    """测试API路由是否正确加载"""
    print("\n" + "="*60)
    print("🧪 测试 5: API 路由")
    print("="*60)
    
    try:
        # 尝试导入API路由
        from api.routes import strategies_router
        print("✅ 策略路由导入成功")
        
        # 检查路由数量
        route_count = len(strategies_router.routes)
        print(f"✅ 策略路由数量: {route_count}")
        
        # 显示路由列表
        print("\n路由列表:")
        for route in strategies_router.routes[:5]:
            print(f"  • {route.methods} {route.path}")
        
        return True
        
    except Exception as e:
        print(f"❌ API 路由测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_file_structure():
    """测试文件结构"""
    print("\n" + "="*60)
    print("🧪 测试 6: 文件结构")
    print("="*60)
    
    required_files = [
        'strategy/strategy_model.py',
        'strategy/time_window_checker.py',
        'strategy/strategy_manager.py',
        'api/routes/strategies.py',
        'api/templates/strategies.html',
        'migrate_strategies.py'
    ]
    
    all_exist = True
    for file_path in required_files:
        full_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), file_path)
        if os.path.exists(full_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} (不存在)")
            all_exist = False
    
    if all_exist:
        print("\n✅ 所有必需文件都存在")
        return True
    else:
        print("\n❌ 部分文件缺失")
        return False


def main():
    """主测试函数"""
    print("=" * 60)
    print("🚀 策略系统测试")
    print("=" * 60)
    
    tests = [
        ("数据库连接", test_database_connection),
        ("策略表", test_strategy_table),
        ("策略管理器", test_strategy_manager),
        ("时间窗口检查", test_time_window_checker),
        ("API路由", test_api_routes),
        ("文件结构", test_file_structure)
    ]
    
    results = []
    
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ 测试 '{name}' 出现异常: {e}")
            results.append((name, False))
    
    # 汇总结果
    print("\n" + "=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{status} - {name}")
    
    print("\n" + "=" * 60)
    print(f"总计: {passed}/{total} 通过")
    print("=" * 60)
    
    if passed == total:
        print("\n🎉 所有测试通过！系统已准备就绪！")
        return 0
    else:
        print(f"\n⚠️  {total - passed} 个测试失败，请检查错误信息")
        return 1


if __name__ == "__main__":
    sys.exit(main())