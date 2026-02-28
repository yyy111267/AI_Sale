"""主工作流 - Agent协作流程"""
from typing import Literal
from langgraph.graph import StateGraph, END
from workflows.state import CRMState
from workflows.data_workflow import DataWorkflow
from workflows.sdr_workflow import SDRWorkflow
from workflows.sales_workflow import SalesWorkflow


class MainWorkflow:
    """主工作流，协调各个Agent"""
    
    def __init__(self):
        self.data_workflow = DataWorkflow()
        self.sdr_workflow = SDRWorkflow()
        self.sales_workflow = SalesWorkflow()
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """构建工作流图"""
        workflow = StateGraph(CRMState)
        
        # 添加节点
        workflow.add_node("route", self.route_to_agent)
        workflow.add_node("data_agent", self.data_agent_node)
        workflow.add_node("sdr_agent", self.sdr_agent_node)
        workflow.add_node("sales_agent", self.sales_agent_node)
        workflow.add_node("check_score", self.check_score_node)
        
        # 设置入口
        workflow.set_entry_point("route")
        
        # 添加边
        workflow.add_conditional_edges(
            "route",
            self.route_condition,
            {
                "data": "data_agent",
                "sdr": "sdr_agent",
                "sales": "sales_agent",
                "end": END
            }
        )
        
        # Data Agent完成后，可以选择触发SDR
        workflow.add_conditional_edges(
            "data_agent",
            self.after_data_condition,
            {
                "trigger_sdr": "sdr_agent",
                "end": END
            }
        )
        
        # SDR Agent完成后，检查评分
        workflow.add_conditional_edges(
            "sdr_agent",
            self.after_sdr_condition,
            {
                "high_score": "check_score",
                "end": END
            }
        )
        
        workflow.add_edge("check_score", END)
        workflow.add_edge("sales_agent", END)
        
        return workflow.compile()
    
    def route_to_agent(self, state: CRMState) -> CRMState:
        """路由到对应的Agent"""
        agent_type = state.get("current_agent", "")
        
        if agent_type == "data":
            state["next_action"] = "data"
        elif agent_type == "sdr":
            state["next_action"] = "sdr"
        elif agent_type == "sales":
            state["next_action"] = "sales"
        else:
            state["next_action"] = "end"
        
        return state
    
    def route_condition(self, state: CRMState) -> Literal["data", "sdr", "sales", "end"]:
        """路由条件判断"""
        action = state.get("next_action", "")
        
        if action == "data":
            return "data"
        elif action == "sdr":
            return "sdr"
        elif action == "sales":
            return "sales"
        else:
            return "end"
    
    def data_agent_node(self, state: CRMState) -> CRMState:
        """Data Agent处理节点"""
        try:
            if state.get("user_query"):
                # 执行挖掘
                leads = self.data_workflow.execute_mining(
                    state["user_query"],
                    state.get("filters")
                )
                state["mined_leads"] = leads
            elif state.get("customer_id"):
                # 执行补全
                enriched = self.data_workflow.execute_enrichment(
                    state["customer_id"],
                    state["db"]
                )
                state["enriched_data"] = enriched
        except Exception as e:
            state["error"] = str(e)
        
        return state
    
    def after_data_condition(self, state: CRMState) -> Literal["trigger_sdr", "end"]:
        """Data Agent完成后的条件判断"""
        # 如果有新线索且需要自动触发SDR评分
        if state.get("mined_leads") and state.get("next_action") == "auto_trigger_sdr":
            return "trigger_sdr"
        return "end"
    
    def sdr_agent_node(self, state: CRMState) -> CRMState:
        """SDR Agent处理节点"""
        try:
            if state.get("customer_id"):
                result = self.sdr_workflow.execute_scoring(
                    state["customer_id"],
                    state["db"]
                )
                state["ai_score"] = result.get("ai_score")
                state["recommendation"] = result.get("recommendation")
                state["handover_summary"] = result.get("summary")
        except Exception as e:
            state["error"] = str(e)
        
        return state
    
    def after_sdr_condition(self, state: CRMState) -> Literal["high_score", "end"]:
        """SDR Agent完成后的条件判断"""
        score = state.get("ai_score", 0)
        if score >= 80:
            return "high_score"
        return "end"
    
    def check_score_node(self, state: CRMState) -> CRMState:
        """检查评分节点（高价值线索处理）"""
        # 这里可以添加自动分配AE的逻辑
        state["next_action"] = "assign_to_ae"
        return state
    
    def sales_agent_node(self, state: CRMState) -> CRMState:
        """Sales Agent处理节点"""
        try:
            if state.get("customer_id") and state.get("conversation_id"):
                result = self.sales_workflow.execute_suggestion(
                    state["customer_id"],
                    state.get("conversation_content", ""),
                    state.get("context"),
                    state["db"]
                )
                state["suggested_response"] = result.get("suggested_response")
                state["sentiment"] = result.get("sentiment")
                state["win_rate"] = result.get("win_rate")
                state["risk_alerts"] = result.get("risk_alerts", [])
        except Exception as e:
            state["error"] = str(e)
        
        return state
    
    def invoke(self, state: CRMState):
        """执行工作流"""
        return self.graph.invoke(state)
