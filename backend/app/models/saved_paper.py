from sqlalchemy import Column, Integer, DateTime, String, Text, ForeignKey, UniqueConstraint
from sqlalchemy import func
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship
from app.database import Base

class SavedPaper(Base):
    __tablename__="saved_papers"
    id=Column(Integer,primary_key=True, index=True)
    user_id=Column(Integer,ForeignKey("users.id"),nullable=False,index=True)

    external_id=Column(String,nullable=False)
    source=Column(String,nullable=False)
    title=Column(String,nullable=False)
    authors=Column(ARRAY(String),nullable=False,default=list)
    abstract=Column(Text,nullable=False)
    published=Column(String)
    paper_url=Column(String,nullable=False)
    pdf_url=Column(String,nullable=False)
    saved_at=Column(DateTime(timezone=True),server_default=func.now())
    user=relationship("User",backref="saved_papers")

    __table_args__=(

        UniqueConstraint("user_id","external_id",name="uq_user_paper"),

    )

 


