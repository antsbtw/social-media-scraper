"""
配置管理器 - 负责读取和管理爬虫配置
"""
import yaml
import os
from pathlib import Path
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_path: str = None):
        """
        初始化配置管理器
        
        Args:
            config_path: 配置文件路径，默认为 config/scraper_config.yaml
        """
        if config_path is None:
            # 获取项目根目录
            project_root = Path(__file__).parent.parent
            config_path = project_root / "config" / "scraper_config.yaml"
        
        self.config_path = Path(config_path)
        self.config: Dict[str, Any] = {}
        self._last_modified = 0
        
        # 加载配置
        self.reload()
    
    def reload(self) -> bool:
        """
        重新加载配置文件
        
        Returns:
            是否成功加载
        """
        try:
            if not self.config_path.exists():
                logger.error(f"配置文件不存在: {self.config_path}")
                return False
            
            # 检查文件是否被修改
            current_mtime = self.config_path.stat().st_mtime
            if current_mtime == self._last_modified and self.config:
                # 文件未修改，无需重新加载
                return True
            
            # 读取 YAML 文件
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config = yaml.safe_load(f)
            
            self._last_modified = current_mtime
            logger.info(f"✅ 配置文件加载成功: {self.config_path}")
            
            # 验证配置
            self._validate_config()
            
            return True
            
        except yaml.YAMLError as e:
            logger.error(f"❌ YAML 解析错误: {e}")
            return False
        except Exception as e:
            logger.error(f"❌ 配置加载失败: {e}")
            return False
    
    def _validate_config(self):
        """验证配置的有效性"""
        required_keys = ['keywords', 'platforms', 'scheduler']
        for key in required_keys:
            if key not in self.config:
                raise ValueError(f"配置文件缺少必需字段: {key}")
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """
        获取配置项（支持嵌套路径）
        
        Args:
            key_path: 配置路径，如 'platforms.reddit.enabled'
            default: 默认值
        
        Returns:
            配置值
        """
        keys = key_path.split('.')
        value = self.config
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        
        return value
    
    def get_keywords(self, platform: str) -> List[str]:
        """
        获取指定平台的关键词列表
        
        Args:
            platform: 平台名称（reddit 或 x）
        
        Returns:
            关键词列表
        """
        keywords = self.get(f'keywords.{platform}', [])
        return keywords if isinstance(keywords, list) else []
    
    def is_platform_enabled(self, platform: str) -> bool:
        """
        检查平台是否启用
        
        Args:
            platform: 平台名称（reddit 或 x）
        
        Returns:
            是否启用
        """
        return self.get(f'platforms.{platform}.enabled', False)
    
    def get_platform_config(self, platform: str) -> Dict[str, Any]:
        """
        获取平台配置
        
        Args:
            platform: 平台名称（reddit 或 x）
        
        Returns:
            平台配置字典
        """
        return self.get(f'platforms.{platform}', {})
    
    def is_scheduler_enabled(self) -> bool:
        """检查定时任务是否启用"""
        return self.get('scheduler.enabled', False)
    
    def get_scheduler_config(self) -> Dict[str, Any]:
        """获取调度器配置"""
        return self.get('scheduler', {})
    
    def get_logging_config(self) -> Dict[str, Any]:
        """获取日志配置"""
        return self.get('logging', {})
    
    def update_config(self, key_path: str, value: Any) -> bool:
        """
        更新配置项并保存到文件
        
        Args:
            key_path: 配置路径
            value: 新值
        
        Returns:
            是否成功
        """
        try:
            keys = key_path.split('.')
            config = self.config
            
            # 遍历到倒数第二个 key
            for key in keys[:-1]:
                if key not in config:
                    config[key] = {}
                config = config[key]
            
            # 设置最后一个 key 的值
            config[keys[-1]] = value
            
            # 保存到文件
            with open(self.config_path, 'w', encoding='utf-8') as f:
                yaml.dump(self.config, f, allow_unicode=True, default_flow_style=False)
            
            logger.info(f"✅ 配置已更新: {key_path} = {value}")
            return True
            
        except Exception as e:
            logger.error(f"❌ 配置更新失败: {e}")
            return False
    
    def get_all_enabled_platforms(self) -> List[str]:
        """获取所有启用的平台"""
        platforms = []
        for platform in ['reddit', 'x']:
            if self.is_platform_enabled(platform):
                platforms.append(platform)
        return platforms
    
    def __repr__(self):
        return f"<ConfigManager(config_path='{self.config_path}')>"


# 全局配置实例（单例模式）
_config_instance = None


def get_config() -> ConfigManager:
    """
    获取全局配置实例（单例）
    
    Returns:
        ConfigManager 实例
    """
    global _config_instance
    if _config_instance is None:
        _config_instance = ConfigManager()
    return _config_instance


# 便捷函数
def reload_config() -> bool:
    """重新加载配置"""
    return get_config().reload()


if __name__ == "__main__":
    # 测试代码
    logging.basicConfig(level=logging.INFO)
    
    config = get_config()
    
    print("\n📋 配置测试:")
    print(f"Reddit 关键词: {config.get_keywords('reddit')}")
    print(f"X 关键词: {config.get_keywords('x')}")
    print(f"Reddit 启用: {config.is_platform_enabled('reddit')}")
    print(f"X 启用: {config.is_platform_enabled('x')}")
    print(f"调度器启用: {config.is_scheduler_enabled()}")
    print(f"所有启用的平台: {config.get_all_enabled_platforms()}")
    print(f"Reddit 配置: {config.get_platform_config('reddit')}")