from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy import func

from app.database import Base


class SearchHistory(Base):
    __tablename__ = "search_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    query_text = Column(String(300), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())