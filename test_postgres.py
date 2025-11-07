import psycopg2
from sqlalchemy import create_engine, text
import sys

print("🧪 测试 PostgreSQL 连接...")

# 请在这里填写你的密码
DB_PASSWORD = "Quiet&4Postgres"

# 方法1：使用 psycopg2
print("\n1️⃣ 测试 psycopg2...")
try:
    conn = psycopg2.connect(
        host="localhost",
        database="social_media_db",
        user="scraper_user",
        password=DB_PASSWORD
    )
    cursor = conn.cursor()
    cursor.execute("SELECT version();")
    version = cursor.fetchone()[0]
    print(f"   ✅ psycopg2 连接成功！")
    print(f"   📌 PostgreSQL 版本：{version[:60]}...")
    cursor.close()
    conn.close()
except Exception as e:
    print(f"   ❌ psycopg2 连接失败：{e}")
    sys.exit(1)

# 方法2：使用 SQLAlchemy
print("\n2️⃣ 测试 SQLAlchemy...")
try:
    engine = create_engine(
        f'postgresql://scraper_user:{DB_PASSWORD}@localhost/social_media_db'
    )
    with engine.connect() as conn:
        result = conn.execute(text("SELECT current_database(), current_user"))
        db, user = result.fetchone()
        print(f"   ✅ SQLAlchemy 连接成功！")
        print(f"   📌 当前数据库：{db}")
        print(f"   📌 当前用户：{user}")
except Exception as e:
    print(f"   ❌ SQLAlchemy 连接失败：{e}")
    sys.exit(1)

print("\n" + "="*60)
print("🎉 PostgreSQL 安装配置完成！")
print("✅ Python 可以正常连接数据库")
print("✅ 可以开始构建爬虫项目了")
print("="*60)
