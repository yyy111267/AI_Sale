"""工作流基类 - 支持状态管理、步骤控制、错误处理"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Callable
from enum import Enum
from datetime import datetime
from pydantic import BaseModel, Field


class StepStatus(str, Enum):
    """步骤状态"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"
    WAITING_FOR_HUMAN = "waiting_for_human"


class WorkflowState(BaseModel):
    """工作流状态"""
    workflow_id: str = Field(description="工作流ID")
    current_step: str = Field(default="", description="当前步骤")
    data: Dict[str, Any] = Field(default_factory=dict, description="工作流数据")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="元数据")
    history: List[Dict[str, Any]] = Field(default_factory=list, description="执行历史")
    errors: List[Dict[str, Any]] = Field(default_factory=list, description="错误记录")
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now().isoformat())


class WorkflowStep(BaseModel):
    """工作流步骤"""
    name: str = Field(description="步骤名称")
    description: str = Field(description="步骤描述")
    status: StepStatus = Field(default=StepStatus.PENDING, description="步骤状态")
    input: Optional[Dict[str, Any]] = Field(default=None, description="输入数据")
    output: Optional[Dict[str, Any]] = Field(default=None, description="输出数据")
    error: Optional[str] = Field(default=None, description="错误信息")
    retry_count: int = Field(default=0, description="重试次数")
    started_at: Optional[str] = Field(default=None, description="开始时间")
    completed_at: Optional[str] = Field(default=None, description="完成时间")


class BaseWorkflow(ABC):
    """工作流基类"""
    
    def __init__(self, workflow_id: str):
        """
        初始化工作流
        
        Args:
            workflow_id: 工作流唯一标识
        """
        self.workflow_id = workflow_id
        self.state = WorkflowState(workflow_id=workflow_id)
        self.steps: List[WorkflowStep] = []
        self._step_handlers: Dict[str, Callable] = {}
        self._initialize_steps()
    
    @abstractmethod
    def _initialize_steps(self):
        """初始化工作流步骤（子类实现）"""
        pass
    
    def add_step(
        self,
        name: str,
        description: str,
        handler: Callable,
        depends_on: Optional[List[str]] = None
    ):
        """
        添加工作流步骤
        
        Args:
            name: 步骤名称
            description: 步骤描述
            handler: 步骤处理函数
            depends_on: 依赖的步骤列表
        """
        step = WorkflowStep(
            name=name,
            description=description
        )
        self.steps.append(step)
        self._step_handlers[name] = handler
        
        # 记录依赖关系
        if depends_on:
            if "dependencies" not in self.state.metadata:
                self.state.metadata["dependencies"] = {}
            self.state.metadata["dependencies"][name] = depends_on
    
    def get_step(self, step_name: str) -> Optional[WorkflowStep]:
        """获取指定步骤"""
        for step in self.steps:
            if step.name == step_name:
                return step
        return None
    
    def _can_execute_step(self, step_name: str) -> bool:
        """
        检查步骤是否可以执行
        
        Args:
            step_name: 步骤名称
            
        Returns:
            是否可以执行
        """
        # 检查依赖步骤是否完成
        dependencies = self.state.metadata.get("dependencies", {}).get(step_name, [])
        for dep in dependencies:
            dep_step = self.get_step(dep)
            if not dep_step or dep_step.status != StepStatus.COMPLETED:
                return False
        return True
    
    def execute_step(self, step_name: str, input_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        执行单个步骤
        
        Args:
            step_name: 步骤名称
            input_data: 输入数据
            
        Returns:
            步骤输出
        """
        step = self.get_step(step_name)
        if not step:
            raise ValueError(f"步骤 {step_name} 不存在")
        
        # 检查是否可以执行
        if not self._can_execute_step(step_name):
            step.status = StepStatus.SKIPPED
            return {"skipped": True, "reason": "依赖步骤未完成"}
        
        # 更新步骤状态
        step.status = StepStatus.RUNNING
        step.started_at = datetime.now().isoformat()
        step.input = input_data or {}
        
        # 更新工作流状态
        self.state.current_step = step_name
        self.state.updated_at = datetime.now().isoformat()
        
        try:
            # 执行步骤处理函数
            handler = self._step_handlers.get(step_name)
            if not handler:
                raise ValueError(f"步骤 {step_name} 没有对应的处理函数")
            
            # 传入工作流状态和输入数据
            output = handler(self.state, step.input)
            
            # 更新步骤状态
            step.status = StepStatus.COMPLETED
            step.output = output
            step.completed_at = datetime.now().isoformat()
            
            # 记录到历史
            self.state.history.append({
                "step": step_name,
                "status": "completed",
                "timestamp": datetime.now().isoformat(),
                "output": output
            })
            
            return output
        
        except Exception as e:
            # 错误处理
            step.status = StepStatus.FAILED
            step.error = str(e)
            step.completed_at = datetime.now().isoformat()
            
            # 记录错误
            error_record = {
                "step": step_name,
                "error": str(e),
                "error_type": type(e).__name__,
                "timestamp": datetime.now().isoformat()
            }
            self.state.errors.append(error_record)
            
            raise
    
    def execute(self, initial_data: Optional[Dict[str, Any]] = None) -> WorkflowState:
        """
        执行完整工作流
        
        Args:
            initial_data: 初始数据
            
        Returns:
            工作流最终状态
        """
        if initial_data:
            self.state.data.update(initial_data)
        
        for step in self.steps:
            try:
                # 执行步骤
                output = self.execute_step(step.name, step.input)
                
                # 将输出存入状态
                self.state.data[step.name] = output
            
            except Exception as e:
                print(f"❌ 步骤 {step.name} 执行失败: {e}")
                # 可以选择中断或继续
                break
        
        return self.state
    
    def pause_for_human_feedback(self, step_name: str, prompt: str, options: Optional[List[str]] = None):
        """
        暂停工作流等待人工反馈
        
        Args:
            step_name: 步骤名称
            prompt: 提示信息
            options: 选项列表
        """
        step = self.get_step(step_name)
        if step:
            step.status = StepStatus.WAITING_FOR_HUMAN
            self.state.metadata["human_feedback"] = {
                "step": step_name,
                "prompt": prompt,
                "options": options or [],
                "requested_at": datetime.now().isoformat()
            }
    
    def resume_with_feedback(self, feedback: Dict[str, Any]):
        """
        接收人工反馈并恢复工作流
        
        Args:
            feedback: 反馈数据
        """
        if "human_feedback" not in self.state.metadata:
            raise ValueError("当前没有等待的人工反馈")
        
        feedback_info = self.state.metadata.pop("human_feedback")
        step_name = feedback_info["step"]
        
        # 更新步骤状态
        step = self.get_step(step_name)
        if step:
            step.status = StepStatus.PENDING
            step.input = feedback
        
        # 继续执行
        self.execute_step(step_name, feedback)
    
    def get_status_summary(self) -> Dict[str, Any]:
        """
        获取工作流状态摘要
        
        Returns:
            状态摘要
        """
        total_steps = len(self.steps)
        completed = sum(1 for s in self.steps if s.status == StepStatus.COMPLETED)
        failed = sum(1 for s in self.steps if s.status == StepStatus.FAILED)
        waiting = sum(1 for s in self.steps if s.status == StepStatus.WAITING_FOR_HUMAN)
        
        return {
            "workflow_id": self.workflow_id,
            "total_steps": total_steps,
            "completed": completed,
            "failed": failed,
            "waiting_for_human": waiting,
            "progress": f"{completed}/{total_steps}",
            "current_step": self.state.current_step,
            "errors": len(self.state.errors)
        }
    
    def visualize(self) -> str:
        """
        可视化工作流（文本形式）
        
        Returns:
            工作流图文本
        """
        lines = [
            "=" * 50,
            f"Workflow: {self.workflow_id}",
            "=" * 50,
            ""
        ]
        
        for i, step in enumerate(self.steps, 1):
            status_icon = {
                StepStatus.PENDING: "⏸️",
                StepStatus.RUNNING: "🔄",
                StepStatus.COMPLETED: "✅",
                StepStatus.FAILED: "❌",
                StepStatus.SKIPPED: "⏭️",
                StepStatus.WAITING_FOR_HUMAN: "⏳"
            }.get(step.status, "❓")
            
            lines.append(f"{i}. {status_icon} {step.name}")
            lines.append(f"   {step.description}")
            if step.error:
                lines.append(f"   错误: {step.error}")
            lines.append("")
        
        lines.append("=" * 50)
        summary = self.get_status_summary()
        lines.append(f"进度: {summary['progress']}")
        lines.append(f"错误: {summary['errors']}")
        lines.append("=" * 50)
        
        return "\n".join(lines)
