from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    sender = Column(String(20), nullable=False)  # sales/customer
    content = Column(Text, nullable=False)
    sentiment = Column(String(20))  # positive/neutral/negative
    intent = Column(Text)  # JSON格式，Sales Agent识别的意图
    ai_suggestion = Column(Text)  # Sales Agent推荐的话术
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关系
    customer = relationship("Customer", back_populates="conversations")

    def __repr__(self):
        return f"<Conversation(id={self.id}, customer_id={self.customer_id}, sender='{self.sender}')>"
