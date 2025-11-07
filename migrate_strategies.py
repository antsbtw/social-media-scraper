"""
数据库迁移脚本 - 添加策略表
"""
import sys
import os

# 添加项目路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.models import engine, Base, SessionLocal
from sqlalchemy import text

def create_strategy_table():
    """创建策略表"""
    
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS scraping_strategies (
        id SERIAL PRIMARY KEY,
        name VARCHAR(100) UNIQUE NOT NULL,
        display_name VARCHAR(200) NOT NULL,
        description TEXT,
        enabled BOOLEAN DEFAULT true,
        priority INTEGER DEFAULT 5,
        
        -- 平台配置
        platform VARCHAR(20) NOT NULL,
        keywords TEXT[],
        keyword_logic_type VARCHAR(20) DEFAULT 'simple',
        keyword_must_have TEXT[],
        keyword_should_have TEXT[],
        keyword_must_not_have TEXT[],
        limit_per_run INTEGER DEFAULT 20,
        
        -- 时间过滤
        time_filter_enabled BOOLEAN DEFAULT false,
        time_filter_mode VARCHAR(20) DEFAULT 'recent',
        time_filter_max_age VARCHAR(20),
        time_filter_start_date TIMESTAMP,
        time_filter_end_date TIMESTAMP,
        
        -- 调度配置
        schedule_type VARCHAR(20) DEFAULT 'interval',
        schedule_interval VARCHAR(20) DEFAULT '2h',
        schedule_cron VARCHAR(50),
        
        -- 时间窗口
        time_window_enabled BOOLEAN DEFAULT false,
        time_window_timezone VARCHAR(50) DEFAULT 'Asia/Shanghai',
        time_window_start_time TIME,
        time_window_end_time TIME,
        time_window_weekdays INTEGER[],
        time_window_exclude_dates TEXT[],
        time_window_config JSONB,
        
        -- 去重配置
        deduplication_enabled BOOLEAN DEFAULT true,
        check_existing BOOLEAN DEFAULT true,
        
        -- 元数据
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_run_at TIMESTAMP,
        next_run_at TIMESTAMP,
        
        -- 统计
        total_runs INTEGER DEFAULT 0,
        total_items_scraped INTEGER DEFAULT 0,
        total_new_items INTEGER DEFAULT 0
    );
    
    -- 创建索引
    CREATE INDEX IF NOT EXISTS idx_strategies_enabled ON scraping_strategies(enabled);
    CREATE INDEX IF NOT EXISTS idx_strategies_platform ON scraping_strategies(platform);
    CREATE INDEX IF NOT EXISTS idx_strategies_priority ON scraping_strategies(priority);
    CREATE INDEX IF NOT EXISTS idx_strategies_next_run ON scraping_strategies(next_run_at);
    """
    
    session = SessionLocal()
    try:
        # 执行创建表SQL
        for statement in create_table_sql.split(';'):
            if statement.strip():
                session.execute(text(statement))
        session.commit()
        print("✅ 策略表创建成功")
        
    except Exception as e:
        session.rollback()
        print(f"❌ 创建表失败: {e}")
        raise
    finally:
        session.close()


def insert_sample_strategies():
    """插入示例策略"""
    
    insert_sql = """
    INSERT INTO scraping_strategies 
    (name, display_name, description, enabled, priority, platform, keywords, 
     limit_per_run, time_filter_enabled, time_filter_mode, time_filter_max_age,
     schedule_type, schedule_interval, time_window_enabled, time_window_weekdays)
    VALUES 
    -- 策略1：紧急监控
    ('emergency_monitor', '紧急事件监控', '监控最近30分钟的紧急事件', true, 1, 'reddit',
     ARRAY['突发', '紧急', '事故'], 30, true, 'recent', '30m',
     'interval', '10m', false, ARRAY[1,2,3,4,5,6,7]),
    
    -- 策略2：日常追踪
    ('daily_tracking', '日常话题追踪', '追踪过去24小时的相关话题', true, 5, 'reddit',
     ARRAY['翻墙', 'VPN', 'GFW'], 50, true, 'recent', '24h',
     'interval', '2h', false, ARRAY[1,2,3,4,5,6,7]),
    
    -- 策略3：X实时监控
    ('x_realtime', 'X实时监控', '监控X平台最近1小时的动态', true, 3, 'x',
     ARRAY['censorship', 'VPN China', 'Great Firewall'], 30, true, 'recent', '1h',
     'interval', '15m', false, ARRAY[1,2,3,4,5,6,7])
    
    ON CONFLICT (name) DO NOTHING;
    """
    
    session = SessionLocal()
    try:
        session.execute(text(insert_sql))
        session.commit()
        print("✅ 示例策略插入成功")
        
    except Exception as e:
        session.rollback()
        print(f"❌ 插入示例策略失败: {e}")
    finally:
        session.close()


def main():
    """主函数"""
    print("=" * 60)
    print("🔧 数据库迁移 - 策略管理系统")
    print("=" * 60)
    print()
    
    print("步骤 1: 创建策略表...")
    create_strategy_table()
    print()
    
    print("步骤 2: 插入示例策略...")
    insert_sample_strategies()
    print()
    
    print("=" * 60)
    print("✅ 迁移完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()