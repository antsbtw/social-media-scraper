"""
策略管理数据库模型 - 优化版
版本: v2.0
更新: 优化了 enabled 字段语义和关键词匹配逻辑
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Time, JSON, ARRAY
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class ScrapingStrategy(Base):
    """爬取策略模型"""
    __tablename__ = 'scraping_strategies'
    
    # ==================== 基本信息 ====================
    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    display_name = Column(String(200), nullable=False)
    description = Column(Text)
    
    # ⭐ 重要：enabled 字段语义变更
    # 旧语义：策略是否启用（启用/禁用开关）
    # 新语义：策略是否被调度器执行（勾选框，True=调度器会执行，False=跳过）
    # 前端展示：Checkbox 复选框
    enabled = Column(Boolean, default=True)
    
    priority = Column(Integer, default=5)  # 1-10, 1最高
    
    # ==================== 平台配置 ====================
    platform = Column(String(20), nullable=False)  # reddit, x
    
    # ⚠️ 已废弃：simple 模式的关键词列表（向后兼容保留）
    keywords = Column(ARRAY(String), default=[])
    
    # ⭐ 关键词逻辑类型
    # - 'simple': 简单OR逻辑（使用 keywords 字段，任一匹配即可）
    # - 'advanced': 高级逻辑（使用下面三个字段组合）
    keyword_logic_type = Column(String(20), default='simple')
    
    # ⭐ 关键词逻辑字段（advanced 模式）
    # must_have (AND): 必须同时包含所有这些词
    keyword_must_have = Column(ARRAY(String), default=[])
    
    # should_have (OR): 至少包含其中一个词
    keyword_should_have = Column(ARRAY(String), default=[])
    
    # must_not_have (NOT): 必须不包含这些词（排除）
    keyword_must_not_have = Column(ARRAY(String), default=[])
    
    # 每次爬取数量限制
    limit_per_run = Column(Integer, default=20)
    
    # ==================== 时间过滤（内容时间）====================
    time_filter_enabled = Column(Boolean, default=False)
    time_filter_mode = Column(String(20), default='recent')  # recent, range
    time_filter_max_age = Column(String(20))  # 30m, 1h, 24h, 7d
    time_filter_start_date = Column(DateTime)
    time_filter_end_date = Column(DateTime)
    
    # ==================== 调度配置 ====================
    schedule_type = Column(String(20), default='interval')  # interval, cron, manual
    schedule_interval = Column(String(20), default='2h')  # 10m, 30m, 1h, 2h
    schedule_cron = Column(String(50))
    
    # ==================== 时间窗口（执行时间）====================
    time_window_enabled = Column(Boolean, default=False)
    time_window_timezone = Column(String(50), default='Asia/Shanghai')
    time_window_start_time = Column(Time)
    time_window_end_time = Column(Time)
    time_window_weekdays = Column(ARRAY(Integer), default=[1, 2, 3, 4, 5, 6, 7])
    time_window_exclude_dates = Column(ARRAY(String), default=[])
    time_window_config = Column(JSON)  # 复杂配置
    
    # ==================== 去重配置 ====================
    deduplication_enabled = Column(Boolean, default=True)
    check_existing = Column(Boolean, default=True)
    
    # ==================== 元数据 ====================
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    last_run_at = Column(DateTime)
    next_run_at = Column(DateTime)
    
    # ==================== 统计 ====================
    total_runs = Column(Integer, default=0)
    total_items_scraped = Column(Integer, default=0)
    total_new_items = Column(Integer, default=0)
    
    def __repr__(self):
        return f"<Strategy(name='{self.name}', platform='{self.platform}', selected={self.enabled})>"
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'display_name': self.display_name,
            'description': self.description,
            'enabled': self.enabled,  # ⭐ 前端用作 Checkbox 的值
            'priority': self.priority,
            'platform': self.platform,
            
            # 兼容旧的 keywords 字段
            'keywords': self.keywords,
            
            # ⭐ 新的关键词逻辑
            'keyword_logic': {
                'type': self.keyword_logic_type,
                'must_have': self.keyword_must_have or [],      # AND
                'should_have': self.keyword_should_have or [],  # OR
                'must_not_have': self.keyword_must_not_have or []  # NOT
            },
            
            'limit_per_run': self.limit_per_run,
            
            'time_filter': {
                'enabled': self.time_filter_enabled,
                'mode': self.time_filter_mode,
                'max_age': self.time_filter_max_age,
                'start_date': self.time_filter_start_date.isoformat() if self.time_filter_start_date else None,
                'end_date': self.time_filter_end_date.isoformat() if self.time_filter_end_date else None
            },
            
            'schedule': {
                'type': self.schedule_type,
                'interval': self.schedule_interval,
                'cron': self.schedule_cron
            },
            
            'time_window': {
                'enabled': self.time_window_enabled,
                'timezone': self.time_window_timezone,
                'start_time': self.time_window_start_time.isoformat() if self.time_window_start_time else None,
                'end_time': self.time_window_end_time.isoformat() if self.time_window_end_time else None,
                'weekdays': self.time_window_weekdays,
                'exclude_dates': self.time_window_exclude_dates,
                'config': self.time_window_config
            },
            
            'deduplication': {
                'enabled': self.deduplication_enabled,
                'check_existing': self.check_existing
            },
            
            'metadata': {
                'created_at': self.created_at.isoformat() if self.created_at else None,
                'updated_at': self.updated_at.isoformat() if self.updated_at else None,
                'last_run_at': self.last_run_at.isoformat() if self.last_run_at else None,
                'next_run_at': self.next_run_at.isoformat() if self.next_run_at else None
            },
            
            'statistics': {
                'total_runs': self.total_runs,
                'total_items_scraped': self.total_items_scraped,
                'total_new_items': self.total_new_items
            }
        }
    
    def get_effective_keywords(self):
        """
        获取有效的关键词配置
        
        Returns:
            dict: 关键词配置
        """
        if self.keyword_logic_type == 'advanced':
            return {
                'type': 'advanced',
                'must_have': self.keyword_must_have or [],
                'should_have': self.keyword_should_have or [],
                'must_not_have': self.keyword_must_not_have or []
            }
        else:
            # 简单模式：使用 keywords 字段
            return {
                'type': 'simple',
                'keywords': self.keywords or []
            }
    
    def format_keyword_logic_preview(self):
        """
        格式化关键词逻辑预览（用于前端展示）
        
        Returns:
            str: 逻辑预览字符串
        """
        if self.keyword_logic_type == 'simple':
            if self.keywords:
                return f"包含任一: {', '.join(self.keywords)}"
            return "无关键词限制"
        
        parts = []
        
        if self.keyword_must_have:
            parts.append(f"必须包含: {', '.join(self.keyword_must_have)}")
        
        if self.keyword_should_have:
            parts.append(f"至少包含一个: {', '.join(self.keyword_should_have)}")
        
        if self.keyword_must_not_have:
            parts.append(f"必须不包含: {', '.join(self.keyword_must_not_have)}")
        
        return " AND ".join(parts) if parts else "无关键词限制"
