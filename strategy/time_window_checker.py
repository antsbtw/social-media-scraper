"""
时间窗口检查器 - 判断策略是否应该在当前时间执行
"""
from datetime import datetime, time
import pytz


class TimeWindowChecker:
    """时间窗口检查器"""
    
    def __init__(self, strategy):
        self.strategy = strategy
        self.timezone = pytz.timezone(strategy.time_window_timezone or 'Asia/Shanghai')
    
    def is_in_window(self):
        """检查当前时间是否在时间窗口内"""
        if not self.strategy.time_window_enabled:
            return True
        
        now = datetime.now(self.timezone)
        
        if not self._check_weekday(now):
            return False
        
        if self._check_excluded_date(now):
            return False
        
        if not self._check_time_range(now):
            return False
        
        return True
    
    def _check_weekday(self, now):
        if not self.strategy.time_window_weekdays:
            return True
        weekday = now.weekday() + 1
        return weekday in self.strategy.time_window_weekdays
    
    def _check_excluded_date(self, now):
        if not self.strategy.time_window_exclude_dates:
            return False
        today_str = now.strftime('%Y-%m-%d')
        return today_str in self.strategy.time_window_exclude_dates
    
    def _check_time_range(self, now):
        current_time = now.time()
        
        if self.strategy.time_window_start_time and self.strategy.time_window_end_time:
            start = self.strategy.time_window_start_time
            end = self.strategy.time_window_end_time
            return self._is_time_in_range(current_time, start, end)
        
        if self.strategy.time_window_config and 'time_ranges' in self.strategy.time_window_config:
            for range_config in self.strategy.time_window_config['time_ranges']:
                start = datetime.strptime(range_config['start'], '%H:%M').time()
                end = datetime.strptime(range_config['end'], '%H:%M').time()
                if self._is_time_in_range(current_time, start, end):
                    return True
            return False
        
        return True
    
    def _is_time_in_range(self, current, start, end):
        if end < start:
            return current >= start or current <= end
        else:
            return start <= current <= end
    
    def format_window_info(self):
        if not self.strategy.time_window_enabled:
            return "全天候执行"
        
        parts = []
        
        if self.strategy.time_window_start_time and self.strategy.time_window_end_time:
            start = self.strategy.time_window_start_time.strftime('%H:%M')
            end = self.strategy.time_window_end_time.strftime('%H:%M')
            parts.append(f"{start}-{end}")
        
        if self.strategy.time_window_weekdays:
            weekday_names = {1: '周一', 2: '周二', 3: '周三', 4: '周四', 5: '周五', 6: '周六', 7: '周日'}
            days = [weekday_names[d] for d in sorted(self.strategy.time_window_weekdays)]
            if len(days) == 7:
                parts.append("每天")
            elif days == ['周一', '周二', '周三', '周四', '周五']:
                parts.append("工作日")
            else:
                parts.append("、".join(days))
        
        return " | ".join(parts) if parts else "已配置"
