"""CRM 数据操作工具 - 重构版"""
from typing import Dict, Any, List, Optional
from tools.base_tool import BaseTool
from sqlalchemy.orm import Session
from models import Customer, Contact, Conversation
import json


class GetCustomerTool(BaseTool):
    """获取客户信息工具"""
    
    def __init__(self, db: Session):
        """
        初始化工具
        
        Args:
            db: 数据库会话
        """
        self.db = db
        super().__init__()
    
    def get_name(self) -> str:
        return "get_customer"
    
    def get_description(self) -> str:
        return "获取客户的完整信息，包括基本信息、联系人、画像数据等。"
    
    def get_input_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "integer",
                    "description": "客户ID"
                }
            },
            "required": ["customer_id"]
        }
    
    def _execute(self, customer_id: int) -> Optional[Dict[str, Any]]:
        """获取客户信息"""
        customer = self.db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            return None
        
        # 获取联系人
        contacts = [{
            "id": c.id,
            "name": c.name,
            "position": c.position,
            "email": c.email,
            "phone": c.phone,
            "is_decision_maker": c.is_decision_maker
        } for c in customer.contacts]
        
        # 获取画像信息
        profile_data = None
        if customer.profile:
            profile_data = {
                "business_info": json.loads(customer.profile.business_info) if customer.profile.business_info else {},
                "risk_info": json.loads(customer.profile.risk_info) if customer.profile.risk_info else {},
                "enrichment_data": json.loads(customer.profile.enrichment_data) if customer.profile.enrichment_data else {},
                "enrichment_status": customer.profile.enrichment_status
            }
        
        return {
            "id": customer.id,
            "name": customer.name,
            "website": customer.website,
            "industry": customer.industry,
            "size": customer.size,
            "financing": customer.financing,
            "status": customer.status,
            "current_stage": customer.current_stage,
            "ai_score": customer.ai_score,
            "win_rate": customer.win_rate,
            "assigned_to": customer.assigned_to,
            "expected_revenue": customer.expected_revenue,
            "contacts": contacts,
            "profile": profile_data
        }


class UpdateCustomerTool(BaseTool):
    """更新客户信息工具"""
    
    def __init__(self, db: Session):
        self.db = db
        super().__init__()
    
    def get_name(self) -> str:
        return "update_customer"
    
    def get_description(self) -> str:
        return "更新客户信息，支持更新评分、状态、阶段等字段。"
    
    def get_input_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "integer",
                    "description": "客户ID"
                },
                "data": {
                    "type": "object",
                    "description": "要更新的字段字典"
                }
            },
            "required": ["customer_id", "data"]
        }
    
    def _execute(self, customer_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
        """更新客户信息"""
        customer = self.db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            raise ValueError(f"客户 ID {customer_id} 不存在")
        
        for key, value in data.items():
            if hasattr(customer, key):
                setattr(customer, key, value)
        
        self.db.commit()
        self.db.refresh(customer)
        
        return {
            "id": customer.id,
            "name": customer.name,
            "ai_score": customer.ai_score,
            "win_rate": customer.win_rate,
            "current_stage": customer.current_stage
        }


class SearchCustomersTool(BaseTool):
    """搜索客户工具"""
    
    def __init__(self, db: Session):
        self.db = db
        super().__init__()
    
    def get_name(self) -> str:
        return "search_customers"
    
    def get_description(self) -> str:
        return "根据筛选条件搜索客户，支持按行业、规模、状态、阶段等条件筛选。"
    
    def get_input_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "filters": {
                    "type": "object",
                    "description": "筛选条件字典",
                    "default": {}
                }
            }
        }
    
    def _execute(self, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """搜索客户"""
        if filters is None:
            filters = {}
        
        query = self.db.query(Customer)
        
        if "industry" in filters:
            query = query.filter(Customer.industry.contains(filters["industry"]))
        if "size" in filters:
            query = query.filter(Customer.size == filters["size"])
        if "status" in filters:
            query = query.filter(Customer.status == filters["status"])
        if "current_stage" in filters:
            query = query.filter(Customer.current_stage == filters["current_stage"])
        
        customers = query.limit(100).all()
        
        return [{
            "id": c.id,
            "name": c.name,
            "industry": c.industry,
            "size": c.size,
            "ai_score": c.ai_score,
            "current_stage": c.current_stage
        } for c in customers]


class GetConversationsTool(BaseTool):
    """获取对话历史工具"""
    
    def __init__(self, db: Session):
        self.db = db
        super().__init__()
    
    def get_name(self) -> str:
        return "get_conversations"
    
    def get_description(self) -> str:
        return "获取客户的对话历史记录。"
    
    def get_input_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "integer",
                    "description": "客户ID"
                },
                "limit": {
                    "type": "integer",
                    "description": "返回数量限制",
                    "default": 50
                }
            },
            "required": ["customer_id"]
        }
    
    def _execute(self, customer_id: int, limit: int = 50) -> List[Dict[str, Any]]:
        """获取对话历史"""
        conversations = self.db.query(Conversation).filter(
            Conversation.customer_id == customer_id
        ).order_by(Conversation.created_at.desc()).limit(limit).all()
        
        return [{
            "id": c.id,
            "sender": c.sender,
            "content": c.content,
            "sentiment": c.sentiment,
            "intent": json.loads(c.intent) if c.intent else None,
            "ai_suggestion": c.ai_suggestion,
            "created_at": c.created_at.isoformat()
        } for c in conversations]
