#!/usr/bin/env python3
"""
爬虫管理命令行工具
"""
import sys
import os
import argparse
import logging
from pathlib import Path
import time
from datetime import datetime

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from config.config_manager import get_config
from scheduler.scheduler_manager import get_scheduler
from scheduler.scraper_tasks import ScraperTask


def setup_logging(verbose=False):
    """设置日志"""
    config = get_config()
    log_config = config.get_logging_config()
    
    level = logging.DEBUG if verbose else getattr(logging, log_config.get('level', 'INFO'))
    
    # 创建日志目录
    log_file = log_config.get('file', 'logs/scheduler.log')
    log_path = project_root / log_file
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # 配置日志格式
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    handlers = []
    
    # 文件处理器
    from logging.handlers import RotatingFileHandler
    file_handler = RotatingFileHandler(
        log_path,
        maxBytes=log_config.get('max_size', 10) * 1024 * 1024,  # MB to bytes
        backupCount=log_config.get('backup_count', 5)
    )
    file_handler.setFormatter(logging.Formatter(log_format))
    handlers.append(file_handler)
    
    # 控制台处理器
    if log_config.get('console', True):
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(logging.Formatter(log_format))
        handlers.append(console_handler)
    
    # 配置根日志记录器
    logging.basicConfig(
        level=level,
        format=log_format,
        handlers=handlers
    )


def cmd_start(args):
    """启动调度器"""
    print("🚀 启动爬虫调度器...\n")
    
    scheduler = get_scheduler()
    scheduler.start()
    
    status = scheduler.get_status()
    if status['is_running']:
        print("✅ 调度器启动成功！")
        if 'job_info' in status:
            print(f"⏰ 下次执行时间: {status['job_info']['next_run_time']}")
            print(f"📅 执行规则: {status['job_info']['trigger']}")
        
        if args.daemon:
            print("\n📍 调度器在后台运行中...")
            print("💡 使用 'python manage.py status' 查看状态")
            print("💡 使用 'python manage.py stop' 停止调度器")
            
            # 后台运行模式
            try:
                while True:
                    time.sleep(60)
            except KeyboardInterrupt:
                print("\n\n🛑 停止调度器...")
                scheduler.stop()
        else:
            print("\n💡 调度器已启动，但将在脚本退出后停止")
            print("💡 使用 --daemon 参数以后台模式运行")
    else:
        print("❌ 调度器启动失败")
        sys.exit(1)


def cmd_stop(args):
    """停止调度器"""
    print("🛑 停止调度器...")
    
    scheduler = get_scheduler()
    scheduler.stop()
    
    print("✅ 调度器已停止")


def cmd_status(args):
    """查看调度器状态"""
    scheduler = get_scheduler()
    status = scheduler.get_status()
    
    print("\n" + "=" * 60)
    print("📊 调度器状态")
    print("=" * 60)
    
    print(f"\n🔧 运行状态: {'✅ 运行中' if status['is_running'] else '❌ 未运行'}")
    
    if 'job_info' in status:
        job = status['job_info']
        print(f"\n📅 任务信息:")
        print(f"  • 任务名称: {job['name']}")
        print(f"  • 任务 ID: {job['id']}")
        print(f"  • 执行规则: {job['trigger']}")
        print(f"  • 下次执行: {job['next_run_time']}")
    
    stats = status['stats']
    print(f"\n📈 执行统计:")
    print(f"  • 总执行次数: {stats['total_executions']}")
    print(f"  • 成功次数: {stats['successful_executions']}")
    print(f"  • 失败次数: {stats['failed_executions']}")
    if stats['last_execution_time']:
        print(f"  • 最后执行: {stats['last_execution_time']}")
    
    # 显示配置信息
    config = get_config()
    print(f"\n⚙️  平台配置:")
    for platform in ['reddit', 'x']:
        if config.is_platform_enabled(platform):
            keywords = config.get_keywords(platform)
            platform_config = config.get_platform_config(platform)
            print(f"  • {platform.upper()}: ✅ 启用")
            print(f"    - 关键词: {', '.join(keywords)}")
            print(f"    - 每次爬取: {platform_config.get('limit', 20)} 条")
        else:
            print(f"  • {platform.upper()}: ❌ 禁用")
    
    print("\n" + "=" * 60)


def cmd_run(args):
    """立即执行一次爬虫任务"""
    print("🚀 手动执行爬虫任务...\n")
    
    try:
        task = ScraperTask()
        results = task.execute_all()
        
        print("\n" + "=" * 60)
        print("📊 执行结果")
        print("=" * 60)
        print(f"\n⏱️  执行时间: {results['duration']:.2f} 秒")
        print(f"📈 总爬取: {results['total_scraped']} 条")
        print(f"   • 新增: {results['total_new']} 条")
        print(f"   • 重复: {results['total_duplicate']} 条")
        
        if results['platforms']:
            print(f"\n📋 分平台统计:")
            for platform, data in results['platforms'].items():
                print(f"  • {platform.upper()}:")
                print(f"    - 爬取: {data['total_scraped']} 条")
                print(f"    - 新增: {data['total_new']} 条")
                print(f"    - 关键词: {', '.join(data['keywords'].keys())}")
        
        if results['errors']:
            print(f"\n⚠️  错误: {len(results['errors'])} 个")
            for error in results['errors']:
                print(f"  • {error}")
        else:
            print(f"\n✅ 任务执行成功，无错误")
        
        print("\n" + "=" * 60)
        
    except Exception as e:
        print(f"\n❌ 任务执行失败: {e}")
        sys.exit(1)


def cmd_config(args):
    """查看或修改配置"""
    config = get_config()
    
    if args.reload:
        # 重新加载配置
        print("🔄 重新加载配置...")
        config.reload()
        print("✅ 配置已重新加载")
        return
    
    if args.show:
        # 显示配置
        print("\n" + "=" * 60)
        print("⚙️  当前配置")
        print("=" * 60)
        
        print(f"\n🔑 关键词配置:")
        for platform in ['reddit', 'x']:
            keywords = config.get_keywords(platform)
            print(f"  • {platform.upper()}: {keywords}")
        
        print(f"\n🔧 平台配置:")
        for platform in ['reddit', 'x']:
            enabled = config.is_platform_enabled(platform)
            platform_config = config.get_platform_config(platform)
            print(f"  • {platform.upper()}:")
            print(f"    - 启用: {enabled}")
            if enabled:
                print(f"    - 爬取数量: {platform_config.get('limit', 20)}")
                if platform == 'reddit':
                    print(f"    - 爬取正文: {platform_config.get('fetch_content', True)}")
        
        scheduler_config = config.get_scheduler_config()
        print(f"\n⏰ 调度器配置:")
        print(f"  • 启用: {scheduler_config.get('enabled', False)}")
        if scheduler_config.get('cron'):
            print(f"  • Cron: {scheduler_config.get('cron')}")
        else:
            interval = scheduler_config.get('interval', {})
            print(f"  • 间隔: {interval.get('hours', 0)} 小时 {interval.get('minutes', 0)} 分钟")
        
        print("\n" + "=" * 60)
        return
    
    if args.set:
        # 修改配置
        key, value = args.set.split('=', 1)
        
        # 尝试转换值类型
        if value.lower() in ('true', 'yes', 'on'):
            value = True
        elif value.lower() in ('false', 'no', 'off'):
            value = False
        elif value.isdigit():
            value = int(value)
        
        success = config.update_config(key, value)
        if success:
            print(f"✅ 配置已更新: {key} = {value}")
        else:
            print(f"❌ 配置更新失败")
            sys.exit(1)


def cmd_logs(args):
    """查看日志"""
    config = get_config()
    log_file = project_root / config.get('logging.file', 'logs/scheduler.log')
    
    if not log_file.exists():
        print(f"❌ 日志文件不存在: {log_file}")
        return
    
    lines = args.lines or 50
    
    print(f"\n📄 日志文件: {log_file}")
    print(f"📊 最后 {lines} 行:\n")
    print("=" * 60)
    
    # 读取最后 N 行
    with open(log_file, 'r', encoding='utf-8') as f:
        all_lines = f.readlines()
        last_lines = all_lines[-lines:]
        for line in last_lines:
            print(line.rstrip())
    
    print("=" * 60)
    
    if args.follow:
        print("\n⏳ 实时跟踪日志 (Ctrl+C 退出)...\n")
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                # 移动到文件末尾
                f.seek(0, 2)
                while True:
                    line = f.readline()
                    if line:
                        print(line.rstrip())
                    else:
                        time.sleep(0.1)
        except KeyboardInterrupt:
            print("\n\n✅ 停止跟踪")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='社交媒体爬虫管理工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s start --daemon          # 后台启动调度器
  %(prog)s stop                    # 停止调度器
  %(prog)s status                  # 查看状态
  %(prog)s run                     # 立即执行一次
  %(prog)s config --show           # 查看配置
  %(prog)s logs --lines 100        # 查看最后100行日志
        """
    )
    
    parser.add_argument('-v', '--verbose', action='store_true',
                       help='详细输出（DEBUG 级别日志）')
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # start 命令
    start_parser = subparsers.add_parser('start', help='启动调度器')
    start_parser.add_argument('--daemon', action='store_true',
                             help='后台运行模式')
    start_parser.set_defaults(func=cmd_start)
    
    # stop 命令
    stop_parser = subparsers.add_parser('stop', help='停止调度器')
    stop_parser.set_defaults(func=cmd_stop)
    
    # status 命令
    status_parser = subparsers.add_parser('status', help='查看状态')
    status_parser.set_defaults(func=cmd_status)
    
    # run 命令
    run_parser = subparsers.add_parser('run', help='立即执行一次')
    run_parser.set_defaults(func=cmd_run)
    
    # config 命令
    config_parser = subparsers.add_parser('config', help='配置管理')
    config_parser.add_argument('--show', action='store_true',
                              help='显示当前配置')
    config_parser.add_argument('--reload', action='store_true',
                              help='重新加载配置')
    config_parser.add_argument('--set', metavar='KEY=VALUE',
                              help='设置配置项')
    config_parser.set_defaults(func=cmd_config)
    
    # logs 命令
    logs_parser = subparsers.add_parser('logs', help='查看日志')
    logs_parser.add_argument('-n', '--lines', type=int,
                            help='显示的行数（默认50）')
    logs_parser.add_argument('-f', '--follow', action='store_true',
                            help='实时跟踪日志')
    logs_parser.set_defaults(func=cmd_logs)
    
    # 解析参数
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # 设置日志
    setup_logging(args.verbose)
    
    # 执行命令
    try:
        args.func(args)
    except KeyboardInterrupt:
        print("\n\n⚠️  操作已取消")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()