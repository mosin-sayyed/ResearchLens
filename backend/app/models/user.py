from sqlalchemy import Column,INTEGER, String, DateTime
from sqlalchemy import func

from app.database import Base

class User(Base):
    __tablename__="users"

    id=Column(INTEGER, primary_key=True, index=True)
    username=Column(String(50),unique=True,nullable=False)
    email=Column(String(100),unique=True,nullable=False)
    hashed_password=Column(String(255),unique=True,nullable=False)
    created_at=Column(DateTime(timezone=True),server_default=func.now())

    
