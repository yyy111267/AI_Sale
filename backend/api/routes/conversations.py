"""对话API"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models import Conversation, Customer
from schemas.conversation import ConversationCreate, ConversationResponse

router = APIRouter()


@router.post("/", response_model=ConversationResponse)
async def create_conversation(
    conversation: ConversationCreate,
    db: Session = Depends(get_db)
):
    """创建对话记录"""
    # 验证客户存在
    customer = db.query(Customer).filter(Customer.id == conversation.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    db_conversation = Conversation(**conversation.dict())
    db.add(db_conversation)
    db.commit()
    db.refresh(db_conversation)
    return db_conversation


@router.get("/customer/{customer_id}", response_model=List[ConversationResponse])
async def get_conversations(
    customer_id: int,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """获取客户对话历史"""
    conversations = db.query(Conversation).filter(
        Conversation.customer_id == customer_id
    ).order_by(Conversation.created_at.desc()).limit(limit).all()
    
    return conversations


@router.get("/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(conversation_id: int, db: Session = Depends(get_db)):
    """获取对话详情"""
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation
