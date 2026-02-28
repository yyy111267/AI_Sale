"""Agent 配置管理"""
import yaml
from pathlib import Path
from typing import Dict, Any, Optional


class AgentConfig:
    """Agent 配置管理器"""
    
    def __init__(self, config_file: Optional[str] = None):
        """
        初始化配置管理器
        
        Args:
            config_file: 配置文件路径
        """
        if config_file is None:
            config_file = Path(__file__).parent / "agents.yaml"
        
        self.config_file = Path(config_file)
        self._config: Dict[str, Any] = {}
        self._load_config()
    
    def _load_config(self):
        """加载配置文件"""
        if not self.config_file.exists():
            print(f"⚠️  配置文件不存在: {self.config_file}，使用默认配置")
            self._config = self._get_default_config()
            return
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                self._config = yaml.safe_load(f)
            print(f"✅ 加载配置: {self.config_file}")
        except Exception as e:
            print(f"❌ 加载配置失败: {e}")
            self._config = self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """获取默认配置"""
        return {
            "data_agent": {
                "enabled": True,
                "max_results": 20,
                "enrichment_enabled": True
            },
            "sdr_agent": {
                "enabled": True,
                "score_threshold": 70,
                "auto_assign": False
            },
            "sales_agent": {
                "enabled": True,
                "rag_enabled": True,
                "suggestion_count": 3
            }
        }
    
    def get_config(self, agent_name: str) -> Dict[str, Any]:
        """
        获取指定 Agent 的配置
        
        Args:
            agent_name: Agent 名称
            
        Returns:
            配置字典
        """
        return self._config.get(agent_name, {})
    
    def is_enabled(self, agent_name: str) -> bool:
        """
        检查 Agent 是否启用
        
        Args:
            agent_name: Agent 名称
            
        Returns:
            是否启用
        """
        config = self.get_config(agent_name)
        return config.get("enabled", True)
    
    def get_parameter(self, agent_name: str, param_name: str, default: Any = None) -> Any:
        """
        获取配置参数
        
        Args:
            agent_name: Agent 名称
            param_name: 参数名称
            default: 默认值
            
        Returns:
            参数值
        """
        config = self.get_config(agent_name)
        return config.get(param_name, default)
    
    def update_config(self, agent_name: str, updates: Dict[str, Any]):
        """
        更新配置
        
        Args:
            agent_name: Agent 名称
            updates: 要更新的配置
        """
        if agent_name not in self._config:
            self._config[agent_name] = {}
        
        self._config[agent_name].update(updates)
    
    def save_config(self):
        """保存配置到文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                yaml.dump(self._config, f, allow_unicode=True, default_flow_style=False)
            print(f"✅ 配置已保存: {self.config_file}")
        except Exception as e:
            print(f"❌ 保存配置失败: {e}")


# 全局单例
_agent_config = None


def get_agent_config() -> AgentConfig:
    """获取全局 Agent 配置实例"""
    global _agent_config
    if _agent_config is None:
        _agent_config = AgentConfig()
    return _agent_config
