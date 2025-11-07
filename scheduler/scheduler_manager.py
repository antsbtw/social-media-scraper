"""
调度器管理器 - 使用 APScheduler 管理定时任务
"""
import sys
import os
from concurrent.futures import ThreadPoolExecutor
import logging
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger
from apscheduler.events import EVENT_JOB_EXECUTED, EVENT_JOB_ERROR
import atexit

# 添加项目路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from config.config_manager import get_config
from scheduler.scraper_tasks import run_scraper_task

logger = logging.getLogger(__name__)


class SchedulerManager:
    """调度器管理器"""
    
    def __init__(self):
        self.config = get_config()
        self.scheduler = None
        self.job_id = 'scraper_job'
        self.is_running = False
        
        # 任务统计
        self.stats = {
            'total_executions': 0,
            'successful_executions': 0,
            'failed_executions': 0,
            'last_execution_time': None,
            'next_execution_time': None
        }
    
    def _create_scheduler(self):
        """创建调度器实例"""
        if self.scheduler is None:
            self.scheduler = BackgroundScheduler(
                timezone='Asia/Shanghai',  # 设置时区
                job_defaults={
                    'coalesce': True,  # 合并错过的任务
                    'max_instances': 1  # 同时只运行一个实例
                }
            )
            
            # 添加事件监听器
            self.scheduler.add_listener(
                self._job_executed_listener,
                EVENT_JOB_EXECUTED | EVENT_JOB_ERROR
            )
    
    def _job_executed_listener(self, event):
        """任务执行监听器"""
        self.stats['total_executions'] += 1
        self.stats['last_execution_time'] = datetime.now()
        
        if event.exception:
            self.stats['failed_executions'] += 1
            logger.error(f"❌ 任务执行失败: {event.exception}")
        else:
            self.stats['successful_executions'] += 1
            logger.info(f"✅ 任务执行成功")
        
        # 更新下次执行时间
        job = self.scheduler.get_job(self.job_id)
        if job:
            self.stats['next_execution_time'] = job.next_run_time
    
    def start(self):
        """启动调度器"""
        if self.is_running:
            logger.warning("⚠️  调度器已在运行中")
            return
        
        # 重新加载配置
        self.config.reload()
        
        # 检查是否启用调度器
        if not self.config.is_scheduler_enabled():
            logger.warning("⚠️  调度器未启用，请在配置文件中设置 scheduler.enabled = true")
            return
        
        # 创建调度器
        self._create_scheduler()
        
        # 获取调度配置
        scheduler_config = self.config.get_scheduler_config()
        
        # 确定触发器类型
        trigger = self._create_trigger(scheduler_config)
        if trigger is None:
            logger.error("❌ 无法创建触发器，调度器启动失败")
            return
        
        # 添加任务
        self.scheduler.add_job(
            func=run_scraper_task,
            trigger=trigger,
            id=self.job_id,
            name='Social Media Scraper Task',
            replace_existing=True
        )
        
        # 启动调度器
        self.scheduler.start()
        self.is_running = True
        
        # 获取下次执行时间
        job = self.scheduler.get_job(self.job_id)
        if job:
            self.stats['next_execution_time'] = job.next_run_time
            logger.info(f"⏰ 下次执行时间: {job.next_run_time}")
        
        logger.info("✅ 调度器启动成功")
        
        # 注册退出处理
        atexit.register(lambda: self.stop())
        
        # 首次启动延迟
        start_delay = scheduler_config.get('start_delay', 10)
        if start_delay > 0:
            logger.info(f"⏱️  首次执行将在 {start_delay} 秒后开始")
    
    def _create_trigger(self, scheduler_config):
        """
        根据配置创建触发器
        
        Args:
            scheduler_config: 调度器配置
        
        Returns:
            Trigger 对象
        """
        # 优先使用 cron 表达式
        cron_expr = scheduler_config.get('cron')
        if cron_expr:
            try:
                trigger = CronTrigger.from_crontab(cron_expr)
                logger.info(f"📅 使用 Cron 触发器: {cron_expr}")
                return trigger
            except Exception as e:
                logger.error(f"❌ Cron 表达式无效: {cron_expr}, 错误: {e}")
        
        # 使用间隔触发器
        interval_config = scheduler_config.get('interval', {})
        hours = interval_config.get('hours', 0)
        minutes = interval_config.get('minutes', 0)
        
        if hours == 0 and minutes == 0:
            logger.error("❌ 未配置有效的执行频率")
            return None
        
        trigger = IntervalTrigger(hours=hours, minutes=minutes)
        logger.info(f"⏰ 使用间隔触发器: 每 {hours} 小时 {minutes} 分钟执行一次")
        return trigger
    
    def stop(self):
        """停止调度器"""
        if not self.is_running:
            logger.warning("⚠️  调度器未运行")
            return
        
        if self.scheduler:
            self.scheduler.shutdown(wait=False)
            self.is_running = False
            logger.info("✅ 调度器已停止")
    
    def pause(self):
        """暂停调度器"""
        if not self.is_running:
            logger.warning("⚠️  调度器未运行")
            return
        
        if self.scheduler:
            self.scheduler.pause()
            logger.info("⏸️  调度器已暂停")
    
    def resume(self):
        """恢复调度器"""
        if not self.is_running:
            logger.warning("⚠️  调度器未运行")
            return
        
        if self.scheduler:
            self.scheduler.resume()
            logger.info("▶️  调度器已恢复")
    
    def run_now(self):
        """立即执行一次任务（在单独线程中执行，避免阻塞）"""
        logger.info("🚀 手动触发任务执行...")
        try:
            # 在单独的线程中执行，避免 Playwright 同步API 与 asyncio 冲突
            with ThreadPoolExecutor(max_workers=1) as executor:
                future = executor.submit(run_scraper_task)
                result = future.result(timeout=300)  # 5分钟超时
            logger.info("✅ 手动任务执行完成")
            return result
        except Exception as e:
            logger.error(f"❌ 手动任务执行失败: {e}", exc_info=True)
            raise
    
    def get_status(self):
        """获取调度器状态"""
        status = {
            'is_running': self.is_running,
            'stats': self.stats.copy()
        }
        
        if self.scheduler and self.is_running:
            job = self.scheduler.get_job(self.job_id)
            if job:
                status['job_info'] = {
                    'id': job.id,
                    'name': job.name,
                    'next_run_time': job.next_run_time,
                    'trigger': str(job.trigger)
                }
        
        return status
    
    def reload_config(self):
        """重新加载配置并重启调度器"""
        logger.info("🔄 重新加载配置...")
        was_running = self.is_running
        
        if was_running:
            self.stop()
        
        self.config.reload()
        
        if was_running and self.config.is_scheduler_enabled():
            self.start()
        
        logger.info("✅ 配置重新加载完成")


# 全局调度器实例
_scheduler_instance = None


def get_scheduler() -> SchedulerManager:
    """获取全局调度器实例（单例）"""
    global _scheduler_instance
    if _scheduler_instance is None:
        _scheduler_instance = SchedulerManager()
    return _scheduler_instance


if __name__ == "__main__":
    # 配置日志
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("\n🧪 测试调度器管理器...")
    
    scheduler = get_scheduler()
    
    # 启动调度器
    scheduler.start()
    
    # 查看状态
    status = scheduler.get_status()
    print(f"\n📊 调度器状态:")
    print(f"运行中: {status['is_running']}")
    if 'job_info' in status:
        print(f"下次执行: {status['job_info']['next_run_time']}")
        print(f"触发器: {status['job_info']['trigger']}")
    
    # 保持运行
    try:
        print("\n⏳ 调度器运行中... 按 Ctrl+C 停止")
        import time
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        print("\n\n🛑 停止调度器...")
        scheduler.stop()
        