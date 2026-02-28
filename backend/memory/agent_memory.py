"""Agent 工作记忆 - 记录 Agent 的决策过程和历史操作"""
from typing import List, Dict, Any, Optional
from datetime import datetime
from collections import deque


class AgentMemory:
    """Agent 工作记忆，记录最近的操作历史和决策"""
    
    def __init__(self, agent_name: str, max_history: int = 10):
        """
        初始化 AgentMemory
        
        Args:
            agent_name: Agent 名称
            max_history: 最大历史记录数量
        """
        self.agent_name = agent_name
        self.max_history = max_history
        self._history: deque = deque(maxlen=max_history)
        self._decisions: Dict[str, List[Dict[str, Any]]] = {}
    
    def add_action(
        self,
        action_type: str,
        input_data: Any,
        output_data: Any,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        记录一次操作
        
        Args:
            action_type: 操作类型（如 'parse_query', 'generate_strategy'）
            input_data: 输入数据
            output_data: 输出数据
            metadata: 元数据（如执行时间、token 使用等）
        """
        record = {
            'timestamp': datetime.now().isoformat(),
            'action_type': action_type,
            'input': input_data,
            'output': output_data,
            'metadata': metadata or {}
        }
        self._history.append(record)
    
    def add_decision(
        self,
        decision_id: str,
        reason: str,
        alternatives: Optional[List[str]] = None,
        confidence: Optional[float] = None
    ):
        """
        记录决策过程
        
        Args:
            decision_id: 决策标识
            reason: 决策理由
            alternatives: 备选方案
            confidence: 置信度 (0-1)
        """
        if decision_id not in self._decisions:
            self._decisions[decision_id] = []
        
        decision_record = {
            'timestamp': datetime.now().isoformat(),
            'reason': reason,
            'alternatives': alternatives or [],
            'confidence': confidence
        }
        self._decisions[decision_id].append(decision_record)
    
    def get_recent_actions(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        获取最近的操作记录
        
        Args:
            limit: 返回数量限制
            
        Returns:
            操作记录列表
        """
        if limit:
            return list(self._history)[-limit:]
        return list(self._history)
    
    def get_decisions(self, decision_id: Optional[str] = None) -> Dict[str, List[Dict[str, Any]]]:
        """
        获取决策记录
        
        Args:
            decision_id: 决策标识，如果为 None 则返回所有决策
            
        Returns:
            决策记录字典
        """
        if decision_id:
            return {decision_id: self._decisions.get(decision_id, [])}
        return self._decisions
    
    def get_context_summary(self) -> str:
        """
        获取上下文摘要，用于后续操作的参考
        
        Returns:
            上下文摘要文本
        """
        if not self._history:
            return f"{self.agent_name} 还没有操作历史"
        
        summary_lines = [f"{self.agent_name} 最近操作:"]
        for i, record in enumerate(list(self._history)[-3:], 1):
            summary_lines.append(
                f"{i}. {record['action_type']}: "
                f"{str(record['output'])[:50]}..."
            )
        
        return "\n".join(summary_lines)
    
    def clear(self):
        """清空记忆"""
        self._history.clear()
        self._decisions.clear()
    
    def to_dict(self) -> Dict[str, Any]:
        """
        导出为字典格式
        
        Returns:
            记忆数据字典
        """
        return {
            'agent_name': self.agent_name,
            'history': list(self._history),
            'decisions': self._decisions,
            'summary': self.get_context_summary()
        }
