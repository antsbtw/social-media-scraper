"""
路由模块初始化
"""
from fastapi import APIRouter

from .pages import router as pages_router
from .reddit import router as reddit_router
from .x import router as x_router
from .scheduler import router as scheduler_router
from .stats import router as stats_router
from .strategies import router as strategies_router

__all__ = [
    'pages_router',
    'reddit_router',
    'x_router',
    'scheduler_router',
    'stats_router',
    'strategies_router'
]
