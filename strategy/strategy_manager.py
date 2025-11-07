"""
策略管理器 - 负责策略的CRUD和执行调度
版本: v2.0 优化版
"""
import sys
import os
from datetime import datetime, timedelta
from queue import PriorityQueue
import logging

# 添加项目路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.models import SessionLocal
from strategy.strategy_model import ScrapingStrategy
from strategy.time_window_checker import TimeWindowChecker

logger = logging.getLogger(__name__)


class StrategyManager:
    """策略管理器"""
    
    def __init__(self):
        self.session = SessionLocal()
        self.execution_queue = PriorityQueue()
    
    def create_strategy(self, strategy_data):
        """
        创建新策略
        
        Args:
            strategy_data: 策略数据字典
            
        Returns:
            ScrapingStrategy: 创建的策略对象
        """
        try:
            strategy = ScrapingStrategy(**strategy_data)
            self.session.add(strategy)
            self.session.commit()
            logger.info(f"创建策略成功: {strategy.name}")
            return strategy
        except Exception as e:
            self.session.rollback()
            logger.error(f"创建策略失败: {e}")
            raise
    
    def get_strategy(self, strategy_id):
        """
        获取单个策略
        
        Args:
            strategy_id: 策略ID
            
        Returns:
            ScrapingStrategy: 策略对象
        """
        return self.session.query(ScrapingStrategy).filter_by(id=strategy_id).first()
    
    def get_strategy_by_name(self, name):
        """
        根据名称获取策略
        
        Args:
            name: 策略名称
            
        Returns:
            ScrapingStrategy: 策略对象
        """
        return self.session.query(ScrapingStrategy).filter_by(name=name).first()
    
    def get_all_strategies(self, enabled_only=False):
        """
        获取所有策略
        
        Args:
            enabled_only: 是否只返回启用的策略
            
        Returns:
            list: 策略列表
        """
        query = self.session.query(ScrapingStrategy)
        if enabled_only:
            query = query.filter_by(enabled=True)
        return query.order_by(ScrapingStrategy.priority).all()
    
    def update_strategy(self, strategy_id, update_data):
        """
        更新策略
        
        Args:
            strategy_id: 策略ID
            update_data: 更新数据字典
            
        Returns:
            ScrapingStrategy: 更新后的策略对象
        """
        try:
            strategy = self.get_strategy(strategy_id)
            if not strategy:
                raise ValueError(f"策略不存在: {strategy_id}")
            
            for key, value in update_data.items():
                if hasattr(strategy, key):
                    setattr(strategy, key, value)
            
            strategy.updated_at = datetime.now()
            self.session.commit()
            logger.info(f"更新策略成功: {strategy.name}")
            return strategy
        except Exception as e:
            self.session.rollback()
            logger.error(f"更新策略失败: {e}")
            raise
    
    def delete_strategy(self, strategy_id):
        """
        删除策略
        
        Args:
            strategy_id: 策略ID
            
        Returns:
            bool: 是否成功
        """
        try:
            strategy = self.get_strategy(strategy_id)
            if not strategy:
                raise ValueError(f"策略不存在: {strategy_id}")
            
            self.session.delete(strategy)
            self.session.commit()
            logger.info(f"删除策略成功: {strategy.name}")
            return True
        except Exception as e:
            self.session.rollback()
            logger.error(f"删除策略失败: {e}")
            raise
    
    def toggle_strategy(self, strategy_id):
        """
        切换策略启用状态
        
        Args:
            strategy_id: 策略ID
            
        Returns:
            ScrapingStrategy: 更新后的策略对象
        """
        strategy = self.get_strategy(strategy_id)
        if not strategy:
            raise ValueError(f"策略不存在: {strategy_id}")
        
        strategy.enabled = not strategy.enabled
        strategy.updated_at = datetime.now()
        self.session.commit()
        
        status = "启用" if strategy.enabled else "禁用"
        logger.info(f"策略 {strategy.name} 已{status}")
        return strategy
    
    def should_execute_strategy(self, strategy):
        """
        判断策略是否应该执行
        
        Args:
            strategy: ScrapingStrategy对象
            
        Returns:
            bool: 是否应该执行
        """
        # 1. 检查是否启用
        if not strategy.enabled:
            return False
        
        # 2. 检查时间窗口
        checker = TimeWindowChecker(strategy)
        if not checker.is_in_window():
            logger.debug(f"策略 {strategy.name} 不在时间窗口内")
            return False
        
        # 3. 检查执行间隔
        if strategy.last_run_at:
            interval = self._parse_interval(strategy.schedule_interval)
            elapsed = datetime.now() - strategy.last_run_at
            if elapsed < interval:
                return False
        
        return True
    
    def get_executable_strategies(self):
        """
        获取当前可执行的策略
        
        Returns:
            list: 可执行的策略列表（按优先级排序）
        """
        all_strategies = self.get_all_strategies(enabled_only=True)
        executable = []
        
        for strategy in all_strategies:
            if self.should_execute_strategy(strategy):
                executable.append(strategy)
        
        # 按优先级排序（优先级数字越小越高）
        executable.sort(key=lambda s: s.priority)
        return executable
    
    def merge_strategies_by_platform(self, strategies):
        """
        按平台合并策略
        
        Args:
            strategies: 策略列表
            
        Returns:
            dict: 平台为key，合并后的策略配置为value
        """
        merged = {}
        
        for strategy in strategies:
            platform = strategy.platform
            
            if platform not in merged:
                merged[platform] = {
                    'keywords': [],
                    'time_range': None,
                    'limit': 0,
                    'priority': 10,
                    'strategies': []
                }
            
            # 合并关键词（去重）
            if strategy.keyword_logic_type == 'simple':
                merged[platform]['keywords'].extend(strategy.keywords or [])
            else:
                # 高级逻辑：保留每个策略的独立配置
                pass
            
            # 累加爬取数量
            merged[platform]['limit'] += strategy.limit_per_run
            
            # 取最高优先级
            merged[platform]['priority'] = min(merged[platform]['priority'], strategy.priority)
            
            # 记录原始策略
            merged[platform]['strategies'].append(strategy)
        
        # 去重关键词
        for platform in merged:
            merged[platform]['keywords'] = list(set(merged[platform]['keywords']))
        
        return merged
    
    def update_strategy_stats(self, strategy_id, items_scraped, new_items):
        """
        更新策略统计信息
        
        Args:
            strategy_id: 策略ID
            items_scraped: 爬取的总条目数
            new_items: 新增条目数
        """
        try:
            strategy = self.get_strategy(strategy_id)
            if strategy:
                strategy.total_runs += 1
                strategy.total_items_scraped += items_scraped
                strategy.total_new_items += new_items
                strategy.last_run_at = datetime.now()
                
                # 计算下次执行时间
                interval = self._parse_interval(strategy.schedule_interval)
                strategy.next_run_at = datetime.now() + interval
                
                self.session.commit()
                logger.info(f"✅ 更新策略统计: {strategy.name} - 爬取{items_scraped}条，新增{new_items}条")
        except Exception as e:
            self.session.rollback()
            logger.error(f"❌ 更新策略统计失败: {e}")
    
    def update_last_run(self, strategy_id, run_time):
        """
        更新最后执行时间
        
        Args:
            strategy_id: 策略ID
            run_time: 执行时间
        """
        try:
            strategy = self.get_strategy(strategy_id)
            if strategy:
                strategy.last_run_at = run_time
                self.session.commit()
                logger.info(f"✅ 更新策略 {strategy_id} 执行时间")
        except Exception as e:
            self.session.rollback()
            logger.error(f"❌ 更新执行时间失败: {e}")
    
    def _parse_interval(self, interval_str):
        """
        解析间隔字符串为timedelta
        
        Args:
            interval_str: 间隔字符串，如 "10m", "1h", "2h"
            
        Returns:
            timedelta: 时间间隔
        """
        if not interval_str:
            return timedelta(hours=2)
        
        unit = interval_str[-1]
        value = int(interval_str[:-1])
        
        if unit == 'm':
            return timedelta(minutes=value)
        elif unit == 'h':
            return timedelta(hours=value)
        elif unit == 'd':
            return timedelta(days=value)
        else:
            return timedelta(hours=2)
    
    def export_to_yaml(self, filename):
        """
        导出策略到YAML文件
        
        Args:
            filename: 文件名
        """
        import yaml
        
        strategies = self.get_all_strategies()
        data = {
            'strategies': [s.to_dict() for s in strategies]
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, allow_unicode=True, default_flow_style=False)
        
        logger.info(f"导出{len(strategies)}个策略到 {filename}")
    
    def import_from_yaml(self, filename):
        """
        从YAML文件导入策略
        
        Args:
            filename: 文件名
            
        Returns:
            int: 导入的策略数量
        """
        import yaml
        
        with open(filename, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        
        count = 0
        for strategy_data in data.get('strategies', []):
            try:
                # 移除ID和统计字段
                strategy_data.pop('id', None)
                strategy_data.pop('metadata', None)
                strategy_data.pop('statistics', None)
                
                # 检查是否已存在
                existing = self.get_strategy_by_name(strategy_data['name'])
                if existing:
                    logger.warning(f"策略已存在，跳过: {strategy_data['name']}")
                    continue
                
                self.create_strategy(strategy_data)
                count += 1
            except Exception as e:
                logger.error(f"导入策略失败: {e}")
        
        logger.info(f"成功导入{count}个策略")
        return count
    
    def __del__(self):
        """析构函数"""
        if hasattr(self, 'session'):
            self.session.close()


# 单例模式
_strategy_manager = None

def get_strategy_manager():
    """获取策略管理器实例"""
    global _strategy_manager
    if _strategy_manager is None:
        _strategy_manager = StrategyManager()
    return _strategy_manager