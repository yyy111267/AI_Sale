"""Multi-Agent AI CRM 完整流程演示"""
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from agents.data_agent import DataAgent
from agents.sdr_agent import SDRAgent
from agents.sales_agent import SalesAgent
from tools.init_tools import init_all_tools
import json


def demo_complete_flow():
    """演示完整的 Multi-Agent 协作流程"""
    
    print("\n" + "=" * 70)
    print("  🎬 Multi-Agent AI CRM 完整流程演示")
    print("=" * 70)
    
    # 初始化工具
    print("\n[初始化] 注册工具...")
    init_all_tools()
    
    # ========== 第一步：Data Agent 挖掘线索 ==========
    print("\n" + "=" * 70)
    print("第一步：Data Agent 挖掘线索")
    print("=" * 70)
    
    data_agent = DataAgent()
    
    print("\n🔍 正在挖掘 K12 教育行业的线索...")
    leads = data_agent.execute_mining(
        query="K12教育",
        filters={"location": "北京"}
    )
    
    print(f"\n✅ 挖掘完成！共找到 {len(leads)} 条线索：")
    for i, lead in enumerate(leads, 1):
        print(f"  {i}. {lead.get('name')}")
        print(f"     行业：{lead.get('industry')} | 规模：{lead.get('size')} | 融资：{lead.get('financing')}")
    
    # 查看 Data Agent 的记忆
    print(f"\n📝 Data Agent 操作历史：")
    print(data_agent.memory.get_context_summary())
    
    # ========== 第二步：SDR Agent 评分 ==========
    print("\n" + "=" * 70)
    print("第二步：SDR Agent 智能评分")
    print("=" * 70)
    
    sdr_agent = SDRAgent()
    
    print("\n🎯 正在对线索进行评分...")
    scored_leads = []
    
    for lead in leads[:3]:  # 只评分前3个
        print(f"\n评分线索：{lead.get('name')}")
        
        # 准备完整的客户数据
        customer_data = {
            "name": lead.get("name"),
            "industry": lead.get("industry"),
            "size": lead.get("size"),
            "financing": lead.get("financing"),
            "profile": {
                "business_info": lead.get("business_info", {}),
                "risk_info": lead.get("risk_info", {})
            },
            "contacts": lead.get("contacts", [])
        }
        
        score_result = sdr_agent.calculate_score(customer_data)
        
        # 合并评分结果
        lead["ai_score"] = score_result["total_score"]
        lead["score_breakdown"] = score_result["breakdown"]
        lead["recommendation"] = score_result["recommendation"]
        scored_leads.append(lead)
        
        print(f"  总分：{score_result['total_score']}/100")
        print(f"  明细：企业画像 {score_result['breakdown']['firmographics']}分 | "
              f"行为意图 {score_result['breakdown']['behavioral_intent']}分 | "
              f"决策人参与度 {score_result['breakdown']['stakeholder_authority']}分")
        print(f"  推荐：{score_result['recommendation']}")
    
    # 按分数排序
    scored_leads.sort(key=lambda x: x.get('ai_score', 0), reverse=True)
    
    print(f"\n✅ 评分完成！")
    print(f"\n🏆 Top 3 线索：")
    for i, lead in enumerate(scored_leads[:3], 1):
        print(f"  {i}. {lead.get('name')} - {lead.get('ai_score')}分 "
              f"({lead.get('recommendation')})")
    
    # 查看 SDR Agent 的决策
    print(f"\n📝 SDR Agent 决策记录：")
    decisions = sdr_agent.memory.get_decisions()
    for decision_id, decision_list in list(decisions.items())[:2]:
        print(f"  {decision_id}: {len(decision_list)} 个决策")
        if decision_list:
            print(f"    最近决策: {decision_list[-1]['reason'][:50]}...")
    
    # ========== 第三步：Sales Agent 生成策略 ==========
    print("\n" + "=" * 70)
    print("第三步：Sales Agent 生成销售策略")
    print("=" * 70)
    
    sales_agent = SalesAgent()
    
    # 只为高分线索生成策略
    high_score_leads = [l for l in scored_leads if l.get('ai_score', 0) >= 70]
    
    if high_score_leads:
        print(f"\n💡 为 {len(high_score_leads)} 条高分线索生成销售策略...")
        
        for lead in high_score_leads[:2]:  # 只生成前2个
            print(f"\n策略对象：{lead.get('name')}")
            
            strategy = sales_agent.generate_sales_strategy(lead)
            
            print(f"  策略类型：{strategy['approach']}")
            print(f"  建议行动：")
            for rec in strategy['recommendations'][:3]:
                print(f"    • {rec}")
    else:
        print("\n⚠️  没有高分线索，跳过策略生成")
    
    # 模拟对话场景
    print("\n" + "-" * 70)
    print("💬 模拟销售对话场景")
    print("-" * 70)
    
    # 场景1：价格异议
    customer_message = "你们的价格比竞品贵了30%，能便宜点吗？"
    print(f"\n客户：{customer_message}")
    
    intent = sales_agent.identify_intent_objection(customer_message)
    sentiment = sales_agent.analyze_sentiment(customer_message)
    
    print(f"\nAI 分析：")
    print(f"  意图：{intent['intent']}")
    print(f"  异议类型：{intent.get('objection_type', '无')}")
    print(f"  情绪：{sentiment}")
    
    # 使用 RAG 检索话术
    if sales_agent.rag_retriever:
        rag_results = sales_agent.search_knowledge_base_rag(
            query="价格异议",
            category="objection_handling",
            top_k=2
        )
        
        if rag_results:
            print(f"\n💡 推荐话术（来自知识库）：")
            for i, result in enumerate(rag_results[:1], 1):
                print(f"\n  话术 {i}:")
                print(f"  {result['content'][:200]}...")
                print(f"  [来源: {result['metadata'].get('source', 'unknown')}]")
    
    # 查看 Sales Agent 的会话记忆
    session_id = "demo_session"
    conv_memory = sales_agent.get_conversation_memory(session_id)
    conv_memory.add_message('user', customer_message)
    conv_memory.add_message('assistant', '理解您的顾虑...')
    
    print(f"\n📝 会话记忆：")
    print(conv_memory.get_conversation_summary())
    
    # ========== 总结 ==========
    print("\n" + "=" * 70)
    print("  📊 执行总结")
    print("=" * 70)
    
    print(f"\n1️⃣ Data Agent:")
    print(f"   - 挖掘线索：{len(leads)} 条")
    print(f"   - 操作记录：{len(data_agent.memory.get_recent_actions())} 次")
    
    print(f"\n2️⃣ SDR Agent:")
    print(f"   - 评分线索：{len(scored_leads)} 条")
    print(f"   - 平均分：{sum(l.get('ai_score', 0) for l in scored_leads) / len(scored_leads):.1f}分")
    print(f"   - 高分线索：{len(high_score_leads)} 条（>=70分）")
    print(f"   - 决策记录：{len(sdr_agent.memory.get_decisions())} 个")
    
    print(f"\n3️⃣ Sales Agent:")
    print(f"   - 生成策略：{len(high_score_leads)} 个")
    print(f"   - 对话分析：1 次")
    print(f"   - 会话管理：{len(conv_memory.get_messages())} 条消息")
    print(f"   - 操作记录：{len(sales_agent.agent_memory.get_recent_actions())} 次")
    
    print("\n" + "=" * 70)
    print("  ✅ 演示完成！Multi-Agent 系统运行正常！")
    print("=" * 70)
    
    print("\n💡 提示：")
    print("  - 查看详细文档：AGENTS_GUIDE.md")
    print("  - 运行完整测试：python test_multi_agent.py")
    print("  - 快速参考：QUICK_REFERENCE.md")
    print("\n")


if __name__ == "__main__":
    try:
        demo_complete_flow()
    except Exception as e:
        print(f"\n❌ 演示失败: {e}")
        import traceback
        traceback.print_exc()
        print("\n💡 提示：确保已经初始化工具和知识库")
        print("  python tools/init_tools.py")
        print("  python knowledge/init_kb.py")
