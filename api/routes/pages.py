"""
页面路由 - HTML 页面
"""
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import desc
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from database.models import RedditPost, XPost, SessionLocal

router = APIRouter()
templates = Jinja2Templates(directory="api/templates")


@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """首页"""
    session = SessionLocal()
    
    try:
        # Reddit 统计
        reddit_total = session.query(RedditPost).count()
        yesterday = datetime.now() - timedelta(days=1)
        reddit_recent = session.query(RedditPost).filter(
            RedditPost.scraped_at >= yesterday
        ).count()
        
        # X 统计
        x_total = session.query(XPost).count()
        x_recent = session.query(XPost).filter(
            XPost.scraped_at >= yesterday
        ).count()
        
        return templates.TemplateResponse(
            "home.html",
            {
                "request": request,
                "reddit_total": reddit_total,
                "reddit_recent": reddit_recent,
                "x_total": x_total,
                "x_recent": x_recent,
                "total": reddit_total + x_total
            }
        )
    finally:
        session.close()


@router.get("/reddit", response_class=HTMLResponse)
async def reddit_page(request: Request):
    """Reddit 页面"""
    session = SessionLocal()
    
    try:
        posts = session.query(RedditPost).order_by(desc(RedditPost.scraped_at)).limit(50).all()
        total_count = session.query(RedditPost).count()
        
        return templates.TemplateResponse(
            "reddit.html",
            {
                "request": request,
                "posts": posts,
                "total_count": total_count
            }
        )
    finally:
        session.close()


@router.get("/x", response_class=HTMLResponse)
async def x_page(request: Request):
    """X 页面"""
    session = SessionLocal()
    
    try:
        posts = session.query(XPost).order_by(desc(XPost.scraped_at)).limit(50).all()
        total_count = session.query(XPost).count()
        
        return templates.TemplateResponse(
            "x.html",
            {
                "request": request,
                "posts": posts,
                "total_count": total_count
            }
        )
    finally:
        session.close()


@router.get("/scheduler", response_class=HTMLResponse)
async def scheduler_page(request: Request):
    """调度器管理页面"""
    return templates.TemplateResponse(
        "scheduler.html",
        {"request": request}
    )

@router.get("/config", response_class=HTMLResponse)
async def config_page(request: Request):
    """配置管理页面"""
    return templates.TemplateResponse(
        "config.html",
        {"request": request}
    )


@router.get("/strategies", response_class=HTMLResponse)
async def strategies_page(request: Request):
    """策略管理页面"""
    return templates.TemplateResponse(
        "strategies.html",
        {"request": request}
    )


@router.get("/strategies/new", response_class=HTMLResponse)
async def strategy_new_page(request: Request):
    """新建策略页面"""
    return templates.TemplateResponse(
        "strategy_edit.html",
        {"request": request}
    )


@router.get("/strategies/edit/{strategy_id}", response_class=HTMLResponse)  # ← 只改这一行
async def strategy_edit_page(request: Request, strategy_id: int):
    """编辑策略页面"""
    return templates.TemplateResponse(
        "strategy_edit.html",
        {"request": request, "strategy_id": strategy_id}
    )