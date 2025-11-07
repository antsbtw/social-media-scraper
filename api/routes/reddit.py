"""
Reddit API 路由
"""
from fastapi import APIRouter
from sqlalchemy import desc
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from database.models import RedditPost, SessionLocal

router = APIRouter(prefix="/api/reddit", tags=["Reddit"])


@router.get("/posts")
async def get_reddit_posts(limit: int = 100):
    """获取 Reddit 帖子列表"""
    session = SessionLocal()
    
    try:
        posts = session.query(RedditPost).order_by(desc(RedditPost.scraped_at)).limit(limit).all()
        
        return {
            "success": True,
            "total": len(posts),
            "posts": [
                {
                    "id": post.id,
                    "post_id": post.post_id,
                    "title": post.title,
                    "subreddit": post.subreddit,
                    "author": post.author,
                    "content": post.content,
                    "url": post.url,
                    "upvotes": post.upvotes,
                    "comments_count": post.comments_count,
                    "created_at": post.created_at.strftime("%Y-%m-%d %H:%M:%S") if post.created_at else None,
                    "scraped_at": post.scraped_at.strftime("%Y-%m-%d %H:%M:%S")
                }
                for post in posts
            ]
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
    finally:
        session.close()


@router.get("/posts/{post_id}")
async def get_reddit_post(post_id: int):
    """获取单个 Reddit 帖子"""
    session = SessionLocal()
    
    try:
        post = session.query(RedditPost).filter(RedditPost.id == post_id).first()
        
        if not post:
            return {
                "success": False,
                "error": "帖子不存在"
            }
        
        return {
            "success": True,
            "post": {
                "id": post.id,
                "post_id": post.post_id,
                "title": post.title,
                "subreddit": post.subreddit,
                "author": post.author,
                "content": post.content,
                "url": post.url,
                "upvotes": post.upvotes,
                "comments_count": post.comments_count,
                "created_at": post.created_at.strftime("%Y-%m-%d %H:%M:%S") if post.created_at else None,
                "scraped_at": post.scraped_at.strftime("%Y-%m-%d %H:%M:%S")
            }
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
    finally:
        session.close()