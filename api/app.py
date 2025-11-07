"""
社交媒体爬虫 Web API
"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 导入路由
from api.routes import (
    pages_router,
    reddit_router,
    x_router,
    scheduler_router,
    stats_router,
    strategies_router
)

# 导入调度器
from scheduler.scheduler_manager import get_scheduler

# 创建应用
app = FastAPI(
    title="社交媒体爬虫 API",
    description="Reddit 和 X (Twitter) 数据采集系统",
    version="2.0.0"
)

# CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 启动事件：初始化调度器
@app.on_event("startup")
async def startup_event():
    """应用启动时初始化调度器"""
    print("🚀 初始化调度器...")
    try:
        scheduler = get_scheduler()
        if not scheduler.is_running:
            scheduler.start()
            print("✅ 调度器已启动")
        else:
            print("ℹ️  调度器已在运行")
    except Exception as e:
        print(f"❌ 调度器启动失败: {e}")
        import traceback
        traceback.print_exc()

# 关闭事件：停止调度器
@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时停止调度器"""
    print("🛑 停止调度器...")
    try:
        scheduler = get_scheduler()
        if scheduler.is_running:
            scheduler.stop()
            print("✅ 调度器已停止")
    except Exception as e:
        print(f"❌ 调度器停止失败: {e}")

# 注册路由
app.include_router(pages_router)      # 页面路由（无前缀）
app.include_router(reddit_router)     # Reddit API: /api/reddit/*
app.include_router(x_router)          # X API: /api/x/*
app.include_router(scheduler_router)  # 调度器 API: /api/scheduler/*
app.include_router(stats_router)      # 统计 API: /api/stats/*
app.include_router(strategies_router)  # 策略管理 API: /api/strategies/*


@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {
        "status": "ok",
        "service": "Social Media Scraper",
        "version": "2.0.0"
    }


if __name__ == "__main__":
    print("=" * 60)
    print("🚀 社交媒体爬虫系统启动")
    print("=" * 60)
    print("\n📡 访问地址:")
    print("  • 主页: http://192.168.1.240:8000/")
    print("  • Reddit: http://192.168.1.240:8000/reddit")
    print("  • X (Twitter): http://192.168.1.240:8000/x")
    print("  • 调度器: http://192.168.1.240:8000/scheduler")
    print("  • 策略管理: http://192.168.1.240:8000/strategies")
    print("  • API 文档: http://192.168.1.240:8000/docs")
    print("\n" + "=" * 60)
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
