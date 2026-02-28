"""LangGraph 编排器 - Agent 协作编排"""
from typing import Dict, Any, List, Optional
from langgraph.graph import StateGraph, END
from typing_extensions import TypedDict
from datetime import datetime


class AgentState(TypedDict):
    """Agent 状态定义"""
    query: str  # 用户查询
    leads: List[Dict[str, Any]]  # 线索列表
    scored_leads: List[Dict[str, Any]]  # 评分后的线索
    sales_suggestions: List[Dict[str, Any]]  # 销售建议
    current_agent: str  # 当前执行的 Agent
    step_history: List[str]  # 步骤历史
    metadata: Dict[str, Any]  # 元数据


class MultiAgentOrchestrator:
    """Multi-Agent 编排器"""
    
    def __init__(self, data_agent, sdr_agent, sales_agent):
        """
        初始化编排器
        
        Args:
            data_agent: DataAgent 实例
            sdr_agent: SDRAgent 实例
            sales_agent: SalesAgent 实例
        """
        self.data_agent = data_agent
        self.sdr_agent = sdr_agent
        self.sales_agent = sales_agent
        self.graph = None
        self._build_graph()
    
    def _build_graph(self):
        """构建 LangGraph 工作流图"""
        # 创建状态图
        workflow = StateGraph(AgentState)
        
        # 添加节点（Agent）
        workflow.add_node("data_mining", self._data_mining_node)
        workflow.add_node("data_enrichment", self._data_enrichment_node)
        workflow.add_node("lead_scoring", self._lead_scoring_node)
        workflow.add_node("sales_assist", self._sales_assist_node)
        
        # 定义边（流程）
        workflow.set_entry_point("data_mining")
        workflow.add_edge("data_mining", "data_enrichment")
        workflow.add_edge("data_enrichment", "lead_scoring")
        
        # 条件边：根据评分决定是否需要销售辅助
        workflow.add_conditional_edges(
            "lead_scoring",
            self._should_assist_sales,
            {
                "assist": "sales_assist",
                "end": END
            }
        )
        
        workflow.add_edge("sales_assist", END)
        
        # 编译图
        self.graph = workflow.compile()
    
    def _data_mining_node(self, state: AgentState) -> AgentState:
        """Data Agent 挖掘节点"""
        print(f"\n[Data Agent] 正在挖掘线索: {state['query']}")
        
        # 执行挖掘
        leads = self.data_agent.execute_mining(
            query=state["query"],
            filters=state.get("metadata", {}).get("filters", {})
        )
        
        # 更新状态
        state["leads"] = leads
        state["current_agent"] = "DataAgent"
        state["step_history"].append("data_mining")
        state["metadata"]["mining_timestamp"] = datetime.now().isoformat()
        
        print(f"   ✅ 挖掘到 {len(leads)} 条线索")
        
        return state
    
    def _data_enrichment_node(self, state: AgentState) -> AgentState:
        """Data Agent 补全节点"""
        print(f"\n[Data Agent] 正在补全线索数据...")
        
        leads = state.get("leads", [])
        enriched_leads = []
        
        for lead in leads:
            enriched = self.data_agent.enrich_data(lead.get("name", ""))
            enriched_leads.append(enriched)
        
        # 更新状态
        state["leads"] = enriched_leads
        state["step_history"].append("data_enrichment")
        state["metadata"]["enrichment_timestamp"] = datetime.now().isoformat()
        
        print(f"   ✅ 补全完成")
        
        return state
    
    def _lead_scoring_node(self, state: AgentState) -> AgentState:
        """SDR Agent 评分节点"""
        print(f"\n[SDR Agent] 正在评分线索...")
        
        leads = state.get("leads", [])
        scored_leads = []
        
        for lead in leads:
            try:
                # 准备客户数据
                customer_data = {
                    "name": lead.get("name", ""),
                    "industry": lead.get("industry", ""),
                    "size": lead.get("size", ""),
                    "financing": lead.get("financing", ""),
                    "profile": {
                        "business_info": lead.get("business_info", {}),
                        "risk_info": lead.get("risk_info", {})
                    }
                }
                
                # 评分
                score_result = self.sdr_agent.calculate_score(customer_data)
                
                lead["ai_score"] = score_result.get("total_score", 0)
                lead["score_breakdown"] = score_result.get("breakdown", {})
                lead["recommendation"] = score_result.get("recommendation", "")
                
                scored_leads.append(lead)
            
            except Exception as e:
                print(f"   ⚠️  评分失败: {e}")
                lead["ai_score"] = 0
                scored_leads.append(lead)
        
        # 按分数排序
        scored_leads.sort(key=lambda x: x.get("ai_score", 0), reverse=True)
        
        # 更新状态
        state["scored_leads"] = scored_leads
        state["step_history"].append("lead_scoring")
        state["metadata"]["scoring_timestamp"] = datetime.now().isoformat()
        
        avg_score = sum(l.get("ai_score", 0) for l in scored_leads) / len(scored_leads) if scored_leads else 0
        print(f"   ✅ 评分完成，平均分: {avg_score:.1f}")
        
        return state
    
    def _sales_assist_node(self, state: AgentState) -> AgentState:
        """Sales Agent 辅助节点"""
        print(f"\n[Sales Agent] 正在生成销售建议...")
        
        scored_leads = state.get("scored_leads", [])
        suggestions = []
        
        # 只为高分线索生成建议
        high_score_leads = [l for l in scored_leads if l.get("ai_score", 0) >= 70]
        
        for lead in high_score_leads[:5]:  # 限制数量
            try:
                suggestion = self.sales_agent.generate_sales_strategy(lead)
                suggestions.append({
                    "lead_name": lead.get("name"),
                    "strategy": suggestion
                })
            except Exception as e:
                print(f"   ⚠️  生成建议失败: {e}")
        
        # 更新状态
        state["sales_suggestions"] = suggestions
        state["step_history"].append("sales_assist")
        state["metadata"]["assist_timestamp"] = datetime.now().isoformat()
        
        print(f"   ✅ 生成 {len(suggestions)} 条销售建议")
        
        return state
    
    def _should_assist_sales(self, state: AgentState) -> str:
        """
        决定是否需要销售辅助
        
        Args:
            state: 工作流状态
            
        Returns:
            "assist" 或 "end"
        """
        scored_leads = state.get("scored_leads", [])
        high_score_count = sum(1 for l in scored_leads if l.get("ai_score", 0) >= 70)
        
        if high_score_count > 0:
            return "assist"
        else:
            return "end"
    
    def execute(self, query: str, filters: Optional[Dict[str, Any]] = None) -> AgentState:
        """
        执行 Multi-Agent 编排
        
        Args:
            query: 用户查询
            filters: 筛选条件
            
        Returns:
            最终状态
        """
        # 初始化状态
        initial_state: AgentState = {
            "query": query,
            "leads": [],
            "scored_leads": [],
            "sales_suggestions": [],
            "current_agent": "",
            "step_history": [],
            "metadata": {
                "filters": filters or {},
                "started_at": datetime.now().isoformat()
            }
        }
        
        print("\n" + "=" * 50)
        print("🚀 Multi-Agent 编排执行")
        print("=" * 50)
        
        # 执行图
        final_state = self.graph.invoke(initial_state)
        
        # 打印执行摘要
        self._print_execution_summary(final_state)
        
        return final_state
    
    def _print_execution_summary(self, state: AgentState):
        """打印执行摘要"""
        print("\n" + "=" * 50)
        print("📊 执行摘要")
        print("=" * 50)
        print(f"查询: {state['query']}")
        print(f"执行步骤: {' → '.join(state['step_history'])}")
        print(f"挖掘线索: {len(state.get('leads', []))} 条")
        print(f"评分线索: {len(state.get('scored_leads', []))} 条")
        print(f"销售建议: {len(state.get('sales_suggestions', []))} 条")
        
        # 高分线索
        scored_leads = state.get("scored_leads", [])
        if scored_leads:
            high_score_leads = [l for l in scored_leads if l.get("ai_score", 0) >= 70]
            print(f"高分线索: {len(high_score_leads)} 条")
            if high_score_leads:
                print("\n前3名高分线索:")
                for i, lead in enumerate(high_score_leads[:3], 1):
                    print(f"  {i}. {lead.get('name')} - {lead.get('ai_score')}分")
        
        print("=" * 50)
    
    def visualize_graph(self) -> str:
        """
        可视化工作流图（Mermaid 格式）
        
        Returns:
            Mermaid 图定义
        """
        mermaid = """graph TD
    A[用户查询] --> B[Data Agent: 挖掘线索]
    B --> C[Data Agent: 补全数据]
    C --> D[SDR Agent: 评分]
    D --> E{评分>=70?}
    E -->|是| F[Sales Agent: 生成建议]
    E -->|否| G[结束]
    F --> G
    
    style B fill:#4CAF50
    style C fill:#4CAF50
    style D fill:#2196F3
    style F fill:#FF9800
"""
        return mermaid
