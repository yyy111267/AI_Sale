"""工具基类定义"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field
from langchain.tools import BaseTool as LangChainBaseTool


class ToolInput(BaseModel):
    """工具输入基类"""
    pass


class ToolOutput(BaseModel):
    """工具输出基类"""
    success: bool = Field(description="执行是否成功")
    data: Any = Field(default=None, description="返回数据")
    error: Optional[str] = Field(default=None, description="错误信息")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="元数据")


class BaseTool(ABC):
    """工具基类"""
    
    def __init__(self):
        """初始化工具"""
        self.name = self.get_name()
        self.description = self.get_description()
        self.input_schema = self.get_input_schema()
        self.examples = self.get_examples()
    
    @abstractmethod
    def get_name(self) -> str:
        """
        获取工具名称
        
        Returns:
            工具名称（唯一标识）
        """
        pass
    
    @abstractmethod
    def get_description(self) -> str:
        """
        获取工具描述
        
        Returns:
            工具功能描述
        """
        pass
    
    @abstractmethod
    def get_input_schema(self) -> Dict[str, Any]:
        """
        获取输入参数 Schema
        
        Returns:
            JSON Schema 格式的参数定义
        """
        pass
    
    def get_examples(self) -> List[Dict[str, Any]]:
        """
        获取使用示例（可选）
        
        Returns:
            示例列表
        """
        return []
    
    @abstractmethod
    def _execute(self, **kwargs) -> Any:
        """
        执行工具逻辑（子类实现）
        
        Args:
            **kwargs: 工具参数
            
        Returns:
            工具执行结果
        """
        pass
    
    def execute(self, **kwargs) -> ToolOutput:
        """
        执行工具（统一封装）
        
        Args:
            **kwargs: 工具参数
            
        Returns:
            标准化的工具输出
        """
        try:
            # 参数验证
            self._validate_input(kwargs)
            
            # 执行工具
            result = self._execute(**kwargs)
            
            # 返回标准输出
            return ToolOutput(
                success=True,
                data=result,
                metadata={
                    "tool_name": self.name
                }
            )
        
        except Exception as e:
            # 错误处理
            return ToolOutput(
                success=False,
                error=str(e),
                metadata={
                    "tool_name": self.name,
                    "error_type": type(e).__name__
                }
            )
    
    def _validate_input(self, inputs: Dict[str, Any]):
        """
        验证输入参数
        
        Args:
            inputs: 输入参数字典
            
        Raises:
            ValueError: 参数不合法时抛出
        """
        # 简单验证：检查必需参数
        schema = self.get_input_schema()
        if "required" in schema:
            for param in schema["required"]:
                if param not in inputs:
                    raise ValueError(f"缺少必需参数: {param}")
    
    def to_langchain_tool(self) -> LangChainBaseTool:
        """
        转换为 LangChain Tool
        
        Returns:
            LangChain Tool 实例
        """
        from langchain.tools import StructuredTool
        
        # 创建 StructuredTool
        tool = StructuredTool.from_function(
            func=lambda **kwargs: self.execute(**kwargs).data,
            name=self.name,
            description=self.description,
            args_schema=self._create_pydantic_model()
        )
        
        return tool
    
    def _create_pydantic_model(self):
        """
        从 JSON Schema 创建 Pydantic Model
        
        Returns:
            动态生成的 Pydantic Model
        """
        from pydantic import create_model
        
        schema = self.get_input_schema()
        properties = schema.get("properties", {})
        
        # 创建字段字典
        fields = {}
        for field_name, field_info in properties.items():
            field_type = self._json_type_to_python(field_info.get("type", "string"))
            field_default = field_info.get("default", ...)
            field_description = field_info.get("description", "")
            
            fields[field_name] = (
                field_type,
                Field(default=field_default, description=field_description)
            )
        
        # 动态创建模型
        model = create_model(
            f"{self.name}Input",
            **fields
        )
        
        return model
    
    def _json_type_to_python(self, json_type: str):
        """将 JSON Schema 类型转换为 Python 类型"""
        type_mapping = {
            "string": str,
            "integer": int,
            "number": float,
            "boolean": bool,
            "object": dict,
            "array": list
        }
        return type_mapping.get(json_type, Any)
    
    def get_metadata(self) -> Dict[str, Any]:
        """
        获取工具元数据
        
        Returns:
            元数据字典
        """
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.input_schema,
            "examples": self.examples
        }
