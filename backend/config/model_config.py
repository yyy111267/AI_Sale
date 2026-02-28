"""模型配置管理"""
from typing import Dict, Any
from pydantic import BaseModel


class ModelConfig(BaseModel):
    """LLM 模型配置"""
    
    model_name: str = "deepseek-chat"
    temperature: float = 0.3
    max_tokens: int = 2000
    top_p: float = 1.0
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0
    
    @classmethod
    def for_data_agent(cls) -> "ModelConfig":
        """Data Agent 模型配置"""
        return cls(
            temperature=0.3,  # 较低温度，更精确
            max_tokens=2000
        )
    
    @classmethod
    def for_sdr_agent(cls) -> "ModelConfig":
        """SDR Agent 模型配置"""
        return cls(
            temperature=0.2,  # 最低温度，确保评分一致性
            max_tokens=1500
        )
    
    @classmethod
    def for_sales_agent(cls) -> "ModelConfig":
        """Sales Agent 模型配置"""
        return cls(
            temperature=0.7,  # 较高温度，更有创造性
            max_tokens=3000
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "model": self.model_name,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "top_p": self.top_p,
            "frequency_penalty": self.frequency_penalty,
            "presence_penalty": self.presence_penalty
        }


# 预定义配置
DATA_AGENT_CONFIG = ModelConfig.for_data_agent()
SDR_AGENT_CONFIG = ModelConfig.for_sdr_agent()
SALES_AGENT_CONFIG = ModelConfig.for_sales_agent()
