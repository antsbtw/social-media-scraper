"""
策略管理 API 路由 - 优化版
版本: v2.0
更新内容:
1. toggle 接口语义改为"选择/取消选择"
2. 添加批量选择接口
3. 优化执行按钮改名为"测试运行"
"""
from fastapi import APIRouter, HTTPException
import asyncio
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from datetime import datetime, time as dt_time
import sys
import os

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from strategy.strategy_manager import get_strategy_manager
from strategy.time_window_checker import TimeWindowChecker

def _get_strategy_keywords(strategy):
    """
    获取策略的所有搜索关键词（支持简单模式和高级模式）
    
    Returns:
        list: 用于搜索的关键词列表
    """
    if hasattr(strategy, 'keyword_logic_type') and strategy.keyword_logic_type == 'advanced':
        keywords = []
        if hasattr(strategy, 'keyword_must_have') and strategy.keyword_must_have:
            keywords.extend(strategy.keyword_must_have)
        if hasattr(strategy, 'keyword_should_have') and strategy.keyword_should_have:
            keywords.extend(strategy.keyword_should_have)
        return keywords
    
    if hasattr(strategy, 'keywords') and strategy.keywords:
        return strategy.keywords
    
    return []

router = APIRouter(prefix="/api/strategies", tags=["Strategies"])


@router.get("/")
async def get_all_strategies(enabled_only: bool = False):
    """
    获取所有策略
    
    Args:
        enabled_only: 是否只返回被选中的策略（即调度器会执行的）
    """
    try:
        manager = get_strategy_manager()
        strategies = manager.get_all_strategies(enabled_only=enabled_only)
        
        return {
            "success": True,
            "total": len(strategies),
            "strategies": [s.to_dict() for s in strategies]
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@router.get("/selected")
async def get_selected_strategies():
    """
    获取被选中的策略（调度器会执行的策略）
    
    这是一个便捷接口，等同于 get_all_strategies(enabled_only=True)
    """
    try:
        manager = get_strategy_manager()
        strategies = manager.get_all_strategies(enabled_only=True)
        
        return {
            "success": True,
            "total": len(strategies),
            "strategies": [s.to_dict() for s in strategies],
            "message": f"当前有 {len(strategies)} 个策略被选中"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@router.get("/{strategy_id}")
async def get_strategy(strategy_id: int):
    """获取单个策略"""
    try:
        manager = get_strategy_manager()
        strategy = manager.get_strategy(strategy_id)
        
        if not strategy:
            raise HTTPException(status_code=404, detail="策略不存在")
        
        # 添加关键词逻辑预览
        result = strategy.to_dict()
        result['keyword_logic_preview'] = strategy.format_keyword_logic_preview()
        
        return {
            "success": True,
            "strategy": result
        }
    except HTTPException:
        raise
    except Exception as e:
        return {"success": False, "error": str(e)}


@router.post("/")
async def create_strategy(strategy_data: dict):
    """创建新策略"""
    try:
        manager = get_strategy_manager()
        
        # 展开嵌套的配置到顶层字段
        flat_data = {
            'name': strategy_data.get('name'),
            'display_name': strategy_data.get('display_name'),
            'description': strategy_data.get('description'),
            'platform': strategy_data.get('platform'),
            'priority': strategy_data.get('priority', 5),
            'enabled': strategy_data.get('enabled', True),  # ⭐ 默认选中
            'limit_per_run': strategy_data.get('limit_per_run', 20),
        }
        
        # ⭐ 处理关键词逻辑
        if 'keyword_logic' in strategy_data:
            kl = strategy_data['keyword_logic']
            flat_data['keyword_logic_type'] = kl.get('type', 'simple')
            
            if kl.get('type') == 'advanced':
                flat_data['keyword_must_have'] = kl.get('must_have', [])
                flat_data['keyword_should_have'] = kl.get('should_have', [])
                flat_data['keyword_must_not_have'] = kl.get('must_not_have', [])
            else:
                # 简单模式：使用 keywords 字段
                flat_data['keywords'] = strategy_data.get('keywords', [])
        else:
            # 向后兼容：如果没有 keyword_logic，使用 keywords
            flat_data['keywords'] = strategy_data.get('keywords', [])
        
        # 处理时间过滤
        if 'time_filter' in strategy_data:
            tf = strategy_data['time_filter']
            flat_data['time_filter_enabled'] = tf.get('enabled', False)
            flat_data['time_filter_mode'] = tf.get('mode', 'recent')
            flat_data['time_filter_max_age'] = tf.get('max_age')
        
        # 处理调度配置
        if 'schedule' in strategy_data:
            sch = strategy_data['schedule']
            flat_data['schedule_type'] = sch.get('type', 'interval')
            flat_data['schedule_interval'] = sch.get('interval', '2h')
            flat_data['schedule_cron'] = sch.get('cron')
        
        # 处理时间窗口
        if 'time_window' in strategy_data:
            tw = strategy_data['time_window']
            flat_data['time_window_enabled'] = tw.get('enabled', False)
            if tw.get('start_time'):
                flat_data['time_window_start_time'] = datetime.strptime(tw['start_time'], '%H:%M').time()
            if tw.get('end_time'):
                flat_data['time_window_end_time'] = datetime.strptime(tw['end_time'], '%H:%M').time()
            flat_data['time_window_weekdays'] = tw.get('weekdays', [1,2,3,4,5,6,7])
            flat_data['time_window_exclude_dates'] = tw.get('exclude_dates', [])
        
        strategy = manager.create_strategy(flat_data)
        
        return {
            "success": True,
            "message": "策略创建成功",
            "strategy": strategy.to_dict()
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"success": False, "error": str(e)}


@router.put("/{strategy_id}")
async def update_strategy(strategy_id: int, strategy_data: dict):
    """更新策略"""
    try:
        manager = get_strategy_manager()
        
        # 处理嵌套字段（与创建相同）
        flat_data = {}
        
        # 基本字段
        for key in ['name', 'display_name', 'description', 'platform', 'priority', 'enabled', 'limit_per_run']:
            if key in strategy_data:
                flat_data[key] = strategy_data[key]
        
        # 关键词逻辑
        if 'keyword_logic' in strategy_data:
            kl = strategy_data['keyword_logic']
            flat_data['keyword_logic_type'] = kl.get('type', 'simple')
            flat_data['keyword_must_have'] = kl.get('must_have', [])
            flat_data['keyword_should_have'] = kl.get('should_have', [])
            flat_data['keyword_must_not_have'] = kl.get('must_not_have', [])
        
        if 'keywords' in strategy_data:
            flat_data['keywords'] = strategy_data['keywords']
        
        # 时间窗口
        if 'time_window' in strategy_data and strategy_data['time_window']:
            tw = strategy_data['time_window']
            if tw.get('start_time'):
                flat_data['time_window_start_time'] = datetime.strptime(tw['start_time'], '%H:%M').time()
            if tw.get('end_time'):
                flat_data['time_window_end_time'] = datetime.strptime(tw['end_time'], '%H:%M').time()
            flat_data['time_window_enabled'] = tw.get('enabled', False)
            flat_data['time_window_timezone'] = tw.get('timezone', 'Asia/Shanghai')
            flat_data['time_window_weekdays'] = tw.get('weekdays', [1,2,3,4,5,6,7])
            flat_data['time_window_exclude_dates'] = tw.get('exclude_dates', [])
            flat_data['time_window_config'] = tw.get('config')
        
        # 时间过滤
        if 'time_filter' in strategy_data:
            tf = strategy_data['time_filter']
            flat_data['time_filter_enabled'] = tf.get('enabled', False)
            flat_data['time_filter_mode'] = tf.get('mode', 'recent')
            flat_data['time_filter_max_age'] = tf.get('max_age')
        
        # 调度配置
        if 'schedule' in strategy_data:
            sch = strategy_data['schedule']
            flat_data['schedule_type'] = sch.get('type', 'interval')
            flat_data['schedule_interval'] = sch.get('interval', '2h')
            flat_data['schedule_cron'] = sch.get('cron')
        
        strategy = manager.update_strategy(strategy_id, flat_data)
        
        return {
            "success": True,
            "message": "策略更新成功",
            "strategy": strategy.to_dict()
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"success": False, "error": str(e)}


@router.delete("/{strategy_id}")
async def delete_strategy(strategy_id: int):
    """删除策略"""
    try:
        manager = get_strategy_manager()
        manager.delete_strategy(strategy_id)
        
        return {
            "success": True,
            "message": "策略删除成功"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# ⭐ 优化：toggle 接口语义改为"选择/取消选择"
@router.post("/{strategy_id}/toggle")
async def toggle_strategy_selection(strategy_id: int):
    """
    切换策略选择状态
    
    选中 = 调度器会执行此策略
    未选中 = 调度器跳过此策略
    
    前端展示为 Checkbox 复选框
    """
    try:
        manager = get_strategy_manager()
        strategy = manager.toggle_strategy(strategy_id)
        
        status = "选中（调度器会执行）" if strategy.enabled else "未选中（调度器跳过）"
        
        return {
            "success": True,
            "message": f"策略已{status}",
            "strategy": strategy.to_dict(),
            "selected": strategy.enabled
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# ⭐ 新增：批量选择接口
@router.post("/batch/select")
async def batch_select_strategies(strategy_ids: list[int], selected: bool = True):
    """
    批量选择/取消选择策略
    
    Args:
        strategy_ids: 策略ID列表
        selected: True=选中, False=取消选中
    """
    try:
        manager = get_strategy_manager()
        updated_count = 0
        
        for strategy_id in strategy_ids:
            try:
                strategy = manager.get_strategy(strategy_id)
                if strategy:
                    strategy.enabled = selected
                    updated_count += 1
            except Exception as e:
                print(f"更新策略 {strategy_id} 失败: {e}")
                continue
        
        manager.session.commit()
        
        action = "选中" if selected else "取消选中"
        return {
            "success": True,
            "message": f"已{action} {updated_count} 个策略",
            "updated_count": updated_count
        }
    except Exception as e:
        manager.session.rollback()
        return {"success": False, "error": str(e)}


@router.post("/batch/select-all")
async def select_all_strategies():
    """选中所有策略"""
    try:
        manager = get_strategy_manager()
        strategies = manager.get_all_strategies()
        
        for strategy in strategies:
            strategy.enabled = True
        
        manager.session.commit()
        
        return {
            "success": True,
            "message": f"已选中所有 {len(strategies)} 个策略",
            "count": len(strategies)
        }
    except Exception as e:
        manager.session.rollback()
        return {"success": False, "error": str(e)}


@router.post("/batch/unselect-all")
async def unselect_all_strategies():
    """取消选中所有策略"""
    try:
        manager = get_strategy_manager()
        strategies = manager.get_all_strategies()
        
        for strategy in strategies:
            strategy.enabled = False
        
        manager.session.commit()
        
        return {
            "success": True,
            "message": f"已取消选中所有 {len(strategies)} 个策略",
            "count": len(strategies)
        }
    except Exception as e:
        manager.session.rollback()
        return {"success": False, "error": str(e)}


@router.get("/{strategy_id}/check-window")
async def check_time_window(strategy_id: int):
    """检查策略时间窗口状态"""
    try:
        manager = get_strategy_manager()
        strategy = manager.get_strategy(strategy_id)
        
        if not strategy:
            raise HTTPException(status_code=404, detail="策略不存在")
        
        checker = TimeWindowChecker(strategy)
        in_window = checker.is_in_window()
        window_info = checker.format_window_info()
        
        return {
            "success": True,
            "in_window": in_window,
            "window_info": window_info,
            "enabled": strategy.time_window_enabled
        }
    except HTTPException:
        raise
    except Exception as e:
        return {"success": False, "error": str(e)}


@router.get("/executable/now")
async def get_executable_strategies():
    """获取当前可执行的策略（已选中 + 满足时间窗口等条件）"""
    try:
        manager = get_strategy_manager()
        strategies = manager.get_executable_strategies()
        
        return {
            "success": True,
            "total": len(strategies),
            "strategies": [s.to_dict() for s in strategies]
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@router.post("/export")
async def export_strategies(filename: str = "strategies_export.yaml"):
    """导出策略到YAML"""
    try:
        manager = get_strategy_manager()
        filepath = f"/tmp/{filename}"
        manager.export_to_yaml(filepath)
        
        return {
            "success": True,
            "message": f"策略已导出到 {filepath}",
            "filepath": filepath
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@router.post("/import")
async def import_strategies(filepath: str):
    """从YAML导入策略"""
    try:
        manager = get_strategy_manager()
        count = manager.import_from_yaml(filepath)
        
        return {
            "success": True,
            "message": f"成功导入 {count} 个策略",
            "count": count
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def _run_scraper_sync(strategy):
    """在线程中运行同步爬虫"""
    total_scraped = 0
    total_new = 0

    keywords = _get_strategy_keywords(strategy)  # ← 新增这行
    
    if strategy.platform == 'x':
        from scrapers.x_scraper import XScraper
        for keyword in strategy.keywords:
            scraper = XScraper(search_keyword=keyword, headless=True)
            scraped, new, dup = scraper.scrape(limit=strategy.limit_per_run)
            total_scraped += scraped
            total_new += new
            
    elif strategy.platform == 'reddit':
        from scrapers.reddit_scraper_v3 import RedditScraperV3
        for keyword in keywords:

            scraper = RedditScraperV3(
                search_keyword=keyword, 
                headless=True,
                fetch_content=True
            )
            scraped, new, dup = scraper.scrape(limit=strategy.limit_per_run)
            total_scraped += scraped
            total_new += new
    
    return total_scraped, total_new


# ⭐ 优化：执行接口改名为"测试运行"
@router.post("/{strategy_id}/test-run")
async def test_run_strategy(strategy_id: int):
    """
    测试运行单个策略（立即执行一次）
    
    用途：
    - 测试新创建的策略是否配置正确
    - 调试策略的关键词匹配逻辑
    - 紧急情况下立即爬取数据
    
    注意：此操作不影响调度器，即使策略未被选中也可以测试运行
    """
    try:
        manager = get_strategy_manager()
        strategy = manager.get_strategy(strategy_id)
        
        if not strategy:
            raise HTTPException(status_code=404, detail="策略不存在")
        
        # ⭐ 注意：测试运行不检查 enabled 状态
        # 即使策略未被选中，也允许测试运行
        
        # 在线程池中运行同步爬虫（避免 Playwright 异步冲突）
        loop = asyncio.get_event_loop()
        executor = ThreadPoolExecutor(max_workers=1)
        total_scraped, total_new = await loop.run_in_executor(
            executor, _run_scraper_sync, strategy
        )
        
        # 更新策略统计
        manager.update_strategy_stats(strategy_id, total_scraped, total_new)
        manager.update_last_run(strategy_id, datetime.now())
        
        return {
            "success": True,
            "message": "测试运行完成",
            "result": {
                "strategy_id": strategy_id,
                "strategy_name": strategy.display_name or strategy.name,
                "items_scraped": total_scraped,
                "new_items": total_new,
                "is_selected": strategy.enabled,
                "note": "这是测试运行，不影响调度器"
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"success": False, "error": str(e)}


# ⭐ 保留旧接口以向后兼容
@router.post("/{strategy_id}/execute")
async def execute_strategy(strategy_id: int):
    """
    执行策略（旧接口，向后兼容）
    
    推荐使用 /test-run 接口
    """
    return await test_run_strategy(strategy_id)


@router.get("/statistics/summary")
async def get_statistics_summary():
    """获取策略统计摘要"""
    try:
        manager = get_strategy_manager()
        strategies = manager.get_all_strategies()
        
        total = len(strategies)
        selected = len([s for s in strategies if s.enabled])
        unselected = total - selected
        total_runs = sum(s.total_runs for s in strategies)
        total_items = sum(s.total_items_scraped for s in strategies)
        
        # 按平台分组
        by_platform = {}
        for s in strategies:
            platform = s.platform
            if platform not in by_platform:
                by_platform[platform] = {'total': 0, 'selected': 0}
            by_platform[platform]['total'] += 1
            if s.enabled:
                by_platform[platform]['selected'] += 1
        
        return {
            "success": True,
            "summary": {
                "total_strategies": total,
                "selected": selected,  # ⭐ 改名
                "unselected": unselected,  # ⭐ 改名
                "total_runs": total_runs,
                "total_items_scraped": total_items,
                "by_platform": by_platform
            }
        }
    except Exception as e:
        return {"success": False, "error": str(e)}