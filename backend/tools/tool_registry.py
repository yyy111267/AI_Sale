"""工具注册表 - 统一管理所有工具"""
from typing import Dict, List, Optional, Type
from tools.base_tool import BaseTool


class ToolRegistry:
    """工具注册表"""
    
    def __init__(self):
        """初始化注册表"""
        self._tools: Dict[str, BaseTool] = {}
        self._categories: Dict[str, List[str]] = {}
    
    def register(
        self,
        tool: BaseTool,
        category: Optional[str] = None
    ):
        """
        注册工具
        
        Args:
            tool: 工具实例
            category: 工具分类（如 'crm', 'external', 'analysis'）
        """
        tool_name = tool.name
        
        if tool_name in self._tools:
            print(f"⚠️  工具 {tool_name} 已存在，将被覆盖")
        
        self._tools[tool_name] = tool
        
        # 添加到分类
        if category:
            if category not in self._categories:
                self._categories[category] = []
            if tool_name not in self._categories[category]:
                self._categories[category].append(tool_name)
        
        print(f"✅ 注册工具: {tool_name} (分类: {category or '未分类'})")
    
    def get_tool(self, tool_name: str) -> Optional[BaseTool]:
        """
        获取工具实例
        
        Args:
            tool_name: 工具名称
            
        Returns:
            工具实例，如果不存在返回 None
        """
        return self._tools.get(tool_name)
    
    def get_tools_by_category(self, category: str) -> List[BaseTool]:
        """
        获取指定分类的所有工具
        
        Args:
            category: 分类名称
            
        Returns:
            工具实例列表
        """
        tool_names = self._categories.get(category, [])
        return [self._tools[name] for name in tool_names if name in self._tools]
    
    def get_all_tools(self) -> List[BaseTool]:
        """
        获取所有工具
        
        Returns:
            工具实例列表
        """
        return list(self._tools.values())
    
    def get_tool_names(self) -> List[str]:
        """
        获取所有工具名称
        
        Returns:
            工具名称列表
        """
        return list(self._tools.keys())
    
    def list_categories(self) -> List[str]:
        """
        列出所有分类
        
        Returns:
            分类名称列表
        """
        return list(self._categories.keys())
    
    def to_langchain_tools(
        self,
        category: Optional[str] = None
    ) -> List:
        """
        转换为 LangChain Tools
        
        Args:
            category: 可选的分类过滤
            
        Returns:
            LangChain Tool 列表
        """
        if category:
            tools = self.get_tools_by_category(category)
        else:
            tools = self.get_all_tools()
        
        return [tool.to_langchain_tool() for tool in tools]
    
    def get_tools_metadata(self) -> Dict[str, Dict]:
        """
        获取所有工具的元数据
        
        Returns:
            {tool_name: metadata} 字典
        """
        return {
            name: tool.get_metadata()
            for name, tool in self._tools.items()
        }
    
    def search_tools(self, keyword: str) -> List[BaseTool]:
        """
        搜索工具
        
        Args:
            keyword: 关键词
            
        Returns:
            匹配的工具列表
        """
        keyword_lower = keyword.lower()
        results = []
        
        for tool in self._tools.values():
            if (keyword_lower in tool.name.lower() or
                keyword_lower in tool.description.lower()):
                results.append(tool)
        
        return results
    
    def clear(self):
        """清空注册表"""
        self._tools.clear()
        self._categories.clear()
    
    def __len__(self) -> int:
        """返回工具数量"""
        return len(self._tools)
    
    def __repr__(self) -> str:
        """字符串表示"""
        return f"ToolRegistry(tools={len(self._tools)}, categories={len(self._categories)})"


# 全局单例
_tool_registry = None


def get_tool_registry() -> ToolRegistry:
    """获取全局工具注册表实例"""
    global _tool_registry
    if _tool_registry is None:
        _tool_registry = ToolRegistry()
    return _tool_registry
