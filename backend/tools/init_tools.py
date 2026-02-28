"""工具初始化脚本 - 注册所有工具"""
from tools.tool_registry import get_tool_registry
from tools.external_tools import (
    SearchCompaniesTool,
    EnrichCompanyInfoTool,
    GetCompanyRiskInfoTool
)
from sqlalchemy.orm import Session


def init_external_tools():
    """初始化外部数据工具"""
    registry = get_tool_registry()
    
    # 注册外部工具
    registry.register(SearchCompaniesTool(), category='external')
    registry.register(EnrichCompanyInfoTool(), category='external')
    registry.register(GetCompanyRiskInfoTool(), category='external')


def init_crm_tools(db: Session):
    """
    初始化 CRM 工具
    
    Args:
        db: 数据库会话
    """
    from tools.crm_tools import (
        GetCustomerTool,
        UpdateCustomerTool,
        SearchCustomersTool,
        GetConversationsTool
    )
    
    registry = get_tool_registry()
    
    # 注册 CRM 工具（需要数据库会话）
    registry.register(GetCustomerTool(db), category='crm')
    registry.register(UpdateCustomerTool(db), category='crm')
    registry.register(SearchCustomersTool(db), category='crm')
    registry.register(GetConversationsTool(db), category='crm')


def init_all_tools(db: Session = None):
    """
    初始化所有工具
    
    Args:
        db: 数据库会话（可选）
    """
    print("=" * 50)
    print("开始注册工具...")
    print("=" * 50)
    
    # 注册外部工具（不需要数据库）
    init_external_tools()
    
    # 注册 CRM 工具（需要数据库）
    if db:
        init_crm_tools(db)
    else:
        print("⚠️  未提供数据库会话，跳过 CRM 工具注册")
    
    # 打印统计
    registry = get_tool_registry()
    print("\n" + "=" * 50)
    print("工具注册完成:")
    print(f"  - 总数: {len(registry)} 个工具")
    print(f"  - 分类: {', '.join(registry.list_categories())}")
    print("\n工具列表:")
    for i, tool_name in enumerate(registry.get_tool_names(), 1):
        tool = registry.get_tool(tool_name)
        print(f"  {i}. {tool_name}: {tool.description}")
    print("=" * 50)


if __name__ == "__main__":
    # 测试：只注册外部工具
    init_all_tools()
    
    # 获取注册表
    registry = get_tool_registry()
    
    # 测试工具执行
    print("\n测试工具执行...")
    search_tool = registry.get_tool("search_companies")
    if search_tool:
        result = search_tool.execute(query="K12教育")
        print(f"\n搜索结果: {result.success}")
        if result.success:
            print(f"找到 {len(result.data)} 条结果")
            for company in result.data[:2]:
                print(f"  - {company['name']}: {company['industry']}")
