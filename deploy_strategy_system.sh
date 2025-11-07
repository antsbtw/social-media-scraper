#!/bin/bash

echo "========================================================"
echo "🚀 多策略爬虫系统 - 完整部署"
echo "========================================================"

PROJECT_DIR=~/social-media-scraper

echo ""
echo "📂 项目目录: $PROJECT_DIR"

# 检查项目目录
if [ ! -d "$PROJECT_DIR" ]; then
    echo "❌ 错误: 项目目录不存在: $PROJECT_DIR"
    exit 1
fi

echo ""
echo "========================================================"
echo "第一部分: 创建目录结构"
echo "========================================================"

mkdir -p $PROJECT_DIR/strategy
mkdir -p $PROJECT_DIR/api/templates
echo "✅ 目录创建完成"

echo ""
echo "========================================================"
echo "第二部分: 部署策略核心模块"
echo "========================================================"

echo "📄 1. 策略数据模型..."
cp /home/claude/strategy_model.py $PROJECT_DIR/strategy/strategy_model.py

echo "📄 2. 时间窗口检查器..."
cp /home/claude/time_window_checker.py $PROJECT_DIR/strategy/time_window_checker.py

echo "📄 3. 策略管理器..."
cp /home/claude/strategy_manager.py $PROJECT_DIR/strategy/strategy_manager.py

echo "📄 4. 创建 __init__.py..."
touch $PROJECT_DIR/strategy/__init__.py

echo "✅ 策略核心模块部署完成"

echo ""
echo "========================================================"
echo "第三部分: 部署 API 路由"
echo "========================================================"

echo "📄 更新 API 路由..."
cp /home/claude/api_strategies.py $PROJECT_DIR/api/routes/strategies.py

echo "📄 更新 routes __init__.py..."
cat > $PROJECT_DIR/api/routes/__init__.py << 'EOF'
"""
路由模块初始化
"""
from fastapi import APIRouter

# 导出所有路由
from .pages import router as pages_router
from .reddit import router as reddit_router
from .x import router as x_router
from .scheduler import router as scheduler_router
from .stats import router as stats_router
from .strategies import router as strategies_router

__all__ = [
    'pages_router',
    'reddit_router',
    'x_router',
    'scheduler_router',
    'stats_router',
    'strategies_router'
]
EOF

echo "✅ API 路由部署完成"

echo ""
echo "========================================================"
echo "第四部分: 部署 Web 界面"
echo "========================================================"

echo "📄 1. 策略列表页面..."
cp /home/claude/strategies.html $PROJECT_DIR/api/templates/strategies.html

echo "📄 2. 更新 pages.py 添加策略路由..."
cat >> $PROJECT_DIR/api/routes/pages.py << 'EOF'


@router.get("/strategies", response_class=HTMLResponse)
async def strategies_page(request: Request):
    """策略管理页面"""
    return templates.TemplateResponse(
        "strategies.html",
        {"request": request}
    )
EOF

echo "✅ Web 界面部署完成"

echo ""
echo "========================================================"
echo "第五部分: 部署数据库迁移脚本"
echo "========================================================"

echo "📄 数据库迁移脚本..."
cp /home/claude/migrate_strategies.py $PROJECT_DIR/migrate_strategies.py

echo "✅ 迁移脚本部署完成"

echo ""
echo "========================================================"
echo "第六部分: 更新 app.py 注册策略路由"
echo "========================================================"

# 检查 app.py 是否已包含 strategies_router
if ! grep -q "strategies_router" $PROJECT_DIR/api/app.py; then
    echo "📄 更新 app.py..."
    
    # 在导入部分添加 strategies_router
    sed -i '/from api.routes import (/,/)/{
        s/stats_router/stats_router,\n    strategies_router/
    }' $PROJECT_DIR/api/app.py
    
    # 在注册路由部分添加
    sed -i '/app.include_router(stats_router)/a\app.include_router(strategies_router)  # 策略管理 API: /api/strategies/*' $PROJECT_DIR/api/app.py
    
    # 在启动信息中添加
    sed -i '/调度器:/a\    print("  • 策略管理: http://192.168.1.240:8000/strategies")' $PROJECT_DIR/api/app.py
    
    echo "✅ app.py 更新完成"
else
    echo "✅ app.py 已包含策略路由"
fi

echo ""
echo "========================================================"
echo "第七部分: 安装依赖"
echo "========================================================"

echo "📦 检查并安装依赖..."
pip list | grep -i pytz > /dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  安装 pytz..."
    pip install pytz --break-system-packages
fi

echo "✅ 依赖检查完成"

echo ""
echo "========================================================"
echo "✅ 部署完成！"
echo "========================================================"

echo ""
echo "📋 已部署的组件:"
echo ""
echo "🔧 策略核心模块:"
echo "  • strategy/strategy_model.py        (数据模型)"
echo "  • strategy/time_window_checker.py   (时间窗口检查)"
echo "  • strategy/strategy_manager.py      (策略管理器)"
echo ""
echo "🌐 API 和界面:"
echo "  • api/routes/strategies.py          (策略 API)"
echo "  • api/templates/strategies.html     (策略列表页面)"
echo "  • api/app.py                        (已更新)"
echo ""
echo "💾 数据库:"
echo "  • migrate_strategies.py             (数据库迁移脚本)"

echo ""
echo "========================================================"
echo "🎯 下一步操作"
echo "========================================================"

echo ""
echo "1️⃣  执行数据库迁移（创建策略表）:"
echo "   cd $PROJECT_DIR"
echo "   python3 migrate_strategies.py"

echo ""
echo "2️⃣  重启 Web 服务:"
echo "   pkill -f 'api/app.py'"
echo "   nohup python3 api/app.py > logs/web_service.log 2>&1 &"

echo ""
echo "3️⃣  在浏览器中访问:"
echo "   • 策略管理: http://192.168.1.240:8000/strategies"
echo "   • API 文档: http://192.168.1.240:8000/docs"

echo ""
echo "4️⃣  测试新功能:"
echo "   • 查看示例策略"
echo "   • 创建新策略"
echo "   • 配置时间窗口"
echo "   • 测试策略执行"

echo ""
echo "========================================================"
echo "📖 功能说明"
echo "========================================================"

echo ""
echo "✨ 新增功能:"
echo "  • 多策略管理 - 支持1000+策略"
echo "  • 优先级队列 - 1-10级优先级"
echo "  • 时间窗口 - 控制执行时间段"
echo "  • 高级关键词 - AND/OR/NOT 逻辑"
echo "  • 时间过滤 - 过滤内容发布时间"
echo "  • 智能合并 - 自动合并同平台策略"
echo "  • 导入导出 - YAML 备份和迁移"

echo ""
echo "========================================================"
echo "🎉 部署完成！祝使用愉快！"
echo "========================================================"