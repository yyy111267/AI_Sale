"""LangGraph状态定义"""
from typing import TypedDict, List, Optional, Dict, Any


class CRMState(TypedDict):
    """CRM工作流状态"""
    # 输入
    user_query: Optional[str]
    customer_id: Optional[int]
    conversation_id: Optional[int]
    filters: Optional[Dict[str, Any]]
    
    # Data Agent输出
    mined_leads: List[Dict[str, Any]]
    enriched_data: Optional[Dict[str, Any]]
    
    # SDR Agent输出
    ai_score: Optional[int]
    recommendation: Optional[str]
    handover_summary: Optional[str]
    
    # Sales Agent输出
    suggested_response: Optional[str]
    sentiment: Optional[str]
    win_rate: Optional[float]
    risk_alerts: List[str]
    
    # 流程控制
    current_agent: str
    next_action: Optional[str]
    error: Optional[str]
    db: Optional[Any]  # 数据库会话
