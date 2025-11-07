#!/bin/bash

echo "========================================================"
echo "🚀 社交媒体爬虫系统 - 完整部署"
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
echo "第一部分: 调度器系统部署"
echo "========================================================"

echo ""
echo "📦 安装 Python 依赖..."
pip install apscheduler pyyaml --break-system-packages

echo ""
echo "📁 创建目录结构..."
mkdir -p $PROJECT_DIR/config
mkdir -p $PROJECT_DIR/scheduler
mkdir -p $PROJECT_DIR/logs
mkdir -p $PROJECT_DIR/api/routes

echo ""
echo "📄 部署配置文件..."
cp /home/claude/scraper_config.yaml $PROJECT_DIR/config/scraper_config.yaml
cp /home/claude/config_manager.py $PROJECT_DIR/config/config_manager.py

echo ""
echo "📄 部署调度器模块..."
cp /home/claude/scraper_tasks.py $PROJECT_DIR/scheduler/scraper_tasks.py
cp /home/claude/scheduler_manager.py $PROJECT_DIR/scheduler/scheduler_manager.py
touch $PROJECT_DIR/scheduler/__init__.py

echo ""
echo "📄 部署管理工具..."
cp /home/claude/manage.py $PROJECT_DIR/manage.py
chmod +x $PROJECT_DIR/manage.py

echo ""
echo "📄 部署测试脚本..."
cp /home/claude/test_system.py $PROJECT_DIR/test_system.py

echo ""
echo "========================================================"
echo "第二部分: Web 管理界面部署"
echo "========================================================"

echo ""
echo "📄 备份旧文件..."
if [ -f "$PROJECT_DIR/api/app.py" ]; then
    cp $PROJECT_DIR/api/app.py $PROJECT_DIR/api/app.py.backup
    echo "✅ 已备份: api/app.py -> api/app.py.backup"
fi

echo ""
echo "📄 部署路由模块..."
cp /home/claude/routes_init.py $PROJECT_DIR/api/routes/__init__.py
cp /home/claude/pages.py $PROJECT_DIR/api/routes/pages.py
cp /home/claude/reddit.py $PROJECT_DIR/api/routes/reddit.py
cp /home/claude/x.py $PROJECT_DIR/api/routes/x.py
cp /home/claude/scheduler_routes.py $PROJECT_DIR/api/routes/scheduler.py
cp /home/claude/stats.py $PROJECT_DIR/api/routes/stats.py

echo ""
echo "📄 部署主应用..."
cp /home/claude/app_new.py $PROJECT_DIR/api/app.py

echo ""
echo "📄 部署 HTML 模板..."
cp /home/claude/scheduler.html $PROJECT_DIR/api/templates/scheduler.html
cp /home/claude/home_new.html $PROJECT_DIR/api/templates/home.html

echo ""
echo "📦 检查 Web 依赖..."
pip list | grep -i fastapi > /dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  FastAPI 未安装，正在安装..."
    pip install fastapi uvicorn --break-system-packages
fi

echo ""
echo "========================================================"
echo "✅ 部署完成！"
echo "========================================================"

echo ""
echo "📋 已部署的组件:"
echo ""
echo "🔧 调度器系统:"
echo "  • config/scraper_config.yaml"
echo "  • config/config_manager.py"
echo "  • scheduler/scraper_tasks.py"
echo "  • scheduler/scheduler_manager.py"
echo "  • manage.py"
echo "  • test_system.py"
echo ""
echo "🌐 Web 管理界面:"
echo "  • api/app.py"
echo "  • api/routes/*.py (6个路由模块)"
echo "  • api/templates/scheduler.html"
echo "  • api/templates/home.html"

echo ""
echo "========================================================"
echo "🎯 快速开始指南"
echo "========================================================"

echo ""
echo "1️⃣  测试系统:"
echo "   cd $PROJECT_DIR"
echo "   python3 test_system.py"

echo ""
echo "2️⃣  配置关键词 (可选):"
echo "   nano config/scraper_config.yaml"

echo ""
echo "3️⃣  测试手动执行:"
echo "   python3 manage.py run"

echo ""
echo "4️⃣  启动 Web 服务:"
echo "   python3 api/app.py"
echo "   # 在新终端或使用 & 后台运行"

echo ""
echo "5️⃣  启动调度器:"
echo "   python3 manage.py start --daemon"

echo ""
echo "6️⃣  浏览器访问:"
echo "   • 主页: http://192.168.1.240:8000"
echo "   • 调度器管理: http://192.168.1.240:8000/scheduler"
echo "   • API 文档: http://192.168.1.240:8000/docs"

echo ""
echo "========================================================"
echo "📚 常用命令"
echo "========================================================"

echo ""
echo "查看调度器状态:"
echo "  python3 manage.py status"

echo ""
echo "查看配置:"
echo "  python3 manage.py config --show"

echo ""
echo "查看日志:"
echo "  python3 manage.py logs -f"

echo ""
echo "停止调度器:"
echo "  python3 manage.py stop"

echo ""
echo "========================================================"
echo "📖 完整文档"
echo "========================================================"
echo "  查看: cat README_SCHEDULER.md"

echo ""
echo "========================================================"
echo "🎉 部署完成！祝使用愉快！"
echo "========================================================"