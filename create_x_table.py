"""
创建 X/Twitter 数据表
"""
from database.models import Base, engine, XPost

print("🔧 创建 X/Twitter 数据表...")

# 创建表
Base.metadata.create_all(engine, tables=[XPost.__table__])

print("✅ x_posts 表创建成功！")

# 验证
from sqlalchemy import inspect
inspector = inspect(engine)
if 'x_posts' in inspector.get_table_names():
    print("✅ 数据表验证通过")
    columns = inspector.get_columns('x_posts')
    print(f"📋 表结构：{len(columns)} 个字段")
    for col in columns:
        print(f"   - {col['name']}: {col['type']}")
else:
    print("❌ 数据表创建失败")
