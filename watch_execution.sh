#!/bin/bash

echo "🔍 等待调度器执行任务..."
echo "当前时间: $(date '+%H:%M:%S')"

# 获取下次执行时间
next_run=$(curl -s http://localhost:8000/api/scheduler/debug | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['jobs'][0]['next_run'])" 2>/dev/null)
echo "下次执行: $next_run"
echo ""
echo "监控中（每2秒刷新）..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

last_count=0

while true; do
    current_time=$(date '+%H:%M:%S')
    
    # 获取执行次数
    exec_count=$(curl -s http://localhost:8000/api/scheduler/status | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['stats']['total_executions'])" 2>/dev/null || echo "0")
    
    # 获取数据库数量
    db_count=$(python3 << 'PYEOF'
import sys
sys.path.insert(0, '/home/antsbtw/social-media-scraper')
from database.models import SessionLocal
from sqlalchemy import text
s = SessionLocal()
count = s.execute(text("SELECT COUNT(*) FROM x_posts")).fetchone()[0]
s.close()
print(count)
PYEOF
)
    
    # 检查是否有变化
    if [ "$exec_count" != "$last_count" ]; then
        echo ""
        echo "🎉 检测到执行！时间: $current_time"
        echo "   执行次数: $exec_count"
        echo "   数据库: $db_count 条"
        last_count=$exec_count
    fi
    
    # 显示当前状态
    echo -ne "\r⏰ $current_time | 执行: $exec_count 次 | 数据: $db_count 条"
    
    sleep 2
done
