"""SDR Agent工作流"""
from agents.sdr_agent import SDRAgent
from mcp_tools.crm_tools import update_customer_score


class SDRWorkflow:
    """SDR Agent工作流"""
    
    def __init__(self):
        self.agent = SDRAgent()
    
    def execute_scoring(self, customer_id: int, db) -> dict:
        """执行评分"""
        result = self.agent.score_customer(customer_id, db)
        
        if "error" not in result:
            # 更新数据库
            update_customer_score.invoke({
                "customer_id": customer_id,
                "ai_score": result["ai_score"],
                "recommendation": result["recommendation"],
                "summary": result.get("summary", ""),
                "db": db
            })
        
        return result
