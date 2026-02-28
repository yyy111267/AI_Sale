"""Sales Agent工作流"""
from agents.sales_agent import SalesAgent
from mcp_tools.crm_tools import update_customer


class SalesWorkflow:
    """Sales Agent工作流"""
    
    def __init__(self):
        self.agent = SalesAgent()
    
    def execute_suggestion(self, customer_id: int, conversation_content: str, 
                          context: str = None, db = None) -> dict:
        """执行销售建议生成"""
        result = self.agent.generate_suggestion(
            customer_id,
            conversation_content,
            context,
            db
        )
        
        if "error" not in result and db:
            # 更新赢单率
            update_customer.invoke({
                "customer_id": customer_id,
                "data": {"win_rate": result["win_rate"]},
                "db": db
            })
        
        return result
