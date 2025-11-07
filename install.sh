#!/bin/bash

echo "================================================"
echo "🚀 社交媒体爬虫 - 配置与调度系统部署"
echo "================================================"

# 项目目录
PROJECT_DIR=~/social-media-scraper

echo ""
echo "📂 项目目录: $PROJECT_DIR"

# 检查项目目录是否存在
if [ ! -d "$PROJECT_DIR" ]; then
    echo "❌ 错误: 项目目录不存在: $PROJECT_DIR"
    exit 1
fi

echo ""
echo "📦 步骤 1: 安装 Python 依赖..."
pip install apscheduler pyyaml --break-system-packages

if [ $? -ne 0 ]; then
    echo "❌ 依赖安装失败"
    exit 1
fi

echo "✅ 依赖安装成功"

echo ""
echo "📁 步骤 2: 创建必要的目录..."
mkdir -p $PROJECT_DIR/config
mkdir -p $PROJECT_DIR/scheduler
mkdir -p $PROJECT_DIR/logs

echo "✅ 目录创建完成"

echo ""
echo "📄 步骤 3: 复制配置文件..."

# 复制配置文件
cp /home/claude/scraper_config.yaml $PROJECT_DIR/config/scraper_config.yaml
echo "  ✅ config/scraper_config.yaml"

cp /home/claude/config_manager.py $PROJECT_DIR/config/config_manager.py
echo "  ✅ config/config_manager.py"

# 复制调度器文件
cp /home/claude/scraper_tasks.py $PROJECT_DIR/scheduler/scraper_tasks.py
echo "  ✅ scheduler/scraper_tasks.py"

cp /home/claude/scheduler_manager.py $PROJECT_DIR/scheduler/scheduler_manager.py
echo "  ✅ scheduler/scheduler_manager.py"

# 创建 __init__.py
touch $PROJECT_DIR/scheduler/__init__.py
echo "  ✅ scheduler/__init__.py"

# 复制管理脚本
cp /home/claude/manage.py $PROJECT_DIR/manage.py
chmod +x $PROJECT_DIR/manage.py
echo "  ✅ manage.py"

echo ""
echo "✅ 所有文件部署完成！"

echo ""
echo "================================================"
echo "📋 已部署的文件:"
echo "================================================"
echo "  • config/scraper_config.yaml       (配置文件)"
echo "  • config/config_manager.py         (配置管理器)"
echo "  • scheduler/scraper_tasks.py       (任务执行器)"
echo "  • scheduler/scheduler_manager.py   (调度管理器)"
echo "  • manage.py                        (命令行工具)"

echo ""
echo "================================================"
echo "🎯 下一步操作:"
echo "================================================"
echo "1. 进入项目目录:"
echo "   cd $PROJECT_DIR"
echo ""
echo "2. 编辑配置文件（按需修改关键词、执行频率等）:"
echo "   nano config/scraper_config.yaml"
echo ""
echo "3. 查看帮助信息:"
echo "   python manage.py --help"
echo ""
echo "4. 测试执行一次爬虫:"
echo "   python manage.py run"
echo ""
echo "5. 查看当前配置:"
echo "   python manage.py config --show"
echo ""
echo "6. 启动调度器（后台运行）:"
echo "   python manage.py start --daemon"
echo ""
echo "7. 查看调度器状态:"
echo "   python manage.py status"
echo ""
echo "================================================"
echo "✅ 部署完成！"
echo "================================================"