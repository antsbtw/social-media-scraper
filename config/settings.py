"""
项目配置文件
"""

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'database': 'social_media_db',
    'user': 'scraper_user',
    'password': 'Quiet&4Postgres',  # ⚠️ 改成你的密码
}

# SQLAlchemy 连接字符串
DATABASE_URL = f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}/{DB_CONFIG['database']}"

# Reddit 配置
REDDIT_CONFIG = {
    'target_subreddit': 'python',  # 目标版块（可以改成其他的）
    'posts_limit': 10,              # 爬取帖子数量
    'headless': True,               # 无头模式（不显示浏览器）
}

# Playwright 配置
PLAYWRIGHT_CONFIG = {
    'headless': True,
    'timeout': 30000,  # 30秒超时
}