# 社交媒体爬虫系统 - 当前状态总结

## 📊 项目概况
- **项目路径**: `/home/antsbtw/social-media-scraper`
- **服务器IP**: `192.168.1.240:8000`
- **数据库**: PostgreSQL (已有260条X推文数据)
- **最后更新**: 2025-10-26

## ✅ 已完成功能

### 1. 核心爬虫系统
- ✅ X (Twitter) 爬虫 (`scrapers/x_scraper.py`)
  - Cookie认证成功 (有效期至2026-11-26)
  - 能够正常运行和保存数据
  - **问题**: 在headless模式下找不到推文元素 (选择器或页面加载问题)
  
- ✅ Reddit 爬虫 (`scrapers/reddit_scraper_v3.py`)
  - 待测试

### 2. 数据库系统
- ✅ PostgreSQL连接正常
- ✅ 数据表创建完成
  - `x_posts`: 260条数据
  - `reddit_posts`: 0条
  - `scraping_strategies`: 3个策略

### 3. 策略管理系统
- ✅ 策略CRUD功能完整
- ✅ 当前策略:
  1. X实时监控 (关键词: censorship, VPN China, Great Firewall)
  2. 测试习近平数据 (关键词: 习近平, 张又侠)
  3. Reddit测试 (关键词: China, technology, AI)

### 4. 调度器系统
- ✅ APScheduler集成完成
- ✅ 调度器在API进程中正常运行
- ✅ 下次执行时间: 每20分钟
- ⚠️  **统计更新有问题**: 手动执行成功但统计不更新

### 5. Web界面
- ✅ 主页: `http://192.168.1.240:8000/`
- ✅ X数据页: `http://192.168.1.240:8000/x`
- ✅ Reddit页: `http://192.168.1.240:8000/reddit`
- ✅ 调度器管理: `http://192.168.1.240:8000/scheduler`
- ✅ 策略管理: `http://192.168.1.240:8000/strategies`
- ⚠️  主页卡片缺少数据统计显示

## ⚠️ 当前问题

### 1. X爬虫问题 (优先级: 高)
**现象**: 所有搜索关键词都返回0条推文
**原因**: 
- Cookie有效 ✅
- 页面能访问 ✅
- 但找不到推文元素: `article[data-testid="tweet"]`

**可能原因**:
1. X更改了页面结构/选择器
2. Headless模式下页面加载不完整
3. 需要更长等待时间或更好的反检测措施

**已尝试**:
- 增加等待时间: 部分改善但仍失败
- 优化浏览器参数: 未解决
- 非headless测试: 服务器无图形界面无法测试

**建议解决方案**:
1. 查看截图 `logs/x_page.png` 分析页面状态
2. 使用浏览器开发者工具检查最新选择器
3. 考虑使用代理或API替代方案

### 2. 调度器统计不更新 (优先级: 中)
**现象**: 手动触发执行成功(爬取66条,新增23条),但API显示执行0次
**原因**: 单例模式跨进程问题,命令行进程和API进程的调度器实例不同步
**位置**: `api/routes/scheduler.py` 的 `/run` 端点
**需要**: 在run端点内部更新统计 (已尝试但有导入错误)

### 3. 前端显示问题 (优先级: 低)
- 主页卡片缺少数据统计
- 调度器页面统计不更新
- 需要添加自动刷新和实时数据

## 📁 关键文件位置

### 配置文件
- 爬虫配置: `config/scraper_config.yaml`
- X Cookie: `config/x_cookies.json`
- Reddit Cookie: `config/reddit_cookies.json`

### 爬虫代码
- X爬虫: `scrapers/x_scraper.py`
- Reddit爬虫: `scrapers/reddit_scraper_v3.py`

### 后端代码
- API入口: `api/app.py`
- 调度器: `scheduler/scheduler_manager.py`
- 任务执行: `scheduler/scraper_tasks.py`
- 策略管理: `strategy/strategy_manager.py`

### 前端模板
- 主页: `api/templates/home.html`
- X页面: `api/templates/x.html`
- 调度器: `api/templates/scheduler.html`

### 数据库
- 模型定义: `database/models.py`

## 🔧 常用命令

### 服务管理
```bash
# 启动服务
cd ~/social-media-scraper
nohup python3 api/app.py > logs/web_service.log 2>&1 &

# 停止服务
pkill -9 -f "api/app.py"

# 查看日志
tail -f logs/web_service.log
```

### 测试爬虫
```bash
# 测试X爬虫
cd ~/social-media-scraper/scrapers
python3 x_scraper.py

# 测试调度任务
cd ~/social-media-scraper
python3 -c "
import sys; sys.path.insert(0, '.')
from scheduler.scraper_tasks import run_scraper_task
result = run_scraper_task()
print(result)
"
```

### 数据库查询
```bash
python3 << 'PYEOF'
import sys
sys.path.insert(0, '/home/antsbtw/social-media-scraper')
from database.models import SessionLocal
from sqlalchemy import text

s = SessionLocal()
x = s.execute(text("SELECT COUNT(*) FROM x_posts")).fetchone()[0]
r = s.execute(text("SELECT COUNT(*) FROM reddit_posts")).fetchone()[0]
print(f"X: {x}, Reddit: {r}")
s.close()
PYEOF
```

## 📝 下一步工作建议

### 立即要做的 (优先级)
1. **修复X爬虫选择器** - 这是核心功能
2. **修复调度器统计更新** - 影响监控
3. **添加主页统计显示** - 改善用户体验

### 可以延后的
4. 测试Reddit爬虫
5. 添加更多策略
6. 优化错误处理和日志
7. 添加数据导出功能
8. 设置定时任务 (cron)

## 🎯 系统架构总结
```
社交媒体爬虫系统
├── Web API (FastAPI) - 端口8000
│   ├── 页面路由 (Jinja2模板)
│   ├── REST API
│   └── 调度器管理
├── 调度器 (APScheduler)
│   ├── 后台任务调度
│   ├── 策略读取
│   └── 爬虫调用
├── 爬虫模块
│   ├── X爬虫 (Playwright)
│   └── Reddit爬虫 (Playwright)
├── 数据库 (PostgreSQL)
│   ├── x_posts表
│   ├── reddit_posts表
│   └── scraping_strategies表
└── 策略管理
    ├── CRUD操作
    └── 优先级调度
```

## 💡 继续对话的提示词

当你需要继续这个项目时,请使用以下提示词:

**"我正在开发一个社交媒体爬虫系统,项目在/home/antsbtw/social-media-scraper。当前状态:
- 已有X爬虫(260条数据)但headless模式找不到推文元素
- 调度器运行正常但统计不更新  
- Web界面基本完成但缺少统计显示
- 服务运行在192.168.1.240:8000

请查看PROJECT_STATUS.md了解详情,然后帮我[具体要做的事情]"**
