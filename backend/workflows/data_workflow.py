"""Data Agent工作流"""
from agents.data_agent import DataAgent
from mcp_tools.crm_tools import create_customer
# enrich_company_info is used in agent, not directly here
import json


class DataWorkflow:
    """Data Agent工作流"""
    
    def __init__(self):
        self.agent = DataAgent()
    
    def execute_mining(self, query: str, filters: dict = None) -> list:
        """执行数据挖掘"""
        leads = self.agent.execute_mining(query, filters)
        return leads
    
    def execute_enrichment(self, customer_id: int, db) -> dict:
        """执行数据补全"""
        # 获取客户信息
        from mcp_tools.crm_tools import get_customer
        customer_data = get_customer.invoke({"customer_id": customer_id, "db": db})
        
        if not customer_data:
            return {"error": "Customer not found"}
        
        # 执行补全（使用agent的方法）
        enriched = self.agent.enrich_data(customer_data["name"])
        
        # 更新客户画像
        from models import CustomerProfile
        profile = db.query(CustomerProfile).filter(
            CustomerProfile.customer_id == customer_id
        ).first()
        
        if not profile:
            profile = CustomerProfile(customer_id=customer_id)
            db.add(profile)
        
        profile.business_info = json.dumps(enriched.get("business_info", {}), ensure_ascii=False)
        profile.risk_info = json.dumps(enriched.get("risk_info", {}), ensure_ascii=False)
        profile.enrichment_data = json.dumps(enriched, ensure_ascii=False)
        profile.enrichment_status = "completed"
        
        db.commit()
        
        return enriched
