"""
时间窗口检查器 - 判断策略是否应该在当前时间执行
"""
from datetime import datetime, time
import pytz


class TimeWindowChecker:
    """时间窗口检查器"""
    
    def __init__(self, strategy):
        """
        初始化
        
        Args:
            strategy: ScrapingStrategy 对象
        """
        self.strategy = strategy
        self.timezone = pytz.timezone(strategy.time_window_timezone or 'Asia/Shanghai')
    
    def is_in_window(self):
        """
        检查当前时间是否在时间窗口内
        
        Returns:
            bool: True表示在窗口内，False表示不在
        """
        # 如果未启用时间窗口，始终返回True
        if not self.strategy.time_window_enabled:
            return True
        
        now = datetime.now(self.timezone)
        
        # 1. 检查星期
        if not self._check_weekday(now):
            return False
        
        # 2. 检查排除日期
        if self._check_excluded_date(now):
            return False
        
        # 3. 检查时间段
        if not self._check_time_range(now):
            return False
        
        return True
    
    def _check_weekday(self, now):
        """
        检查星期是否允许
        
        Args:
            now: datetime对象
            
        Returns:
            bool: True表示允许，False表示不允许
        """
        if not self.strategy.time_window_weekdays:
            return True
        
        # Python: Monday=0, Sunday=6
        # 我们的配置: Monday=1, Sunday=7
        weekday = now.weekday() + 1
        return weekday in self.strategy.time_window_weekdays
    
    def _check_excluded_date(self, now):
        """
        检查是否在排除日期中
        
        Args:
            now: datetime对象
            
        Returns:
            bool: True表示被排除，False表示不排除
        """
        if not self.strategy.time_window_exclude_dates:
            return False
        
        today_str = now.strftime('%Y-%m-%d')
        return today_str in self.strategy.time_window_exclude_dates
    
    def _check_time_range(self, now):
        """
        检查时间段
        
        Args:
            now: datetime对象
            
        Returns:
            bool: True表示在时间段内，False表示不在
        """
        current_time = now.time()
        
        # 简单时间段配置
        if self.strategy.time_window_start_time and self.strategy.time_window_end_time:
            start = self.strategy.time_window_start_time
            end = self.strategy.time_window_end_time
            
            return self._is_time_in_range(current_time, start, end)
        
        # 多时间段配置（从JSON读取）
        if self.strategy.time_window_config and 'time_ranges' in self.strategy.time_window_config:
            for range_config in self.strategy.time_window_config['time_ranges']:
                start_str = range_config['start']
                end_str = range_config['end']
                
                start = datetime.strptime(start_str, '%H:%M').time()
                end = datetime.strptime(end_str, '%H:%M').time()
                
                if self._is_time_in_range(current_time, start, end):
                    return True
            
            return False
        
        # 未配置时间段，默认允许
        return True
    
    def _is_time_in_range(self, current, start, end):
        """
        判断时间是否在范围内
        
        Args:
            current: time对象，当前时间
            start: time对象，开始时间
            end: time对象，结束时间
            
        Returns:
            bool: True表示在范围内
        """
        # 处理跨午夜的情况（如 22:00 - 02:00）
        if end < start:
            # 跨午夜：当前时间 >= 开始 或 当前时间 <= 结束
            return current >= start or current <= end
        else:
            # 正常：开始 <= 当前时间 <= 结束
            return start <= current <= end
    
    def get_next_window_time(self):
        """
        获取下一个时间窗口的开始时间
        
        Returns:
            datetime: 下一个窗口开始时间
        """
        # TODO: 实现获取下一个窗口时间的逻辑
        # 用于调度器计算 next_run_at
        pass
    
    def format_window_info(self):
        """
        格式化时间窗口信息（用于显示）
        
        Returns:
            str: 时间窗口描述
        """
        if not self.strategy.time_window_enabled:
            return "全天候执行"
        
        parts = []
        
        # 时间段
        if self.strategy.time_window_start_time and self.strategy.time_window_end_time:
            start = self.strategy.time_window_start_time.strftime('%H:%M')
            end = self.strategy.time_window_end_time.strftime('%H:%M')
            parts.append(f"{start}-{end}")
        
        # 星期
        if self.strategy.time_window_weekdays:
            weekday_names = {
                1: '周一', 2: '周二', 3: '周三', 4: '周四',
                5: '周五', 6: '周六', 7: '周日'
            }
            days = [weekday_names[d] for d in sorted(self.strategy.time_window_weekdays)]
            if len(days) == 7:
                parts.append("每天")
            elif days == ['周一', '周二', '周三', '周四', '周五']:
                parts.append("工作日")
            else:
                parts.append("、".join(days))
        
        # 排除日期
        if self.strategy.time_window_exclude_dates:
            parts.append(f"排除{len(self.strategy.time_window_exclude_dates)}个日期")
        
        return " | ".join(parts) if parts else "已配置"