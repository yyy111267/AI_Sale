"""Prompt 加载器 - 统一管理 Prompt 模板"""
import yaml
import os
from pathlib import Path
from typing import Dict, Any, Optional
from jinja2 import Template


class PromptLoader:
    """Prompt 加载器，支持 YAML 配置和 Jinja2 模板"""
    
    def __init__(self, prompts_dir: Optional[str] = None):
        """
        初始化 PromptLoader
        
        Args:
            prompts_dir: Prompts 目录路径，默认为当前文件所在目录
        """
        if prompts_dir is None:
            self.prompts_dir = Path(__file__).parent
        else:
            self.prompts_dir = Path(prompts_dir)
        
        self._cache: Dict[str, Dict[str, Any]] = {}
    
    def load_prompt(self, agent_name: str, prompt_name: str) -> Dict[str, Any]:
        """
        加载指定 Agent 的 Prompt
        
        Args:
            agent_name: Agent 名称（如 'data_agent'）
            prompt_name: Prompt 名称（如 'system_prompt'）
            
        Returns:
            Prompt 配置字典
        """
        cache_key = f"{agent_name}/{prompt_name}"
        
        # 检查缓存
        if cache_key in self._cache:
            return self._cache[cache_key]
        
        # 加载 YAML 文件
        prompt_file = self.prompts_dir / agent_name / f"{prompt_name}.yaml"
        
        if not prompt_file.exists():
            raise FileNotFoundError(f"Prompt 文件不存在: {prompt_file}")
        
        with open(prompt_file, 'r', encoding='utf-8') as f:
            prompt_config = yaml.safe_load(f)
        
        # 缓存
        self._cache[cache_key] = prompt_config
        
        return prompt_config
    
    def get_system_prompt(self, agent_name: str) -> str:
        """
        获取 Agent 的 System Prompt
        
        Args:
            agent_name: Agent 名称
            
        Returns:
            System Prompt 文本
        """
        config = self.load_prompt(agent_name, 'system_prompt')
        return config.get('system_message', '')
    
    def get_template(self, agent_name: str, prompt_name: str, **kwargs) -> str:
        """
        获取并渲染模板
        
        Args:
            agent_name: Agent 名称
            prompt_name: Prompt 名称
            **kwargs: 模板变量
            
        Returns:
            渲染后的 Prompt 文本
        """
        config = self.load_prompt(agent_name, prompt_name)
        template_str = config.get('template', '')
        
        # 使用 Jinja2 渲染
        template = Template(template_str)
        rendered = template.render(**kwargs)
        
        return rendered
    
    def get_parameters(self, agent_name: str) -> Dict[str, Any]:
        """
        获取 Agent 的模型参数
        
        Args:
            agent_name: Agent 名称
            
        Returns:
            参数字典（temperature, max_tokens 等）
        """
        config = self.load_prompt(agent_name, 'system_prompt')
        return config.get('parameters', {})
    
    def reload(self):
        """清空缓存，重新加载所有 Prompts"""
        self._cache.clear()


# 全局单例
_prompt_loader = None


def get_prompt_loader() -> PromptLoader:
    """获取全局 PromptLoader 实例"""
    global _prompt_loader
    if _prompt_loader is None:
        _prompt_loader = PromptLoader()
    return _prompt_loader
