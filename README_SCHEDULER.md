# 🚀 社交媒体爬虫 - 配置与调度系统使用指南

## 📋 目录

- [系统概述](#系统概述)
- [快速开始](#快速开始)
- [配置详解](#配置详解)
- [命令行工具](#命令行工具)
- [高级用法](#高级用法)
- [常见问题](#常见问题)

---

## 系统概述

### ✨ 新增功能

1. **配置文件管理**
   - YAML 格式配置文件
   - 支持热重载（无需重启）
   - 灵活的关键词和参数配置

2. **定时任务系统**
   - 基于 APScheduler
   - 支持间隔执行和 Cron 表达式
   - 自动重试机制
   - 详细的任务统计

3. **命令行管理工具**
   - 启动/停止调度器
   - 查看运行状态
   - 手动触发任务
   - 查看日志

### 📂 文件结构

```
~/social-media-scraper/
├── config/
│   ├── scraper_config.yaml        # ⭐ 配置文件
│   ├── config_manager.py          # 配置管理器
│   ├── settings.py                # 数据库配置
│   ├── reddit_cookies.json
│   └── x_cookies.json
├── scheduler/
│   ├── __init__.py
│   ├── scraper_tasks.py           # 任务执行器
│   └── scheduler_manager.py       # 调度管理器
├── manage.py                      # ⭐ 命令行工具
├── scrapers/
│   ├── reddit_scraper_v3.py
│   └── x_scraper.py
└── logs/
    └── scheduler.log              # 调度器日志
```

---

## 快速开始

### 1. 部署系统

```bash
# 运行部署脚本
chmod +x install.sh
./install.sh
```

### 2. 配置关键词

编辑配置文件：
```bash
cd ~/social-media-scraper
nano config/scraper_config.yaml
```

修改关键词部分：
```yaml
keywords:
  reddit:
    - "翻墙"
    - "VPN"
    - "Great Firewall"
  x:
    - "翻墙"
    - "GFW"
    - "censorship"
```

### 3. 测试运行

```bash
# 手动执行一次，测试是否正常
python manage.py run
```

### 4. 启动调度器

```bash
# 后台启动调度器
python manage.py start --daemon
```

### 5. 查看状态

```bash
python manage.py status
```

---

## 配置详解

### 关键配置项

#### 1. 关键词配置

```yaml
keywords:
  reddit:                # Reddit 平台的关键词
    - "keyword1"
    - "keyword2"
  x:                     # X (Twitter) 平台的关键词
    - "keyword1"
    - "keyword2"
```

**说明：**
- 支持中英文
- 每个关键词会独立搜索
- 可以为不同平台设置不同关键词

#### 2. 平台配置

```yaml
platforms:
  reddit:
    enabled: true          # 是否启用
    limit: 20              # 每次爬取数量
    fetch_content: true    # 是否爬取正文
    headless: true         # 无头模式
  
  x:
    enabled: true
    limit: 20
    headless: true
```

**说明：**
- `enabled`: 控制平台开关
- `limit`: 每个关键词爬取的数量
- `fetch_content`: Reddit 特有，是否爬取帖子正文
- `headless`: 是否显示浏览器窗口

#### 3. 定时任务配置

**方式 A：间隔执行**
```yaml
scheduler:
  enabled: true
  interval:
    hours: 2             # 每 2 小时执行一次
    minutes: 0
  cron: null             # 不使用 cron
```

**方式 B：Cron 表达式**
```yaml
scheduler:
  enabled: true
  interval:
    hours: 0
    minutes: 0
  cron: "0 8-20/2 * * *"  # 每天 8:00-20:00，每 2 小时
```

**Cron 表达式示例：**
- `"0 * * * *"` - 每小时执行一次
- `"0 */2 * * *"` - 每 2 小时执行一次
- `"0 8,12,18 * * *"` - 每天 8:00, 12:00, 18:00 执行
- `"0 9-17 * * 1-5"` - 工作日 9:00-17:00 每小时执行

#### 4. 错误处理

```yaml
scheduler:
  retry:
    max_attempts: 3      # 失败后最大重试次数
    delay: 60            # 重试延迟（秒）
```

#### 5. 日志配置

```yaml
logging:
  level: "INFO"                    # DEBUG, INFO, WARNING, ERROR
  file: "logs/scheduler.log"
  max_size: 10                     # 单个文件最大 10MB
  backup_count: 5                  # 保留 5 个日志文件
  console: true                    # 输出到控制台
```

---

## 命令行工具

### 基本命令

#### 1. 启动调度器

```bash
# 前台运行（调试用）
python manage.py start

# 后台运行（推荐）
python manage.py start --daemon

# 详细输出
python manage.py start --daemon -v
```

#### 2. 停止调度器

```bash
python manage.py stop
```

#### 3. 查看状态

```bash
python manage.py status
```

输出示例：
```
============================================================
📊 调度器状态
============================================================

🔧 运行状态: ✅ 运行中

📅 任务信息:
  • 任务名称: Social Media Scraper Task
  • 任务 ID: scraper_job
  • 执行规则: interval[0:02:00]
  • 下次执行: 2024-01-01 14:00:00

📈 执行统计:
  • 总执行次数: 10
  • 成功次数: 9
  • 失败次数: 1
  • 最后执行: 2024-01-01 12:00:00

⚙️  平台配置:
  • REDDIT: ✅ 启用
    - 关键词: 翻墙, VPN, Great Firewall
    - 每次爬取: 20 条
  • X: ✅ 启用
    - 关键词: 翻墙, GFW, censorship
    - 每次爬取: 20 条
============================================================
```

#### 4. 手动执行

```bash
# 立即执行一次爬虫任务（不影响定时任务）
python manage.py run
```

#### 5. 配置管理

```bash
# 查看当前配置
python manage.py config --show

# 重新加载配置
python manage.py config --reload

# 修改配置项
python manage.py config --set platforms.reddit.enabled=false
python manage.py config --set platforms.reddit.limit=50
```

#### 6. 查看日志

```bash
# 查看最后 50 行日志
python manage.py logs

# 查看最后 100 行
python manage.py logs -n 100

# 实时跟踪日志（类似 tail -f）
python manage.py logs -f
```

---

## 高级用法

### 1. 多关键词爬取

配置文件支持为每个平台设置多个关键词，系统会依次爬取：

```yaml
keywords:
  reddit:
    - "VPN"
    - "Great Firewall"
    - "翻墙"
    - "GFW"
    - "censorship"
```

### 2. 不同平台不同配置

```yaml
platforms:
  reddit:
    enabled: true
    limit: 30              # Reddit 爬 30 条
    fetch_content: true
  
  x:
    enabled: true
    limit: 50              # X 爬 50 条
```

### 3. 灵活的执行时间

**场景 1：工作时间段执行**
```yaml
scheduler:
  cron: "0 9-18/2 * * 1-5"  # 工作日 9:00-18:00，每 2 小时
```

**场景 2：避开高峰期**
```yaml
scheduler:
  cron: "0 0-6,22-23 * * *"  # 凌晨和深夜每小时执行
```

**场景 3：每天固定时间**
```yaml
scheduler:
  cron: "0 8,12,18,22 * * *"  # 每天 4 次：8:00, 12:00, 18:00, 22:00
```

### 4. 使用 systemd 管理（推荐）

创建服务文件：
```bash
sudo nano /etc/systemd/system/scraper-scheduler.service
```

内容：
```ini
[Unit]
Description=Social Media Scraper Scheduler
After=network.target postgresql.service

[Service]
Type=simple
User=antsbtw
WorkingDirectory=/home/antsbtw/social-media-scraper
ExecStart=/usr/bin/python3 /home/antsbtw/social-media-scraper/manage.py start --daemon
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

启用服务：
```bash
sudo systemctl daemon-reload
sudo systemctl enable scraper-scheduler
sudo systemctl start scraper-scheduler

# 查看状态
sudo systemctl status scraper-scheduler

# 查看日志
sudo journalctl -u scraper-scheduler -f
```

### 5. 配置热重载

修改配置文件后，无需重启调度器：

```bash
# 方法 1：使用命令重载
python manage.py config --reload

# 方法 2：下次任务执行时自动重载
# （任务执行器会在每次运行前检查配置是否更新）
```

---

## 常见问题

### Q1: 如何查看调度器是否在运行？

```bash
python manage.py status
```

或检查进程：
```bash
ps aux | grep "manage.py start"
```

### Q2: 如何修改爬取频率？

编辑配置文件：
```bash
nano ~/social-media-scraper/config/scraper_config.yaml
```

修改 `scheduler.interval` 或 `scheduler.cron`。

如果调度器正在运行，重载配置：
```bash
python manage.py config --reload
```

### Q3: 如何添加新的关键词？

编辑配置文件，在 `keywords` 部分添加：
```yaml
keywords:
  reddit:
    - "新关键词1"
    - "新关键词2"
```

配置会在下次任务执行时自动生效。

### Q4: 如何禁用某个平台？

```bash
# 方法 1：命令行
python manage.py config --set platforms.reddit.enabled=false

# 方法 2：编辑配置文件
nano config/scraper_config.yaml
# 设置 platforms.reddit.enabled: false
```

### Q5: 日志在哪里查看？

```bash
# 使用命令查看
python manage.py logs

# 或直接查看文件
tail -f ~/social-media-scraper/logs/scheduler.log
```

### Q6: 如何处理 Cookie 过期？

当爬虫提示登录失败时：

1. 停止调度器：`python manage.py stop`
2. 重新登录并保存 Cookie：
   ```bash
   python login_reddit.py
   python login_x.py  # 如果有的话
   ```
3. 重启调度器：`python manage.py start --daemon`

### Q7: 如何备份数据库？

```bash
# 备份
pg_dump -U scraper_user -d social_media_db > backup_$(date +%Y%m%d).sql

# 恢复
psql -U scraper_user -d social_media_db < backup_20240101.sql
```

### Q8: 调度器意外停止怎么办？

检查日志：
```bash
python manage.py logs -n 200
```

重新启动：
```bash
python manage.py start --daemon
```

使用 systemd 管理可以实现自动重启（见高级用法）。

### Q9: 如何测试配置是否正确？

```bash
# 1. 验证配置文件语法
python -c "import yaml; yaml.safe_load(open('config/scraper_config.yaml'))"

# 2. 测试配置读取
python -c "from config.config_manager import get_config; print(get_config().get_keywords('reddit'))"

# 3. 手动执行一次
python manage.py run
```

### Q10: 如何调整爬取数量？

```bash
# 快速修改
python manage.py config --set platforms.reddit.limit=50
python manage.py config --set platforms.x.limit=30
```

---

## 📊 监控建议

### 1. 定期检查状态

```bash
# 添加到 crontab
crontab -e

# 每天早上 8 点检查状态
0 8 * * * cd /home/antsbtw/social-media-scraper && python manage.py status >> logs/daily_status.log 2>&1
```

### 2. 数据库监控

```bash
# 查看数据增长
psql -U scraper_user -d social_media_db -c "
SELECT 
    'reddit_posts' as table_name, 
    COUNT(*) as total, 
    COUNT(DISTINCT DATE(scraped_at)) as days,
    COUNT(*) / NULLIF(COUNT(DISTINCT DATE(scraped_at)), 0) as avg_per_day
FROM reddit_posts
UNION ALL
SELECT 
    'x_posts', 
    COUNT(*), 
    COUNT(DISTINCT DATE(scraped_at)),
    COUNT(*) / NULLIF(COUNT(DISTINCT DATE(scraped_at)), 0)
FROM x_posts;
"
```

### 3. 磁盘空间监控

```bash
# 检查日志文件大小
du -sh logs/

# 检查数据库大小
psql -U scraper_user -d social_media_db -c "
SELECT 
    pg_size_pretty(pg_database_size('social_media_db')) as database_size;
"
```

---

## 🎓 最佳实践

1. **合理设置爬取频率**
   - 避免过于频繁（容易被封禁）
   - 建议：2-4 小时一次

2. **定期维护**
   - 每周检查日志
   - 每月清理旧数据
   - 定期备份数据库

3. **Cookie 管理**
   - 定期更新 Cookie
   - 保持登录状态有效

4. **监控和告警**
   - 使用 systemd 实现自动重启
   - 配置日志轮转
   - 设置磁盘空间告警

5. **安全性**
   - 不要在配置文件中明文存储敏感信息
   - 限制配置文件权限：`chmod 600 config/scraper_config.yaml`
   - 定期更新依赖包

---

## 📞 技术支持

如有问题，请查看：
- 日志文件：`logs/scheduler.log`
- 项目文档：`docs/` 目录
- 配置文件：`config/scraper_config.yaml`

---

**祝使用愉快！** 🎉