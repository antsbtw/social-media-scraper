#!/bin/bash

# 实时监控脚本
while true; do
    clear
    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║        🕷️  社交媒体爬虫 - 实时监控                         ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo ""
    
    # 调度器状态
    echo "📊 调度器状态:"
    curl -s http://localhost:8000/api/scheduler/status 2>/dev/null | python3 -c "
import sys, json
try:
    d = json.load(sys.stdin)
    status = '🟢 运行中' if d['is_running'] else '🔴 已停止'
    print(f'  状态: {status}')
    print(f'  总执行: {d[\"stats\"][\"total_executions\"]}次')
    print(f'  最后执行: {d[\"stats\"][\"last_execution_time\"] or \"未执行\"}')
except: print('  ❌ 无法获取状态')
" 2>/dev/null || echo "  ❌ 服务未运行"
    
    echo ""
    
    # 数据库统计
    echo "📈 数据库统计:"
    python3 << 'PYEOF'
import sys, os
sys.path.insert(0, '/home/antsbtw/social-media-scraper')
from database.models import SessionLocal
from sqlalchemy import text
try:
    s = SessionLocal()
    x = s.execute(text("SELECT COUNT(*) FROM x_posts")).fetchone()[0]
    r = s.execute(text("SELECT COUNT(*) FROM reddit_posts")).fetchone()[0]
    
    # 最新的一条
    latest = s.execute(text("SELECT username, scraped_at FROM x_posts ORDER BY scraped_at DESC LIMIT 1")).fetchone()
    
    print(f"  X推文: {x} 条")
    print(f"  Reddit: {r} 条")
    if latest:
        print(f"  最新: @{latest[0]} ({latest[1].strftime('%H:%M:%S')})")
    s.close()
except Exception as e:
    print(f"  ❌ 错误: {e}")
PYEOF
    
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  ⏱️  每5秒刷新 | 按 Ctrl+C 退出"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    
    sleep 5
done
