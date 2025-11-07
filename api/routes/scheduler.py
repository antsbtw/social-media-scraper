"""
调度器 API 路由
"""
from fastapi import APIRouter, BackgroundTasks
from pathlib import Path
import sys
import os

# 添加项目路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from config.config_manager import get_config
from scheduler.scheduler_manager import get_scheduler
from scheduler.scraper_tasks import run_scraper_task

router = APIRouter(prefix="/api/scheduler", tags=["Scheduler"])


@router.get("/status")
async def get_scheduler_status():
    """获取调度器状态"""
    try:
        scheduler = get_scheduler()
        status = scheduler.get_status()
        
        return {
            "success": True,
            **status
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@router.get("/config")
async def get_scheduler_config():
    """获取调度器配置"""
    try:
        config = get_config()
        
        return {
            "success": True,
            "keywords": {
                "reddit": config.get_keywords('reddit'),
                "x": config.get_keywords('x')
            },
            "platforms": {
                "reddit": config.get_platform_config('reddit'),
                "x": config.get_platform_config('x')
            },
            "scheduler": config.get_scheduler_config(),
            "logging": config.get_logging_config()
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@router.post("/start")
async def start_scheduler():
    """启动调度器"""
    try:
        scheduler = get_scheduler()
        scheduler.start()
        
        return {
            "success": True,
            "message": "调度器启动成功"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@router.post("/stop")
async def stop_scheduler():
    """停止调度器"""
    try:
        scheduler = get_scheduler()
        scheduler.stop()
        
        return {
            "success": True,
            "message": "调度器已停止"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }



# 全局任务状态
_task_running = False
_task_result = None
_task_progress = {
    'current_strategy': None,
    'current_keyword': None,
    'total_strategies': 0,
    'completed_strategies': 0,
    'total_target': 0,        # 总目标数量
    'total_scraped': 0,       # 累计已爬取
    'total_new': 0            # 累计新增
}

def _run_task_background():
    """后台执行任务"""
    global _task_running, _task_result, _task_progress
    try:
        _task_running = True
        _task_result = None
        _task_progress = {
            'current_strategy': None,
            'current_keyword': None,
            'total_strategies': 0,
            'completed_strategies': 0,
            'current_scraped': 0,
            'current_new': 0
        }
        
        result = run_scraper_task()
        _task_result = result
    finally:
        _task_running = False
        _task_progress = {
            'current_strategy': None,
            'current_keyword': None,
            'total_strategies': 0,
            'completed_strategies': 0,
            'current_scraped': 0,
            'current_new': 0
        }

@router.post("/run")
async def run_scheduler(background_tasks: BackgroundTasks):
    """立即执行一次爬虫任务（后台执行）"""
    global _task_running
    
    if _task_running:
        return {
            'success': False,
            'message': '任务正在执行中，请稍后再试'
        }
    
    # 添加后台任务
    background_tasks.add_task(_run_task_background)
    
    return {
        'success': True,
        'message': '任务已启动，正在后台执行...',
        'running': True
    }

@router.get("/task-status")
async def get_task_status():
    """获取任务执行状态"""
    global _task_running, _task_result, _task_progress
    
    if _task_running:
        # 构建进度消息
        msg = '任务执行中...'
        if _task_progress['current_strategy']:
            msg = f"正在执行: {_task_progress['current_strategy']}"
            if _task_progress['current_keyword']:
                msg += f" - 关键词: {_task_progress['current_keyword']}"
        
        return {
            'running': True,
            'message': msg,
            'progress': _task_progress
        }
    elif _task_result:
        total = _task_result.get('total_scraped', 0)
        new = _task_result.get('total_new', 0)
        dup = _task_result.get('total_duplicate', 0)
        
        if new > 0:
            msg = f'执行完成！爬取{total}条，新增{new}条'
        elif dup > 0:
            msg = f'执行完成！检查了{dup}条数据，全部已存在'
        else:
            msg = '执行完成！未找到新数据'
        
        return {
            'running': False,
            'completed': True,
            'message': msg,
            'result': _task_result,
            'progress': _task_progress  # 同时返回进度数据
        }
    else:
        return {
            'running': False,
            'message': '无任务执行'
        }


@router.post("/reload")
async def reload_scheduler_config():
    """重新加载配置"""
    try:
        scheduler = get_scheduler()
        scheduler.reload_config()
        
        return {
            "success": True,
            "message": "配置已重新加载"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@router.get("/logs")
async def get_scheduler_logs(lines: int = 50):
    """获取调度器日志"""
    try:
        config = get_config()
        log_file = project_root / config.get('logging.file', 'logs/scheduler.log')
        
        if not log_file.exists():
            return {
                "success": True,
                "logs": ["日志文件不存在"]
            }
        
        # 读取最后 N 行
        with open(log_file, 'r', encoding='utf-8') as f:
            all_lines = f.readlines()
            last_lines = all_lines[-lines:]
            
        return {
            "success": True,
            "logs": [line.rstrip() for line in last_lines]
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "logs": []
        }


@router.post("/config/update")
async def update_config(key: str, value: str):
    """更新配置项"""
    try:
        config = get_config()
        
        # 尝试转换值类型
        if value.lower() in ('true', 'yes'):
            value = True
        elif value.lower() in ('false', 'no'):
            value = False
        elif value.isdigit():
            value = int(value)
        
        success = config.update_config(key, value)
        
        if success:
            return {
                "success": True,
                "message": f"配置已更新: {key} = {value}"
            }
        else:
            return {
                "success": False,
                "error": "配置更新失败"
            }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@router.post("/config/save")
async def save_config(config_data: dict):
    """保存完整配置"""
    try:
        import yaml
        config = get_config()
        
        # 合并新配置到现有配置
        config.config['keywords'] = config_data.get('keywords', {})
        config.config['platforms'] = config_data.get('platforms', {})
        config.config['scheduler'] = config_data.get('scheduler', {})
        
        # 保存到文件
        with open(config.config_path, 'w', encoding='utf-8') as f:
            yaml.dump(config.config, f, allow_unicode=True, default_flow_style=False)
        
        # 重新加载配置
        config.reload()
        
        return {
            "success": True,
            "message": "配置已保存"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@router.get("/debug")
async def debug_scheduler():
    """调试端点：查看调度器真实状态"""
    from scheduler.scheduler_manager import get_scheduler
    
    scheduler = get_scheduler()
    
    debug_info = {
        "scheduler_instance_id": id(scheduler),
        "is_running": scheduler.is_running,
        "scheduler_object": str(scheduler.scheduler),
        "scheduler_is_none": scheduler.scheduler is None,
    }
    
    if scheduler.scheduler:
        debug_info["apscheduler_state"] = scheduler.scheduler.state
        debug_info["apscheduler_running"] = scheduler.scheduler.running
        jobs = scheduler.scheduler.get_jobs()
        debug_info["jobs_count"] = len(jobs)
        debug_info["jobs"] = [
            {
                "id": job.id,
                "name": job.name,
                "next_run": str(job.next_run_time)
            }
            for job in jobs
        ]
    
    return debug_info
