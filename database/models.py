"""
数据库模型定义
"""
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import DATABASE_URL

Base = declarative_base()

# Reddit 帖子表
class RedditPost(Base):
    __tablename__ = 'reddit_posts'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(String(50), unique=True, nullable=False, index=True)  # Reddit 的帖子 ID
    subreddit = Column(String(100), nullable=False, index=True)            # 所属版块
    title = Column(String(500), nullable=False)                            # 标题
    author = Column(String(100))                                           # 作者
    content = Column(Text)                                                 # 正文内容
    url = Column(String(500))                                              # 帖子链接
    upvotes = Column(Integer, default=0)                                   # 点赞数
    comments_count = Column(Integer, default=0)                            # 评论数
    created_at = Column(DateTime)                                          # Reddit 发布时间
    scraped_at = Column(DateTime, default=datetime.now)                    # 爬取时间
    
    def __repr__(self):
        return f"<RedditPost(id={self.id}, title='{self.title[:30]}...')>"


# Reddit 评论表（后续可以扩展）
class RedditComment(Base):
    __tablename__ = 'reddit_comments'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    comment_id = Column(String(50), unique=True, nullable=False, index=True)
    post_id = Column(String(50), nullable=False, index=True)               # 关联的帖子 ID
    author = Column(String(100))
    content = Column(Text)
    upvotes = Column(Integer, default=0)
    created_at = Column(DateTime)
    scraped_at = Column(DateTime, default=datetime.now)
    
    def __repr__(self):
        return f"<RedditComment(id={self.id}, post_id='{self.post_id}')>"


# 创建数据库引擎和会话
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)


def init_database():
    """初始化数据库（创建所有表）"""
    print("🗄️  正在创建数据库表...")
    Base.metadata.create_all(engine)
    print("✅ 数据库表创建成功！")
    
    # 显示已创建的表
    from sqlalchemy import inspect
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print(f"📋 已创建的表：{tables}")


if __name__ == "__main__":
    # 可以直接运行此文件来初始化数据库
    init_database()

# ==================== X/Twitter 数据模型 ====================

class XPost(Base):
    """X (Twitter) 帖子数据模型"""
    __tablename__ = 'x_posts'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(String(50), unique=True, nullable=False, index=True)  # 推文 ID
    username = Column(String(100))  # 用户名
    display_name = Column(String(200))  # 显示名称
    content = Column(Text)  # 推文内容
    url = Column(String(1000))  # 推文链接
    likes = Column(Integer, default=0)  # 点赞数
    retweets = Column(Integer, default=0)  # 转发数
    replies = Column(Integer, default=0)  # 回复数
    views = Column(Integer, default=0)  # 查看数
    posted_at = Column(DateTime)  # 发布时间
    scraped_at = Column(DateTime, default=datetime.now)  # 爬取时间
    
    def __repr__(self):
        return f"<XPost(id={self.id}, username={self.username}, content={self.content[:50]}...)>"
