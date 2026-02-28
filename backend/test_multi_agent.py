"""Multi-Agent 系统测试脚本"""
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from agents.data_agent import DataAgent
from agents.sdr_agent import SDRAgent
from agents.sales_agent import SalesAgent
from workflow.lead_qualification_workflow import LeadQualificationWorkflow
from workflow.langgraph_orchestrator import MultiAgentOrchestrator
from tools.init_tools import init_all_tools
import json


def test_prompt_loader():
    """测试 Prompt 加载"""
    print("\n" + "=" * 50)
    print("测试 1: Prompt 加载器")
    print("=" * 50)
    
    from prompts.prompt_loader import get_prompt_loader
    
    loader = get_prompt_loader()
    
    # 加载 System Prompt
    system_prompt = loader.get_system_prompt('data_agent')
    print(f"✅ System Prompt 长度: {len(system_prompt)} 字符")
    print(f"预览: {system_prompt[:100]}...")
    
    # 渲染模板
    rendered = loader.get_template(
        'data_agent',
        'query_parser',
        query="找北京的K12教育机构"
    )
    print(f"\n✅ 渲染模板:")
    print(rendered[:200] + "...")


def test_agent_memory():
    """测试 Agent 记忆"""
    print("\n" + "=" * 50)
    print("测试 2: Agent 记忆")
    print("=" * 50)
    
    from memory.agent_memory import AgentMemory
    
    memory = AgentMemory('TestAgent')
    
    # 添加操作
    memory.add_action(
        action_type='test_action',
        input_data={'query': 'test'},
        output_data={'result': 'success'}
    )
    
    # 添加决策
    memory.add_decision(
        decision_id='test_decision',
        reason='测试决策',
        alternatives=['选项A', '选项B'],
        confidence=0.9
    )
    
    print(f"✅ 操作历史: {len(memory.get_recent_actions())} 条")
    print(f"✅ 决策记录: {len(memory.get_decisions())} 个")
    print(f"\n上下文摘要:\n{memory.get_context_summary()}")


def test_tool_registry():
    """测试工具注册表"""
    print("\n" + "=" * 50)
    print("测试 3: 工具注册表")
    print("=" * 50)
    
    # 初始化工具
    init_all_tools()
    
    from tools.tool_registry import get_tool_registry
    
    registry = get_tool_registry()
    
    print(f"✅ 已注册 {len(registry)} 个工具")
    print(f"分类: {', '.join(registry.list_categories())}")
    
    # 测试搜索工具
    search_tool = registry.get_tool('search_companies')
    if search_tool:
        result = search_tool.execute(query="K12教育")
        print(f"\n✅ 测试工具执行:")
        print(f"   成功: {result.success}")
        if result.success:
            print(f"   结果数: {len(result.data)}")


def test_data_agent():
    """测试 Data Agent"""
    print("\n" + "=" * 50)
    print("测试 4: Data Agent")
    print("=" * 50)
    
    # 初始化工具
    init_all_tools()
    
    # 创建 Agent
    agent = DataAgent()
    
    # 测试挖掘
    print("🔍 执行挖掘...")
    leads = agent.execute_mining("K12教育", filters={"location": "北京"})
    print(f"✅ 挖掘到 {len(leads)} 条线索")
    
    if leads:
        print(f"\n示例线索:")
        print(f"  - {leads[0].get('name')}")
        print(f"  - 行业: {leads[0].get('industry')}")
        print(f"  - 规模: {leads[0].get('size')}")
    
    # 查看记忆
    print(f"\n记忆摘要:\n{agent.memory.get_context_summary()}")


def test_sdr_agent():
    """测试 SDR Agent"""
    print("\n" + "=" * 50)
    print("测试 5: SDR Agent")
    print("=" * 50)
    
    from agents.sdr_agent import SDRAgent
    
    # 创建 Agent
    agent = SDRAgent()
    
    # 模拟客户数据
    customer_data = {
        "name": "学而思国际教育科技（北京）有限公司",
        "industry": "K12在线教育",
        "size": "1000+",
        "financing": "已上市",
        "profile": {
            "business_info": {
                "registered_capital": "5亿",
                "establishment_date": "2003-01-15"
            },
            "risk_info": {
                "risk_level": "低",
                "lawsuits": 0
            }
        },
        "contacts": [
            {
                "name": "张总",
                "position": "CEO",
                "is_decision_maker": True
            }
        ]
    }
    
    # 测试评分
    print("🎯 执行评分...")
    score_result = agent.calculate_score(customer_data)
    print(f"✅ 评分完成")
    print(f"总分: {score_result['total_score']}")
    print(f"评分明细:")
    print(f"  - 企业画像: {score_result['breakdown']['firmographics']}/30")
    print(f"  - 行为意图: {score_result['breakdown']['behavioral_intent']}/40")
    print(f"  - 决策人参与度: {score_result['breakdown']['stakeholder_authority']}/30")
    print(f"推荐: {score_result['recommendation']}")
    
    # 查看记忆
    print(f"\n记忆摘要:\n{agent.memory.get_context_summary()}")


def test_sales_agent():
    """测试 Sales Agent"""
    print("\n" + "=" * 50)
    print("测试 6: Sales Agent")
    print("=" * 50)
    
    from agents.sales_agent import SalesAgent
    
    # 创建 Agent
    agent = SalesAgent()
    
    # 模拟客户数据
    customer_data = {
        "name": "学而思国际教育科技（北京）有限公司",
        "industry": "K12在线教育",
        "ai_score": 85,
        "current_stage": "O2"
    }
    
    # 测试策略生成
    print("💡 生成销售策略...")
    strategy = agent.generate_sales_strategy(customer_data)
    print(f"✅ 策略生成完成")
    print(f"策略类型: {strategy['approach']}")
    print(f"建议行动:")
    for i, rec in enumerate(strategy['recommendations'], 1):
        print(f"  {i}. {rec}")
    
    # 测试对话分析
    print("\n💬 测试对话分析...")
    test_content = "你们的价格比竞品贵了30%，能便宜点吗？"
    intent = agent.identify_intent_objection(test_content)
    print(f"识别意图: {intent['intent']}")
    print(f"异议类型: {intent.get('objection_type', '无')}")
    
    # 查看记忆
    print(f"\n记忆摘要:\n{agent.agent_memory.get_context_summary()}")


def test_workflow():
    """测试工作流"""
    print("\n" + "=" * 50)
    print("测试 7: Lead Qualification Workflow")
    print("=" * 50)
    
    # 初始化工具
    init_all_tools()
    
    # 创建 Agents
    data_agent = DataAgent()
    sdr_agent = SDRAgent()
    
    # 创建工作流
    workflow = LeadQualificationWorkflow(
        workflow_id="test_workflow_001",
        data_agent=data_agent,
        sdr_agent=sdr_agent
    )
    
    # 打印可视化
    print(workflow.visualize())
    
    # 执行工作流
    initial_data = {
        "query": "K12教育",
        "filters": {"location": "北京"}
    }
    
    final_state = workflow.execute_with_monitoring(initial_data)
    
    # 打印状态
    print(f"\n最终状态:")
    print(json.dumps(workflow.get_status_summary(), indent=2, ensure_ascii=False))


def test_langgraph_orchestrator():
    """测试 LangGraph 编排器"""
    print("\n" + "=" * 50)
    print("测试 8: LangGraph 编排器")
    print("=" * 50)
    
    # 初始化工具
    init_all_tools()
    
    # 创建 Agents
    data_agent = DataAgent()
    sdr_agent = SDRAgent()
    sales_agent = SalesAgent()
    
    # 创建编排器
    orchestrator = MultiAgentOrchestrator(
        data_agent=data_agent,
        sdr_agent=sdr_agent,
        sales_agent=sales_agent
    )
    
    # 打印图可视化
    print("\n工作流图 (Mermaid):")
    print(orchestrator.visualize_graph())
    
    # 执行编排
    final_state = orchestrator.execute(
        query="北京的K12教育机构",
        filters={"size": "1000+"}
    )
    
    print(f"\n✅ 编排完成")
    print(f"执行路径: {' → '.join(final_state['step_history'])}")


def run_all_tests():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("  🧪 Multi-Agent 系统测试套件")
    print("=" * 60)
    
    try:
        test_prompt_loader()
        test_agent_memory()
        test_tool_registry()
        test_data_agent()
        test_sdr_agent()
        test_sales_agent()
        test_workflow()
        test_langgraph_orchestrator()
        
        print("\n" + "=" * 60)
        print("  ✅ 所有测试通过！")
        print("=" * 60)
    
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_tests()
