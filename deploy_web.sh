#!/bin/bash

echo "================================================"
echo "🌐 Web 管理界面部署 - 模块化重构版"
echo "================================================"

PROJECT_DIR=~/social-media-scraper

echo ""
echo "📂 项目目录: $PROJECT_DIR"

# 检查项目目录
if [ ! -d "$PROJECT_DIR" ]; then
    echo "❌ 错误: 项目目录不存在: $PROJECT_DIR"
    exit 1
fi

echo ""
echo "📁 步骤 1: 创建目录结构..."
mkdir -p $PROJECT_DIR/api/routes
echo "✅ 目录创建完成"

echo ""
echo "📄 步骤 2: 备份旧文件..."
if [ -f "$PROJECT_DIR/api/app.py" ]; then
    cp $PROJECT_DIR/api/app.py $PROJECT_DIR/api/app.py.backup
    echo "✅ 已备份: api/app.py -> api/app.py.backup"
fi

echo ""
echo "📄 步骤 3: 部署路由模块..."

# 复制路由文件
cp /home/claude/routes_init.py $PROJECT_DIR/api/routes/__init__.py
echo "  ✅ api/routes/__init__.py"

cp /home/claude/pages.py $PROJECT_DIR/api/routes/pages.py
echo "  ✅ api/routes/pages.py"

cp /home/claude/reddit.py $PROJECT_DIR/api/routes/reddit.py
echo "  ✅ api/routes/reddit.py"

cp /home/claude/x.py $PROJECT_DIR/api/routes/x.py
echo "  ✅ api/routes/x.py"

cp /home/claude/scheduler_routes.py $PROJECT_DIR/api/routes/scheduler.py
echo "  ✅ api/routes/scheduler.py"

cp /home/claude/stats.py $PROJECT_DIR/api/routes/stats.py
echo "  ✅ api/routes/stats.py"

echo ""
echo "📄 步骤 4: 部署主应用..."
cp /home/claude/app_new.py $PROJECT_DIR/api/app.py
echo "  ✅ api/app.py"

echo ""
echo "📄 步骤 5: 部署调度器页面..."
cp /home/claude/scheduler.html $PROJECT_DIR/api/templates/scheduler.html
echo "  ✅ api/templates/scheduler.html"

echo ""
echo "📦 步骤 6: 检查依赖..."
pip list | grep -i fastapi > /dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  FastAPI 未安装，正在安装..."
    pip install fastapi uvicorn --break-system-packages
fi
echo "✅ 依赖检查完成"

echo ""
echo "================================================"
echo "✅ 部署完成！"
echo "================================================"

echo ""
echo "📋 已部署的文件:"
echo "  • api/app.py                    (主应用)"
echo "  • api/routes/__init__.py        (路由模块)"
echo "  • api/routes/pages.py           (页面路由)"
echo "  • api/routes/reddit.py          (Reddit API)"
echo "  • api/routes/x.py               (X API)"
echo "  • api/routes/scheduler.py       (调度器 API)"
echo "  • api/routes/stats.py           (统计 API)"
echo "  • api/templates/scheduler.html  (调度器页面)"

echo ""
echo "================================================"
echo "🎯 下一步操作:"
echo "================================================"
echo "1. 进入项目目录:"
echo "   cd $PROJECT_DIR"
echo ""
echo "2. 启动 Web 服务:"
echo "   python3 api/app.py"
echo ""
echo "3. 在浏览器中访问:"
echo "   http://192.168.1.240:8000"
echo ""
echo "4. 查看调度器管理页面:"
echo "   http://192.168.1.240:8000/scheduler"
echo ""
echo "5. 查看 API 文档:"
echo "   http://192.168.1.240:8000/docs"
echo ""
echo "================================================"
echo "💡 提示:"
echo "  • 旧的 app.py 已备份为 app.py.backup"
echo "  • 可以使用 Ctrl+C 停止 Web 服务"
echo "  • 日志文件位于 logs/ 目录"
echo "================================================"