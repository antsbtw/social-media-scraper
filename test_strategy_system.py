#!/usr/bin/env python3
"""策略系统测试脚本"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.models import SessionLocal
from sqlalchemy import text

def test_strategy_table():
    """测试策略表"""
    print("\n" + "="*60)
    print("🧪 测试: 策略表")
    print("="*60)
    
    try:
        session = SessionLocal()
        count = session.execute(text("SELECT COUNT(*) FROM scraping_strategies")).fetchone()[0]
        print(f"✅ 策略表存在，当前策略数: {count}")
        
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
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

def test_imports():
    """测试导入"""
    print("\n" + "="*60)
    print("🧪 测试: 模块导入")
    print("="*60)
    
    try:
        from strategy.strategy_manager import get_strategy_manager
        print("✅ strategy_manager")
        
        from strategy.time_window_checker import TimeWindowChecker
        print("✅ time_window_checker")
        
        from api.routes import strategies_router
        print("✅ strategies_router")
        
        return True
    except Exception as e:
        print(f"❌ 导入失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("="*60)
    print("🚀 策略系统快速测试")
    print("="*60)
    
    results = []
    results.append(("模块导入", test_imports()))
    results.append(("策略表", test_strategy_table()))
    
    print("\n" + "="*60)
    print("📊 测试结果")
    print("="*60)
    
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{status} - {name}")
    
    passed = sum(1 for _, r in results if r)
    print(f"\n总计: {passed}/{len(results)} 通过")
    
    if passed == len(results):
        print("\n🎉 所有测试通过！")
        return 0
    else:
        return 1

if __name__ == "__main__":
    sys.exit(main())
