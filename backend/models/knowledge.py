from sqlalchemy import Column, Integer, String, Text
from database import Base


class KnowledgeBase(Base):
    __tablename__ = "knowledge_base"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(50), nullable=False, index=True)  # objection_handling, product_intro, competitor_comparison等
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    tags = Column(Text)  # JSON数组格式的标签

    def __repr__(self):
        return f"<KnowledgeBase(id={self.id}, category='{self.category}', title='{self.title}')>"
