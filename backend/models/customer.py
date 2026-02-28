from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    website = Column(String(255))
    industry = Column(String(100))
    size = Column(String(50))  # 10-50, 50-200, 200-500, 1000+
    financing = Column(String(50))  # Angel, Series A, Series B, IPO等
    status = Column(String(50), default="New Lead")  # New Lead, Qualified, Opportunity, Customer
    current_stage = Column(String(20), default="L1")  # L1-L4, O1-O3, Win, Lost
    ai_score = Column(Integer, default=0)  # 0-100
    win_rate = Column(Float, default=0.0)  # 0-1
    assigned_to = Column(String(100))  # 分配的AE
    expected_revenue = Column(Float)  # 预期金额
    close_date = Column(DateTime)  # 预计成交日期
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 关系
    profile = relationship("CustomerProfile", back_populates="customer", uselist=False)
    contacts = relationship("Contact", back_populates="customer", cascade="all, delete-orphan")
    conversations = relationship("Conversation", back_populates="customer", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Customer(id={self.id}, name='{self.name}', stage='{self.current_stage}')>"


class CustomerProfile(Base):
    __tablename__ = "customer_profiles"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), unique=True, nullable=False)
    business_info = Column(Text)  # JSON格式的工商信息
    risk_info = Column(Text)  # JSON格式的风险信息
    enrichment_data = Column(Text)  # JSON格式，Data Agent补全的数据
    enrichment_status = Column(String(20), default="pending")  # pending, completed, failed
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 关系
    customer = relationship("Customer", back_populates="profile")

    def __repr__(self):
        return f"<CustomerProfile(customer_id={self.customer_id}, status='{self.enrichment_status}')>"
