from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class Contact(Base):
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    name = Column(String(100), nullable=False)
    position = Column(String(100))  # 职位
    email = Column(String(255))
    phone = Column(String(50))
    wechat = Column(String(100))
    is_decision_maker = Column(Boolean, default=False)  # 是否决策人
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关系
    customer = relationship("Customer", back_populates="contacts")

    def __repr__(self):
        return f"<Contact(id={self.id}, name='{self.name}', customer_id={self.customer_id})>"
