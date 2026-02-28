"""Human-in-the-Loop 反馈处理器"""
from typing import Dict, Any, Optional, List, Callable
from datetime import datetime
from enum import Enum


class FeedbackType(str, Enum):
    """反馈类型"""
    APPROVAL = "approval"  # 批准/拒绝
    CHOICE = "choice"  # 选择
    INPUT = "input"  # 输入
    RATING = "rating"  # 评分


class FeedbackRequest:
    """反馈请求"""
    
    def __init__(
        self,
        request_id: str,
        workflow_id: str,
        step_name: str,
        feedback_type: FeedbackType,
        prompt: str,
        options: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        初始化反馈请求
        
        Args:
            request_id: 请求ID
            workflow_id: 工作流ID
            step_name: 步骤名称
            feedback_type: 反馈类型
            prompt: 提示信息
            options: 选项列表（用于 CHOICE 类型）
            metadata: 元数据
        """
        self.request_id = request_id
        self.workflow_id = workflow_id
        self.step_name = step_name
        self.feedback_type = feedback_type
        self.prompt = prompt
        self.options = options or []
        self.metadata = metadata or {}
        self.created_at = datetime.now().isoformat()
        self.status = "pending"
        self.response = None
        self.responded_at = None


class HumanFeedbackHandler:
    """人工反馈处理器"""
    
    def __init__(self):
        """初始化处理器"""
        self._pending_requests: Dict[str, FeedbackRequest] = {}
        self._completed_requests: Dict[str, FeedbackRequest] = {}
        self._callbacks: Dict[str, Callable] = {}
    
    def request_feedback(
        self,
        workflow_id: str,
        step_name: str,
        feedback_type: FeedbackType,
        prompt: str,
        options: Optional[List[str]] = None,
        callback: Optional[Callable] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        请求人工反馈
        
        Args:
            workflow_id: 工作流ID
            step_name: 步骤名称
            feedback_type: 反馈类型
            prompt: 提示信息
            options: 选项列表
            callback: 回调函数
            metadata: 元数据
            
        Returns:
            请求ID
        """
        request_id = f"{workflow_id}_{step_name}_{datetime.now().timestamp()}"
        
        request = FeedbackRequest(
            request_id=request_id,
            workflow_id=workflow_id,
            step_name=step_name,
            feedback_type=feedback_type,
            prompt=prompt,
            options=options,
            metadata=metadata
        )
        
        self._pending_requests[request_id] = request
        
        if callback:
            self._callbacks[request_id] = callback
        
        print(f"📋 请求人工反馈: {request_id}")
        print(f"   提示: {prompt}")
        if options:
            print(f"   选项: {', '.join(options)}")
        
        return request_id
    
    def submit_feedback(
        self,
        request_id: str,
        response: Any
    ):
        """
        提交反馈
        
        Args:
            request_id: 请求ID
            response: 反馈内容
        """
        if request_id not in self._pending_requests:
            raise ValueError(f"反馈请求 {request_id} 不存在或已完成")
        
        request = self._pending_requests.pop(request_id)
        
        # 验证反馈
        if request.feedback_type == FeedbackType.CHOICE:
            if response not in request.options:
                raise ValueError(f"无效选项: {response}. 可选: {request.options}")
        
        elif request.feedback_type == FeedbackType.APPROVAL:
            if response not in ["approve", "reject"]:
                raise ValueError("APPROVAL 类型只接受 'approve' 或 'reject'")
        
        # 更新请求
        request.response = response
        request.status = "completed"
        request.responded_at = datetime.now().isoformat()
        
        # 移动到已完成
        self._completed_requests[request_id] = request
        
        # 执行回调
        if request_id in self._callbacks:
            callback = self._callbacks.pop(request_id)
            callback(request)
        
        print(f"✅ 反馈已提交: {request_id}")
    
    def get_pending_requests(self, workflow_id: Optional[str] = None) -> List[FeedbackRequest]:
        """
        获取待处理的反馈请求
        
        Args:
            workflow_id: 可选的工作流ID过滤
            
        Returns:
            反馈请求列表
        """
        requests = list(self._pending_requests.values())
        
        if workflow_id:
            requests = [r for r in requests if r.workflow_id == workflow_id]
        
        return requests
    
    def get_request(self, request_id: str) -> Optional[FeedbackRequest]:
        """获取反馈请求"""
        if request_id in self._pending_requests:
            return self._pending_requests[request_id]
        if request_id in self._completed_requests:
            return self._completed_requests[request_id]
        return None
    
    def cancel_request(self, request_id: str):
        """取消反馈请求"""
        if request_id in self._pending_requests:
            request = self._pending_requests.pop(request_id)
            request.status = "cancelled"
            self._completed_requests[request_id] = request
            print(f"❌ 反馈请求已取消: {request_id}")
    
    def clear_completed(self):
        """清空已完成的请求"""
        self._completed_requests.clear()
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            "pending": len(self._pending_requests),
            "completed": len(self._completed_requests),
            "total": len(self._pending_requests) + len(self._completed_requests)
        }


# 全局单例
_feedback_handler = None


def get_feedback_handler() -> HumanFeedbackHandler:
    """获取全局反馈处理器实例"""
    global _feedback_handler
    if _feedback_handler is None:
        _feedback_handler = HumanFeedbackHandler()
    return _feedback_handler
