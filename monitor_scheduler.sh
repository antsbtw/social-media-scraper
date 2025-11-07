#!/bin/bash

echo "╔════════════════════════════════════════════════════════════╗"
echo "║          📊 调度器实时监控 - 按 Ctrl+C 退出                ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

while true; do
    clear
    echo "⏰ $(date '+%Y-%m-%d %H:%M:%S')"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    
    # 1. API状态
    echo ""
    echo "🌐 API调度器状态:"
    curl -s http://localhost:8000/api/scheduler/status 2>/dev/null | python3 -c "
import sys, json
try:
    d = json.load(sys.stdin)
    print(f'  运行状态: {\"🟢 运行中\" if d.get(\"is_running\") else \"🔴 已停止\"}')
    print(f'  总执行: {d[\"stats\"][\"total_executions\"]} 次')
    print(f'  成功: {d[\"stats\"][\"successful_executions\"]} 次')
    print(f'  失败: {d[\"stats\"][\"failed_executions\"]} 次')
    if d.get('job_info'):
        from datetime import datetime
        next_run = d['job_info'].get('next_run_time', '')
        if next_run:
            print(f'  下次执行: {next_run}')
except Exception as e:
    print(f'  ❌ API错误: {e}')
" || echo "  ❌ API无响应"
    
    # 2. 进程内调度器状态
    echo ""
    echo "🔧 Python进程状态:"
    python3 << 'PYEOF'
import sys
sys.path.insert(0, '/home/antsbtw/social-media-scraper')
try:
    from scheduler.scheduler_manager import get_scheduler
    s = get_scheduler()
    print(f'  is_running: {s.is_running}')
    print(f'  scheduler对象: {"存在" if s.scheduler else "None"}')
    if s.scheduler:
        print(f'  APScheduler状态: {s.scheduler.state}')
        jobs = s.scheduler.get_jobs()
        print(f'  任务数: {len(jobs)}')
        for job in jobs:
            print(f'    - {job.id}: {job.next_run_time}')
except Exception as e:
    print(f'  ❌ 错误: {e}')
PYEOF
    
    # 3. 数据库统计
    echo ""
    echo "💾 数据库统计:"
    python3 << 'PYEOF'
import sys
sys.path.insert(0, '/home/antsbtw/social-media-scraper')
try:
    from database.models import SessionLocal
    from sqlalchemy import text
    s = SessionLocal()
    x = s.execute(text("SELECT COUNT(*) FROM x_posts")).fetchone()[0]
    latest = s.execute(text("SELECT scraped_at FROM x_posts ORDER BY scraped_at DESC LIMIT 1")).fetchone()
    print(f'  X推文: {x} 条')
    if latest:
        print(f'  最新爬取: {latest[0]}')
    s.close()
except Exception as e:
    print(f'  ❌ 错误: {e}')
PYEOF
    
    # 4. 最新日志
    echo ""
    echo "📋 最新日志 (scheduler.log 最后10行):"
    if [ -f "logs/scheduler.log" ]; then
        tail -n 10 logs/scheduler.log | sed 's/^/  /'
    else
        echo "  (无日志文件)"
    fi
    
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  刷新间隔: 5秒 | 按 Ctrl+C 退出"
    
    sleep 5
done
