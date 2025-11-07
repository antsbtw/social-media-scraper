"""
统计 API 路由
"""
from fastapi import APIRouter
from sqlalchemy import func
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from database.models import RedditPost, XPost, SessionLocal

router = APIRouter(prefix="/api/stats", tags=["Statistics"])


@router.get("/")
async def get_stats():
    """获取整体统计信息"""
    session = SessionLocal()
    
    try:
        # Reddit 统计
        reddit_total = session.query(RedditPost).count()
        reddit_subreddits = session.query(
            RedditPost.subreddit,
            func.count(RedditPost.id)
        ).group_by(RedditPost.subreddit).all()
        
        # X 统计
        x_total = session.query(XPost).count()
        x_users = session.query(
            XPost.username,
            func.count(XPost.id)
        ).group_by(XPost.username).all()
        
        return {
            "success": True,
            "reddit": {
                "total_posts": reddit_total,
                "subreddit_distribution": [
                    {"subreddit": s[0], "count": s[1]}
                    for s in reddit_subreddits
                ]
            },
            "x": {
                "total_posts": x_total,
                "user_distribution": [
                    {"username": u[0], "count": u[1]}
                    for u in x_users
                ]
            },
            "total": reddit_total + x_total
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
    finally:
        session.close()


@router.get("/reddit")
async def get_reddit_stats():
    """获取 Reddit 详细统计"""
    session = SessionLocal()
    
    try:
        total = session.query(RedditPost).count()
        
        # 按版块统计
        by_subreddit = session.query(
            RedditPost.subreddit,
            func.count(RedditPost.id).label('count')
        ).group_by(RedditPost.subreddit).order_by(func.count(RedditPost.id).desc()).all()
        
        # 按作者统计
        by_author = session.query(
            RedditPost.author,
            func.count(RedditPost.id).label('count')
        ).group_by(RedditPost.author).order_by(func.count(RedditPost.id).desc()).limit(20).all()
        
        # 总点赞数
        total_upvotes = session.query(func.sum(RedditPost.upvotes)).scalar() or 0
        
        # 总评论数
        total_comments = session.query(func.sum(RedditPost.comments_count)).scalar() or 0
        
        return {
            "success": True,
            "total_posts": total,
            "total_upvotes": total_upvotes,
            "total_comments": total_comments,
            "by_subreddit": [
                {"subreddit": s[0], "count": s[1]}
                for s in by_subreddit
            ],
            "top_authors": [
                {"author": a[0], "count": a[1]}
                for a in by_author
            ]
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
    finally:
        session.close()


@router.get("/x")
async def get_x_stats():
    """获取 X 详细统计"""
    session = SessionLocal()
    
    try:
        total = session.query(XPost).count()
        
        # 按用户统计
        by_user = session.query(
            XPost.username,
            func.count(XPost.id).label('count')
        ).group_by(XPost.username).order_by(func.count(XPost.id).desc()).limit(20).all()
        
        # 总互动数
        total_likes = session.query(func.sum(XPost.likes)).scalar() or 0
        total_retweets = session.query(func.sum(XPost.retweets)).scalar() or 0
        total_replies = session.query(func.sum(XPost.replies)).scalar() or 0
        
        return {
            "success": True,
            "total_posts": total,
            "total_likes": total_likes,
            "total_retweets": total_retweets,
            "total_replies": total_replies,
            "total_interactions": total_likes + total_retweets + total_replies,
            "top_users": [
                {"username": u[0], "count": u[1]}
                for u in by_user
            ]
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
    finally:
        session.close()
@router.get("/summary")
async def get_summary():
    """获取数据汇总统计"""
    try:
        from database.models import SessionLocal
        from sqlalchemy import text
        
        session = SessionLocal()
        
        # X统计
        x_count = session.execute(text("SELECT COUNT(*) FROM x_posts")).fetchone()[0]
        x_today = session.execute(text("""
            SELECT COUNT(*) FROM x_posts 
            WHERE DATE(scraped_at) = CURRENT_DATE
        """)).fetchone()[0]
        
        # Reddit统计
        reddit_count = session.execute(text("SELECT COUNT(*) FROM reddit_posts")).fetchone()[0]
        reddit_today = session.execute(text("""
            SELECT COUNT(*) FROM reddit_posts 
            WHERE DATE(scraped_at) = CURRENT_DATE
        """)).fetchone()[0]
        
        session.close()
        
        return {
            "success": True,
            "data": {
                "x": {
                    "total": x_count,
                    "today": x_today
                },
                "reddit": {
                    "total": reddit_count,
                    "today": reddit_today
                }
            }
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
