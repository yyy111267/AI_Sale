from pydantic import BaseModel
from typing import Optional, List, Dict, Any


class AgentMiningRequest(BaseModel):
    query: str  # 自然语言查询，如"找上海的新能源设备厂"
    filters: Optional[Dict[str, Any]] = None  # 额外筛选条件


class AgentEnrichRequest(BaseModel):
    customer_id: int


class AgentScoreRequest(BaseModel):
    customer_id: int


class AgentSuggestRequest(BaseModel):
    customer_id: int
    conversation_content: str  # 当前对话内容
    context: Optional[str] = None  # 上下文信息
