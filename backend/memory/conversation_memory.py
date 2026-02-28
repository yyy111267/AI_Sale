"""对话记忆 - 管理对话历史和上下文"""
from typing import List, Dict, Any, Optional
from datetime import datetime
from collections import deque


class ConversationMemory:
    """对话记忆，用于 Sales Agent 等需要维护对话上下文的场景"""
    
    def __init__(self, session_id: str, max_turns: int = 20):
        """
        初始化 ConversationMemory
        
        Args:
            session_id: 会话标识
            max_turns: 最大对话轮次
        """
        self.session_id = session_id
        self.max_turns = max_turns
        self._messages: deque = deque(maxlen=max_turns)
        self._context: Dict[str, Any] = {}
    
    def add_message(
        self,
        role: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        添加一条消息
        
        Args:
            role: 角色（'user', 'assistant', 'system'）
            content: 消息内容
            metadata: 元数据（如情绪、意图等）
        """
        message = {
            'timestamp': datetime.now().isoformat(),
            'role': role,
            'content': content,
            'metadata': metadata or {}
        }
        self._messages.append(message)
    
    def get_messages(
        self,
        limit: Optional[int] = None,
        role: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        获取消息列表
        
        Args:
            limit: 返回数量限制
            role: 按角色过滤
            
        Returns:
            消息列表
        """
        messages = list(self._messages)
        
        if role:
            messages = [m for m in messages if m['role'] == role]
        
        if limit:
            messages = messages[-limit:]
        
        return messages
    
    def get_context(self, key: Optional[str] = None) -> Any:
        """
        获取上下文信息
        
        Args:
            key: 上下文键，如果为 None 则返回全部
            
        Returns:
            上下文值
        """
        if key:
            return self._context.get(key)
        return self._context.copy()
    
    def update_context(self, key: str, value: Any):
        """
        更新上下文信息
        
        Args:
            key: 上下文键
            value: 上下文值
        """
        self._context[key] = value
    
    def get_conversation_summary(self) -> str:
        """
        获取对话摘要
        
        Returns:
            对话摘要文本
        """
        if not self._messages:
            return "对话还未开始"
        
        summary_lines = [f"会话 {self.session_id} 对话历史:"]
        for i, msg in enumerate(list(self._messages)[-5:], 1):
            role_label = {'user': '用户', 'assistant': 'AI', 'system': '系统'}.get(msg['role'], msg['role'])
            content_preview = msg['content'][:40] + '...' if len(msg['content']) > 40 else msg['content']
            summary_lines.append(f"{i}. {role_label}: {content_preview}")
        
        return "\n".join(summary_lines)
    
    def format_for_llm(self) -> List[Dict[str, str]]:
        """
        格式化为 LLM 可用的消息列表
        
        Returns:
            LLM 消息格式列表 [{'role': 'user', 'content': '...'}]
        """
        return [
            {'role': msg['role'], 'content': msg['content']}
            for msg in self._messages
        ]
    
    def clear(self):
        """清空对话记忆"""
        self._messages.clear()
        self._context.clear()
    
    def to_dict(self) -> Dict[str, Any]:
        """
        导出为字典格式
        
        Returns:
            记忆数据字典
        """
        return {
            'session_id': self.session_id,
            'messages': list(self._messages),
            'context': self._context,
            'summary': self.get_conversation_summary()
        }
