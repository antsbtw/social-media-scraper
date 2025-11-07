"""
X (Twitter) API 路由
"""
from fastapi import APIRouter
from sqlalchemy import desc
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from database.models import XPost, SessionLocal

router = APIRouter(prefix="/api/x", tags=["X"])


@router.get("/posts")
async def get_x_posts(limit: int = 100):
    """获取 X 推文列表"""
    session = SessionLocal()
    
    try:
        posts = session.query(XPost).order_by(desc(XPost.scraped_at)).limit(limit).all()
        
        return {
            "success": True,
            "total": len(posts),
            "posts": [
                {
                    "id": post.id,
                    "post_id": post.post_id,
                    "username": post.username,
                    "display_name": post.display_name,
                    "content": post.content,
                    "url": post.url,
                    "likes": post.likes,
                    "retweets": post.retweets,
                    "replies": post.replies,
                    "views": post.views,
                    "posted_at": post.posted_at.strftime("%Y-%m-%d %H:%M:%S") if post.posted_at else None,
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
async def get_x_post(post_id: int):
    """获取单个 X 推文"""
    session = SessionLocal()
    
    try:
        post = session.query(XPost).filter(XPost.id == post_id).first()
        
        if not post:
            return {
                "success": False,
                "error": "推文不存在"
            }
        
        return {
            "success": True,
            "post": {
                "id": post.id,
                "post_id": post.post_id,
                "username": post.username,
                "display_name": post.display_name,
                "content": post.content,
                "url": post.url,
                "likes": post.likes,
                "retweets": post.retweets,
                "replies": post.replies,
                "views": post.views,
                "posted_at": post.posted_at.strftime("%Y-%m-%d %H:%M:%S") if post.posted_at else None,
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