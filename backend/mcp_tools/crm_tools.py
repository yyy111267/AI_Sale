"""CRM数据操作工具"""
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
try:
    from langchain.tools import tool
except ImportError:
    # Fallback: define a simple tool decorator
    def tool(func):
        func._is_tool = True
        return func
from models import Customer, Contact, Conversation, CustomerProfile
import json


@tool
def create_customer(data: Dict[str, Any], db: Session) -> Dict[str, Any]:
    """创建新客户
    
    Args:
        data: 客户数据字典，包含name, website, industry等字段
        db: 数据库会话
    
    Returns:
        创建的客户信息字典
    """
    customer = Customer(**data)
    db.add(customer)
    db.commit()
    db.refresh(customer)
    
    return {
        "id": customer.id,
        "name": customer.name,
        "status": customer.status,
        "current_stage": customer.current_stage
    }


@tool
def get_customer(customer_id: int, db: Session) -> Optional[Dict[str, Any]]:
    """获取客户完整数据
    
    Args:
        customer_id: 客户ID
        db: 数据库会话
    
    Returns:
        客户信息字典，如果不存在返回None
    """
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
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


@tool
def update_customer(customer_id: int, data: Dict[str, Any], db: Session) -> Dict[str, Any]:
    """更新客户信息
    
    Args:
        customer_id: 客户ID
        data: 要更新的字段字典
        db: 数据库会话
    
    Returns:
        更新后的客户信息
    """
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        return {"error": "Customer not found"}
    
    for key, value in data.items():
        if hasattr(customer, key):
            setattr(customer, key, value)
    
    db.commit()
    db.refresh(customer)
    
    return {
        "id": customer.id,
        "name": customer.name,
        "ai_score": customer.ai_score,
        "win_rate": customer.win_rate,
        "current_stage": customer.current_stage
    }


@tool
def search_customers(filters: Dict[str, Any], db: Session) -> List[Dict[str, Any]]:
    """搜索客户
    
    Args:
        filters: 筛选条件字典，如{"industry": "新能源", "size": "1000+"}
        db: 数据库会话
    
    Returns:
        客户列表
    """
    query = db.query(Customer)
    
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


@tool
def create_contact(customer_id: int, data: Dict[str, Any], db: Session) -> Dict[str, Any]:
    """创建联系人
    
    Args:
        customer_id: 客户ID
        data: 联系人数据字典
        db: 数据库会话
    
    Returns:
        创建的联系人信息
    """
    contact = Contact(customer_id=customer_id, **data)
    db.add(contact)
    db.commit()
    db.refresh(contact)
    
    return {
        "id": contact.id,
        "name": contact.name,
        "position": contact.position,
        "customer_id": contact.customer_id
    }


@tool
def get_conversations(customer_id: int, db: Session, limit: int = 50) -> List[Dict[str, Any]]:
    """获取客户对话历史
    
    Args:
        customer_id: 客户ID
        db: 数据库会话
        limit: 返回数量限制
    
    Returns:
        对话列表
    """
    conversations = db.query(Conversation).filter(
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


@tool
def create_conversation(customer_id: int, data: Dict[str, Any], db: Session) -> Dict[str, Any]:
    """创建对话记录
    
    Args:
        customer_id: 客户ID
        data: 对话数据字典，包含sender, content等
        db: 数据库会话
    
    Returns:
        创建的对话记录
    """
    conversation = Conversation(customer_id=customer_id, **data)
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    
    return {
        "id": conversation.id,
        "customer_id": conversation.customer_id,
        "sender": conversation.sender,
        "content": conversation.content
    }


@tool
def update_customer_score(customer_id: int, ai_score: int, recommendation: str, summary: str, db: Session) -> Dict[str, Any]:
    """更新客户AI评分和推荐
    
    Args:
        customer_id: 客户ID
        ai_score: AI评分（0-100）
        recommendation: 推荐操作（assign_to_ae, nurture等）
        summary: 线索分析摘要
        db: 数据库会话
    
    Returns:
        更新结果
    """
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        return {"error": "Customer not found"}
    
    customer.ai_score = ai_score
    
    # 根据推荐更新状态
    if recommendation == "assign_to_ae" and customer.current_stage.startswith("L"):
        customer.current_stage = "O1"
        customer.status = "Opportunity"
    
    db.commit()
    
    return {
        "customer_id": customer_id,
        "ai_score": ai_score,
        "current_stage": customer.current_stage,
        "recommendation": recommendation
    }
